"""Webcam blink detection: OpenCV capture + MediaPipe Face Landmarker + Eye Aspect Ratio.

Port of BlinkNudge/Services/EyeTrackingService.swift (Apple Vision -> MediaPipe).
"""
import math
import os
import sys
import threading
import time
from typing import Callable

os.environ.setdefault("GLOG_minloglevel", "2")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import cv2  # noqa: E402

from . import constants as C  # noqa: E402

# MediaPipe face-mesh indices, ordered p1..p6 for the classic EAR formula:
# p1/p4 = eye corners, (p2,p6) and (p3,p5) = upper/lower lid pairs.
RIGHT_EYE = (33, 160, 158, 133, 153, 144)
LEFT_EYE = (362, 385, 387, 263, 373, 380)


def resource_path(*parts) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, *parts)


def list_cameras() -> list[str]:
    """DirectShow device names, in the same order as cv2.CAP_DSHOW indices."""
    try:
        from pygrabber.dshow_graph import FilterGraph
        return list(FilterGraph().get_input_devices())
    except Exception:
        return []


def eye_aspect_ratio(landmarks, indices, width, height) -> float:
    pts = [(landmarks[i].x * width, landmarks[i].y * height) for i in indices]
    p1, p2, p3, p4, p5, p6 = pts
    horizontal = math.dist(p1, p4)
    if horizontal <= 0:
        return 0.0
    return (math.dist(p2, p6) + math.dist(p3, p5)) / (2.0 * horizontal)


class EyeTracker:
    """Runs on a background thread. Reports eye-open state changes via on_state(bool).

    "Open" means a face is visible AND average EAR > threshold. No face -> False,
    so the screen never fades while you're away (same as the macOS app).
    """

    def __init__(self, camera_index: int, get_threshold: Callable[[], float],
                 on_state: Callable[[bool], None], on_error: Callable[[str], None]):
        self.camera_index = camera_index
        self.get_threshold = get_threshold
        self.on_state = on_state
        self.on_error = on_error
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._state: bool | None = None
        self.last_ear: float = 0.0

    def start(self):
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="EyeTracker", daemon=True)
        self._thread.start()

    def stop(self, wait: bool = True):
        self._stop.set()
        if wait and self._thread and self._thread is not threading.current_thread():
            self._thread.join(timeout=3)
        self._thread = None

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def _emit(self, state: bool):
        if state != self._state:
            self._state = state
            self.on_state(state)

    @staticmethod
    def _stub_matplotlib():
        """mediapipe's vision package imports matplotlib.pyplot only for an optional 3-D plotting
        helper. The packaged app excludes matplotlib (~30 MB), so provide an inert stand-in."""
        try:
            import matplotlib.pyplot  # noqa: F401
        except ImportError:
            import types
            mpl = types.ModuleType("matplotlib")
            mpl.pyplot = types.ModuleType("matplotlib.pyplot")
            sys.modules.setdefault("matplotlib", mpl)
            sys.modules.setdefault("matplotlib.pyplot", mpl.pyplot)

    def _create_landmarker(self):
        self._stub_matplotlib()
        from mediapipe.tasks.python import BaseOptions, vision
        options = vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=resource_path("assets", "face_landmarker.task")),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        return vision.FaceLandmarker.create_from_options(options)

    def _open_camera(self):
        cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            return None
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, C.CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, C.CAMERA_HEIGHT)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return cap

    def _run(self):
        try:
            landmarker = self._create_landmarker()
            import mediapipe as mp
        except Exception as exc:  # model missing / runtime error
            self.on_error(f"MediaPipe init failed: {exc}")
            return

        cap = self._open_camera()
        if cap is None:
            landmarker.close()
            self.on_error("camera")
            return

        frame_counter = 0
        failures = 0
        t0 = time.monotonic()
        last_ts = -1
        try:
            while not self._stop.is_set():
                ok, frame = cap.read()
                if not ok or frame is None:
                    failures += 1
                    if failures > 30:
                        # Camera vanished (unplugged / system resumed): try to reopen once a second
                        cap.release()
                        self._emit(False)
                        if self._stop.wait(1.0):
                            break
                        cap = self._open_camera()
                        if cap is None:
                            self.on_error("camera")
                            return
                        failures = 0
                    else:
                        time.sleep(0.03)
                    continue
                failures = 0
                frame_counter += 1
                if frame_counter % C.PROCESS_EVERY_N_FRAMES:
                    continue

                height, width = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                ts = int((time.monotonic() - t0) * 1000)
                if ts <= last_ts:
                    ts = last_ts + 1
                last_ts = ts
                result = landmarker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)

                if not result.face_landmarks:
                    self._emit(False)
                    continue
                lm = result.face_landmarks[0]
                ear = (eye_aspect_ratio(lm, LEFT_EYE, width, height) +
                       eye_aspect_ratio(lm, RIGHT_EYE, width, height)) / 2.0
                self.last_ear = ear
                self._emit(ear > self.get_threshold())
        finally:
            if cap is not None:
                cap.release()
            landmarker.close()
            self._emit(False)
