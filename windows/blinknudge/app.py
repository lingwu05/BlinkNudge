"""App controller + system tray. Port of StatusBarController.swift / AppDelegate.swift /
CameraFreeReminderService.swift / PowerMonitorService.swift.

Threading model: Tk mainloop owns the main thread and all state. The tray (pystray) and the
eye tracker run on their own threads and talk to the controller only through `self.post()`.
"""
import os
import queue
import threading
import time
import tkinter as tk
import webbrowser
from tkinter import messagebox

import pystray
from PIL import Image, ImageTk
from pystray import Menu, MenuItem as Item

from . import constants as C
from . import winapi
from .eye_tracking import EyeTracker, list_cameras, resource_path
from .fade import FadeOverlay
from .i18n import color_name, t
from .preferences import Preferences

SPONSOR_IMAGE_CANDIDATES = ("sponsor_wechat.png", "sponsor_wechat.jpg", "sponsor.png", "sponsor.jpg")


def _tinted_icon(name: str, light_taskbar: bool) -> Image.Image:
    """The macOS icons are template images (black + alpha). Recolor for the Windows taskbar."""
    src = Image.open(resource_path("assets", name)).convert("RGBA")
    color = (20, 20, 20) if light_taskbar else (255, 255, 255)
    tinted = Image.new("RGBA", src.size, color + (0,))
    tinted.putalpha(src.getchannel("A"))
    return tinted.resize((64, 64), Image.LANCZOS)


