"""Full-screen click-through fade overlay. Port of BlinkNudge/Services/FadeService.swift.

A single borderless, topmost, layered Tk window spans the whole virtual desktop (all monitors).
It ignores mouse input (WS_EX_TRANSPARENT) and never steals focus (WS_EX_NOACTIVATE).
All methods must be called on the Tk thread.
"""
import time
import tkinter as tk

from . import constants as C
from . import winapi

_FRAME_MS = 15


class FadeOverlay:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.withdraw()
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.attributes("-alpha", 0.0)
        self.win.configure(bg="#000000", cursor="none")
        self.win.update_idletasks()
        self.hwnd = int(self.win.wm_frame(), 16)
        winapi.make_click_through(self.hwnd)

        self.alpha = 0.0
        self.is_faded = False  # True while a "camera" fade is applied (not for gentle pulses)
        self._anim_job = None
        self._pulse_jobs: list[str] = []
        self._visible = False

    # ------------------------------------------------------------ helpers
    def set_color(self, rgb):
        self.win.configure(bg="#%02x%02x%02x" % tuple(rgb))

    def _show(self):
        rect = winapi.virtual_screen_rect()
        x, y, w, h = rect
        self.win.geometry(f"{w}x{h}+{x}+{y}")
        if not self._visible:
            self.win.deiconify()
            winapi.make_click_through(self.hwnd)
            self._visible = True
        winapi.show_no_activate(self.hwnd, rect)

    def _hide(self):
        if self._visible:
            self.win.withdraw()
            self._visible = False

    def _set_alpha(self, value: float):
        self.alpha = max(0.0, min(1.0, value))
        self.win.attributes("-alpha", self.alpha)

    def _cancel_anim(self):
        if self._anim_job is not None:
            self.root.after_cancel(self._anim_job)
            self._anim_job = None

    def _cancel_pulse(self):
        for job in self._pulse_jobs:
            self.root.after_cancel(job)
        self._pulse_jobs.clear()

    def _animate_to(self, target: float, duration: float, on_done=None):
        self._cancel_anim()
        start_alpha = self.alpha
        start = time.monotonic()
        if target > 0:
            self._show()

        def step():
            progress = 1.0 if duration <= 0 else min(1.0, (time.monotonic() - start) / duration)
            eased = progress * progress * (3 - 2 * progress)  # smoothstep ~ SwiftUI easeInOut
            self._set_alpha(start_alpha + (target - start_alpha) * eased)
            if progress < 1.0:
                self._anim_job = self.root.after(_FRAME_MS, step)
                return
            self._anim_job = None
            if target <= 0:
                self._hide()
            if on_done:
                on_done()

        step()

    # ------------------------------------------------------------ public API
    def apply_fade(self, color_rgb, duration: float):
        """Fade to full opacity over `duration` seconds (eye-tracking mode)."""
        self._cancel_pulse()
        self.is_faded = True
        self.set_color(color_rgb)
        self._animate_to(1.0, duration)

    def remove_fade(self):
        self._cancel_pulse()
        self.is_faded = False
        self._animate_to(0.0, C.FADE_OUT_DURATION)

    def pulse(self, color_rgb, peak=C.CAMERA_FREE_PULSE_PEAK, fade_in=C.CAMERA_FREE_PULSE_FADE_IN,
              hold=C.CAMERA_FREE_PULSE_HOLD, fade_out=C.CAMERA_FREE_PULSE_FADE_OUT):
        """Gentle blink-reminder pulse used by Camera-Free Mode."""
        if self.is_faded:
            return
        self._cancel_pulse()
        self.set_color(color_rgb)

        def start_fade_out():
            self._pulse_jobs.clear()
            if not self.is_faded:
                self._animate_to(0.0, fade_out)

        def after_fade_in():
            self._pulse_jobs.append(self.root.after(int(hold * 1000), start_fade_out))

        self._animate_to(peak, fade_in, after_fade_in)

    def cancel_pulse(self):
        self._cancel_pulse()
        if not self.is_faded and self.alpha > 0:
            self._animate_to(0.0, C.FADE_OUT_DURATION)
