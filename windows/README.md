<p align="center"><b>English</b> | <a href="README.zh-CN.md">简体中文</a></p>

# BlinkNudge for Windows

BlinkNudge for Windows is a system-tray app that fades your screen when you stare too long without
blinking. It includes BlinkNudge's Battery Protection and Camera-Free (On the Go) modes.

## Features

- **Eye tracking**: the webcam and MediaPipe Face Landmarker compute an Eye Aspect Ratio (EAR) to tell whether your eyes are open. If you go *N* seconds (3–12 s) without blinking, the screen slowly fades. One blink restores it instantly.
- **Safety timeout**: if the fade lasts 6 s with no blink (for example, you walked away), eye tracking turns itself off.
- **Camera-Free Mode**: the camera stays off. Every 5–60 s the screen dims gently (~22%) as a reminder to blink. The reminder is skipped after 5 minutes of keyboard/mouse inactivity.
- **Battery Protection**: the camera turns off when you unplug the laptop and resumes when you plug it back in. Optionally, the app switches to Camera-Free Mode while on battery.
- Covers **all monitors**, ignores mouse clicks, and never steals focus.
- Fade color, fade speed, blink sensitivity and camera choice can all be changed. The app can also launch at login.
- The UI is in Chinese or English, depending on the Windows display language.

## Requirements

- Windows 10 / 11 (x64)
- Any webcam (Camera-Free Mode works without one)

## Install (prebuilt)

1. Download `BlinkNudge-win-x64.zip` from [Releases](https://github.com/lingwu05/BlinkNudge/releases) and unzip it anywhere.
2. Run `BlinkNudge.exe`. An eye icon appears in the system tray. Right-click it for the menu.
3. The build isn't code-signed, so SmartScreen may warn you the first time you run it. Click **More info → Run anyway**.

## Build from source

```bat
cd windows
build.bat
```

The build uses `uv` if it is installed and falls back to `py -3.12`. It downloads the MediaPipe model and produces
`dist\BlinkNudge\BlinkNudge.exe` plus `dist\BlinkNudge-win-x64.zip`.

To run it during development:

```bat
cd windows
.venv\Scripts\python -m blinknudge
```

To check the packaged camera pipeline: `BlinkNudge.exe --selftest result.txt`

## How it maps to the macOS code

| macOS (Swift) | Windows (Python) |
|---|---|
| AVFoundation + Vision `VNDetectFaceLandmarksRequest` | OpenCV (DirectShow) + MediaPipe Face Landmarker |
| `FadeService` (NSWindow overlay) | `fade.py` (layered, click-through Tk window) |
| `StatusBarController` (NSStatusItem) | `app.py` (pystray tray menu) |
| `PowerMonitorService` (IOKit) | `winapi.is_on_battery()` (`GetSystemPowerStatus`) |
| `CGEventSource` idle time | `GetLastInputInfo` |
| UserDefaults | `%APPDATA%\BlinkNudge\settings.json` |

## Privacy

Camera frames are processed in memory on your PC and then discarded. Nothing is saved or uploaded.