class BlinkNudgeApp:
    def __init__(self):
        winapi.enable_dpi_awareness()
        self.prefs = Preferences()
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title(C.APP_NAME)
        try:
            self.root.iconbitmap(resource_path("assets", "BlinkNudge.ico"))
        except tk.TclError:
            pass
        self.overlay = FadeOverlay(self.root)
        self.overlay.set_color(C.FADE_COLORS[self.prefs.fade_color])

        self._queue: "queue.Queue" = queue.Queue()
        self.tracker: EyeTracker | None = None
        self.eye_open = False
        self._fade_delay_job = None
        self._fade_timeout_job = None
        self._camera_free_job = None
        self._last_tick = time.monotonic()

        # Battery state machine (same flags as the macOS fork)
        self.on_battery = winapi.is_on_battery()
        self.paused_by_battery = False
        self.user_overrode_battery_pause = False
        self.camera_free_by_battery = False

        self.cameras = list_cameras()

        light = winapi.taskbar_uses_light_theme()
        self.icon_open = _tinted_icon("OpenEyeIcon.png", light)
        self.icon_closed = _tinted_icon("ClosedEyeIcon.png", light)
        self.tray = pystray.Icon(C.APP_NAME, self.icon_closed, C.APP_NAME, menu=self._build_menu())

    # ================================================================ plumbing
    def post(self, fn, *args):
        """Run fn(*args) on the Tk thread."""
        self._queue.put((fn, args))

    def _drain_queue(self):
        try:
            while True:
                fn, args = self._queue.get_nowait()
                try:
                    fn(*args)
                except Exception as exc:  # keep the app alive
                    print("handler error:", repr(exc))
        except queue.Empty:
            pass
        self.root.after(30, self._drain_queue)

    def run(self):
        threading.Thread(target=self.tray.run, name="Tray", daemon=True).start()
        self.root.after(30, self._drain_queue)
        self.root.after(C.POWER_POLL_INTERVAL_MS, self._power_tick)
        self.root.after(300, self._initialize_on_launch)
        self.root.mainloop()

    def _initialize_on_launch(self):
        if not self.prefs.has_shown_onboarding:
            self.prefs.set("has_shown_onboarding", True)
            self._notify(t("welcome"))
        if self.prefs.eye_tracking_enabled:
            if self.on_battery and self.prefs.auto_pause_on_battery:
                self._apply_battery_auto_pause()
            else:
                self._start_eye_tracking()
        elif self.prefs.camera_free_enabled:
            self._start_camera_free()
        self._refresh()

    def quit(self):
        self._stop_eye_tracking()
        self._stop_camera_free()
        try:
            self.tray.stop()
        except Exception:
            pass
        self.root.after(50, self.root.destroy)

    def _notify(self, message: str):
        try:
            self.tray.notify(message, C.APP_NAME)
        except Exception:
            pass

    def _refresh(self):
        try:
            self.tray.icon = self.icon_open if (self.tracker and self.eye_open) else self.icon_closed
            self.tray.title = f"{C.APP_NAME} · {self._status_text()}"[:127]
            self.tray.update_menu()
        except Exception:
            pass

    def _status_text(self) -> str:
        power = t("power_battery") if self.on_battery else t("power_ac")
        if self.prefs.eye_tracking_enabled:
            return t("status_tracking", power=power)
        if self.prefs.camera_free_enabled:
            return t("status_camera_free", power=power)
        if self.paused_by_battery and self.on_battery:
            return t("status_paused_battery")
        return t("status_off", power=power)

    # ================================================================ eye tracking
    def _camera_index(self) -> int:
        name = self.prefs.selected_camera
        if name and name in self.cameras:
            return self.cameras.index(name)
        return 0

    def _start_eye_tracking(self):
        self._stop_camera_free()
        if self.tracker and self.tracker.running:
            return
        self.tracker = EyeTracker(
            self._camera_index(),
            get_threshold=lambda: self.prefs.ear_threshold,
            on_state=lambda is_open: self.post(self._on_eye_state, is_open),
            on_error=lambda err: self.post(self._on_tracker_error, err),
        )
        self.tracker.start()

    def _stop_eye_tracking(self):
        self._cancel_fade_delay()
        self._cancel_fade_timeout()
        if self.overlay.is_faded:
            self.overlay.remove_fade()
        tracker, self.tracker = self.tracker, None
        self.eye_open = False
        if tracker:
            threading.Thread(target=tracker.stop, daemon=True).start()

    def _on_tracker_error(self, err: str):
        self.prefs.set("eye_tracking_enabled", False)
        self._stop_eye_tracking()
        self._refresh()
        message = t("camera_error") if err == "camera" else err
        messagebox.showerror(t("camera_error_title"), message)

    def _on_eye_state(self, is_open: bool):
        if self.tracker is None:
            return
        self.eye_open = is_open
        if is_open:
            # Eyes (re)opened: start counting down to the fade
            self._cancel_fade_delay()
            self._fade_delay_job = self.root.after(int(self.prefs.blink_threshold * 1000), self._fade_due)
        else:
            # Blink (or face lost): cancel pending fade and restore immediately
            self._cancel_fade_delay()
            if self.overlay.is_faded:
                self._cancel_fade_timeout()
                self.overlay.remove_fade()
        self._refresh()

    def _fade_due(self):
        self._fade_delay_job = None
        if self.tracker is not None and self.eye_open:
            self.overlay.apply_fade(C.FADE_COLORS[self.prefs.fade_color], self.prefs.fade_speed)
            self._cancel_fade_timeout()
            # Same as macOS: timeout counts from the moment the fade starts
            self._fade_timeout_job = self.root.after(int(C.FADE_TIMEOUT * 1000), self._fade_timeout)

    def _fade_timeout(self):
        self._fade_timeout_job = None
        self.prefs.set("eye_tracking_enabled", False)
        self._stop_eye_tracking()
        self._refresh()
        self._notify(t("timeout_notice"))

    def _cancel_fade_delay(self):
        if self._fade_delay_job is not None:
            self.root.after_cancel(self._fade_delay_job)
            self._fade_delay_job = None

    def _cancel_fade_timeout(self):
        if self._fade_timeout_job is not None:
            self.root.after_cancel(self._fade_timeout_job)
            self._fade_timeout_job = None

    # ================================================================ camera-free mode
    def _start_camera_free(self):
        self._schedule_camera_free()

    def _schedule_camera_free(self):
        if self._camera_free_job is not None:
            self.root.after_cancel(self._camera_free_job)
        self._camera_free_job = self.root.after(int(self.prefs.camera_free_interval * 1000),
                                                self._camera_free_fire)

    def _stop_camera_free(self):
        if self._camera_free_job is not None:
            self.root.after_cancel(self._camera_free_job)
            self._camera_free_job = None
        self.overlay.cancel_pulse()

    def _camera_free_fire(self):
        self._camera_free_job = None
        if not self.prefs.camera_free_enabled:
            return
        if winapi.idle_seconds() < C.CAMERA_FREE_IDLE_THRESHOLD:
            self.overlay.pulse(C.FADE_COLORS[self.prefs.fade_color])
        self._schedule_camera_free()

    def _confirm_pulse(self):
        self.root.after(500, lambda: self.prefs.camera_free_enabled and
                        self.overlay.pulse(C.FADE_COLORS[self.prefs.fade_color]))

    # ================================================================ power
    def _power_tick(self):
        now = time.monotonic()
        resumed = now - self._last_tick > 30  # big gap => the PC was asleep
        self._last_tick = now
        on_battery = winapi.is_on_battery()
        if on_battery != self.on_battery:
            self.on_battery = on_battery
            self._handle_power_change(on_battery)
        elif resumed and self.prefs.camera_free_enabled:
            self._schedule_camera_free()
        self.root.after(C.POWER_POLL_INTERVAL_MS, self._power_tick)

    def _handle_power_change(self, on_battery: bool):
        if on_battery:
            if (self.prefs.auto_pause_on_battery and self.prefs.eye_tracking_enabled
                    and not self.user_overrode_battery_pause):
                self._apply_battery_auto_pause()
        else:
            self.user_overrode_battery_pause = False
            if self.camera_free_by_battery:
                self.camera_free_by_battery = False
                if self.prefs.camera_free_enabled:
                    self.prefs.set("camera_free_enabled", False)
                    self._stop_camera_free()
            if self.paused_by_battery:
                self.paused_by_battery = False
                self.prefs.set("eye_tracking_enabled", True)
                self._start_eye_tracking()
        self._refresh()

    def _apply_battery_auto_pause(self):
        self.paused_by_battery = True
        self._stop_eye_tracking()
        self.prefs.set("eye_tracking_enabled", False)
        if self.prefs.auto_switch_camera_free_on_battery:
            self.camera_free_by_battery = True
            self.prefs.set("camera_free_enabled", True)
            self._start_camera_free()
            self._confirm_pulse()
        self._refresh()

    # ================================================================ menu actions (Tk thread)
    def _toggle_eye_tracking(self):
        if not self.prefs.eye_tracking_enabled:
            if self.on_battery and self.prefs.auto_pause_on_battery:
                self.user_overrode_battery_pause = True
            self.paused_by_battery = False
            self.camera_free_by_battery = False
            if self.prefs.camera_free_enabled:
                self.prefs.set("camera_free_enabled", False)
                self._stop_camera_free()
            self.prefs.set("eye_tracking_enabled", True)
            self._start_eye_tracking()
        else:
            self.paused_by_battery = False
            self.user_overrode_battery_pause = False
            self.prefs.set("eye_tracking_enabled", False)
            self._stop_eye_tracking()
        self._refresh()

    def _toggle_camera_free(self):
        self.camera_free_by_battery = False
        if not self.prefs.camera_free_enabled:
            self.paused_by_battery = False
            self.user_overrode_battery_pause = False
            if self.prefs.eye_tracking_enabled:
                self.prefs.set("eye_tracking_enabled", False)
                self._stop_eye_tracking()
            self.prefs.set("camera_free_enabled", True)
            self._start_camera_free()
            self._confirm_pulse()
        else:
            self.prefs.set("camera_free_enabled", False)
            self._stop_camera_free()
        self._refresh()

    def _toggle_auto_pause(self):
        enabled = not self.prefs.auto_pause_on_battery
        self.prefs.set("auto_pause_on_battery", enabled)
        if enabled and self.on_battery and self.prefs.eye_tracking_enabled:
            self.user_overrode_battery_pause = False
            self._apply_battery_auto_pause()
        elif not enabled and self.paused_by_battery:
            self.paused_by_battery = False
            if self.camera_free_by_battery:
                self.camera_free_by_battery = False
                self.prefs.set("camera_free_enabled", False)
                self._stop_camera_free()
        self._refresh()

    def _toggle_auto_switch(self):
        enabled = not self.prefs.auto_switch_camera_free_on_battery
        self.prefs.set("auto_switch_camera_free_on_battery", enabled)
        if self.on_battery and self.paused_by_battery:
            if enabled and not self.prefs.camera_free_enabled:
                self.camera_free_by_battery = True
                self.prefs.set("camera_free_enabled", True)
                self._start_camera_free()
                self._confirm_pulse()
            elif not enabled and self.camera_free_by_battery:
                self.camera_free_by_battery = False
                self.prefs.set("camera_free_enabled", False)
                self._stop_camera_free()
        self._refresh()

    def _select_camera(self, name: str):
        self.prefs.set("selected_camera", name)
        if self.tracker is not None:
            self._stop_eye_tracking()
            self._start_eye_tracking()
        self._refresh()

    def _set_pref(self, key: str, value):
        self.prefs.set(key, value)
        if key == "fade_color" and self.overlay.alpha > 0:
            self.overlay.set_color(C.FADE_COLORS[value])
        if key == "camera_free_interval" and self.prefs.camera_free_enabled:
            self._schedule_camera_free()
        self._refresh()

    def _toggle_autostart(self):
        try:
            winapi.set_autostart(not winapi.autostart_enabled())
        except OSError as exc:
            messagebox.showerror(C.APP_NAME, str(exc))
        self._refresh()

    def _show_help(self):
        messagebox.showinfo(t("help_title"), t("help"))

    def _show_sponsor(self):
        path = next((resource_path("assets", n) for n in SPONSOR_IMAGE_CANDIDATES
                     if os.path.exists(resource_path("assets", n))), None)
        win = tk.Toplevel(self.root)
        win.title(t("sponsor_title"))
        win.resizable(False, False)
        win.attributes("-topmost", True)
        try:
            win.iconbitmap(resource_path("assets", "BlinkNudge.ico"))
        except tk.TclError:
            pass
        tk.Label(win, text=t("sponsor_text"), font=("Microsoft YaHei UI", 11), wraplength=320,
                 padx=16, pady=12).pack()
        if path:
            img = Image.open(path)
            img.thumbnail((320, 420))
            photo = ImageTk.PhotoImage(img)
            label = tk.Label(win, image=photo, padx=16)
            label.image = photo  # keep a reference
            label.pack()
        else:
            tk.Label(win, text=t("sponsor_missing"), fg="#888", padx=16).pack()
        tk.Button(win, text=t("close"), width=10, command=win.destroy).pack(pady=12)
        win.update_idletasks()
        x = (win.winfo_screenwidth() - win.winfo_width()) // 2
        y = (win.winfo_screenheight() - win.winfo_height()) // 3
        win.geometry(f"+{x}+{y}")
        win.focus_force()

    # ================================================================ tray menu (built on tray thread)
    def _build_menu(self) -> Menu:
        p = self.prefs
        post = self.post

        def act(fn, *args):
            return lambda icon, item: post(fn, *args)

        def radio(label, key, value):
            return Item(label, act(self._set_pref, key, value),
                        checked=lambda item: getattr(p, key) == value, radio=True)

        def secs(n):
            return t("seconds", n=n)

        camera_items = ([Item(name, act(self._select_camera, name),
                              checked=lambda item, n=name, i=i: self._camera_index() == i, radio=True)
                         for i, name in enumerate(self.cameras)]
                        or [Item(t("no_camera"), None, enabled=False)])

        return Menu(
            Item(lambda item: self._status_text(), None, enabled=False),
            Menu.SEPARATOR,
            Item(t("eye_tracking"), act(self._toggle_eye_tracking),
                 checked=lambda item: p.eye_tracking_enabled, default=True),
            Item(t("camera_free"), act(self._toggle_camera_free),
                 checked=lambda item: p.camera_free_enabled),
            Menu.SEPARATOR,
            Item(t("blink_threshold"), Menu(*[radio(secs(n), "blink_threshold", n)
                                              for n in C.BLINK_THRESHOLD_CHOICES])),
            Item(t("fade_speed"), Menu(*[radio(secs(n), "fade_speed", n) for n in C.FADE_SPEED_CHOICES])),
            Item(t("sensitivity"), Menu(*[radio(t("sens_" + k), "ear_sensitivity", k)
                                          for k in ("high", "medium", "low")])),
            Item(t("fade_color"), Menu(*[radio(color_name(k), "fade_color", k) for k in C.FADE_COLORS])),
            Item(t("camera_free_interval"), Menu(*[radio(secs(n), "camera_free_interval", n)
                                                   for n in C.CAMERA_FREE_INTERVAL_CHOICES])),
            Item(t("camera"), Menu(*camera_items)),
            Item(t("battery"), Menu(
                Item(t("auto_pause"), act(self._toggle_auto_pause),
                     checked=lambda item: p.auto_pause_on_battery),
                Item(t("auto_switch"), act(self._toggle_auto_switch),
                     checked=lambda item: p.auto_switch_camera_free_on_battery),
            )),
            Menu.SEPARATOR,
            Item(t("launch_at_login"), act(self._toggle_autostart),
                 checked=lambda item: winapi.autostart_enabled()),
            Item(t("how_it_works"), act(self._show_help)),
            Item(t("sponsor"), act(self._show_sponsor)),
            Item(t("github"), lambda icon, item: webbrowser.open(C.AUTHOR_URL)),
            Item(t("credit"), None, enabled=False),
            Menu.SEPARATOR,
            Item(t("quit"), act(self.quit)),
        )
