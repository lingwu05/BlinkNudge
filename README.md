<p align="center"><b>English</b> | <a href="README.zh-CN.md">简体中文</a></p>

<details>
<summary>☕ <b>Sponsor BlinkNudge (WeChat Pay)</b></summary>
<br>
<img src="windows/assets/sponsor_wechat.jpg" alt="WeChat Pay sponsor QR code" width="220">
</details>

![BlinkNudge Screenshot](BlinkMoreFreeScreenCap.png "BlinkNudge")

# BlinkNudge

BlinkNudge is an open source macOS menu bar and Windows system tray app that helps reduce eye strain. It fades your screen when you stare at it for too long without blinking, using automated eye tracking and customizable settings to encourage you to blink more.

BlinkNudge is based on [BlinkMoreFree](https://github.com/oxremy/BlinkMore) by oxremy. It adds Windows support, battery-aware camera control and a camera-free reminder mode.

## What's New in BlinkNudge

- **🪟 Windows Version**: A native system-tray app for Windows 10/11 with the same eye tracking, Camera-Free Mode and Battery Protection. It also works across multiple monitors. See [`windows/README.md`](windows/README.md).
- **Auto-Pause Camera on Battery (`Battery Protection`)**: Watches whether the computer is on AC or battery power. It turns the webcam off when you unplug to save battery and resumes eye tracking when you plug back in.
- **Camera-Free Mode (`On the Go`)**: Without using the camera, the screen gently dims (~22% opacity) at an interval you choose (`5s–60s`, default `15s`). It pauses automatically during sleep and idle time and uses almost no CPU or battery.
- **Auto-Switch to Camera-Free on Battery**: An optional setting that switches from camera eye tracking to Camera-Free Mode when you unplug, and back to eye tracking on AC power.
- **One-Command Local Build**: On macOS, run `./build.sh` to build `build/BlinkNudge.app` (requires Xcode Command Line Tools on Apple Silicon). On Windows, run `windows\build.bat`.

## Love the original?

BlinkNudge builds on oxremy's work. Check out oxremy's paid app [BlinkMore](http://oxremy.github.io/BuyBlinkMore/), which turns eye tracking on and off based on the app you're using, so the camera only runs in the apps you choose.

## Requirements

- **macOS**: macOS 14 (Sonoma) or later, plus the Mac's built-in front-facing camera
- **Windows**: Windows 10/11 x64 and any webcam (Camera-Free Mode works without one)

## Install

### macOS: Download a Prebuilt Release (Apple Silicon, macOS 14+)
1. Go to [**Releases**](https://github.com/lingwu05/BlinkNudge/releases/latest) and download `BlinkMore-v1.1-arm64.dmg`. The macOS build still uses the old name until the next Mac release.
2. Open the DMG and drag the app into **`Applications`**.
3. This build is ad-hoc signed, not notarized with a paid Apple Developer ID. If macOS blocks the first launch, go to **System Settings → Privacy & Security → Open Anyway**, or run:
   ```bash
   xattr -cr /Applications/BlinkNudge.app
   ```

### Windows
Download `BlinkNudge-win-x64.zip` from [**Releases**](https://github.com/lingwu05/BlinkNudge/releases/latest), unzip it and run `BlinkNudge.exe`. See [`windows/README.md`](windows/README.md) for details.

### Build from Source
```bash
git clone https://github.com/lingwu05/BlinkNudge.git
cd BlinkNudge
./build.sh            # macOS
windows\build.bat     # Windows
```

## Privacy

Everything happens on your computer. No data leaves your device, and nothing is kept after you close the app. No accounts or personal information are needed.

## Tips for Best Experience

- Make sure your camera has a clear view of your eyes. Glasses at some angles can reflect light and block the camera's view.
- Consider the angle of your camera. Blink detection may not work at extreme angles, for example lying in bed with the laptop on your lap.
- BlinkNudge works well for text-heavy tasks like reading. Webcam tracking uses extra power, so try Camera-Free Mode when you're on battery.

## Credits

BlinkNudge is based on [BlinkMoreFree](https://github.com/oxremy/BlinkMore) by [oxremy](https://github.com/oxremy). The Windows port, Battery Protection and Camera-Free Mode are maintained by [lingwu](https://github.com/lingwu05/BlinkNudge). Released under the MIT License.
