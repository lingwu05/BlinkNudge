import sys

from . import winapi


def selftest(out_path: str):
    """`BlinkNudge.exe --selftest out.txt`: load the model, read the camera for 3 s, report EAR stats."""
    import time
    from .eye_tracking import EyeTracker, list_cameras
    errors, changes = [], []
    tracker = EyeTracker(0, lambda: 0.19, changes.append, errors.append)
    tracker.start()
    ears, start = [], time.monotonic()
    while time.monotonic() - start < 3:
        time.sleep(0.05)
        ears.append(tracker.last_ear)
    tracker.stop()
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"cameras={list_cameras()} errors={errors} changes={len(changes)} "
                f"max_ear={max(ears):.3f}\n")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--selftest":
        selftest(sys.argv[2])
        return
    if not winapi.acquire_single_instance():
        sys.exit(0)
    from .app import BlinkNudgeApp
    BlinkNudgeApp().run()


if __name__ == "__main__":
    main()
