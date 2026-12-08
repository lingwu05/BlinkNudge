<a href="https://www.buymeacoffee.com/oxremy" target="_blank"><img src="https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png" alt="Buy Me A Coffee" style="height: 41px !important;width: 174px !important;box-shadow: 0px 3px 2px 0px rgba(190, 190, 190, 0.5) !important;-webkit-box-shadow: 0px 3px 2px 0px rgba(190, 190, 190, 0.5) !important;" ></a>

![BlinkMoreFree Screenshot](BlinkMoreFreeScreenCap.png "BlinkMoreFree")

# BlinkMoreFree (Fork by lingwu)

BlinkMoreFree is an open source macOS menu bar application that helps reduce eye strain by fading your screen when you stare at it for too long without blinking. Using automated eye-tracking and customized settings to encourage you to blink more.

## Enhancements in This Fork

- **Auto-Pause Camera on Battery (`Battery Protection`)**: Monitors macOS AC/Battery power via `IOKit`. Automatically turns off the webcam when unplugged to save battery and resumes eye tracking when plugged back in.
- **Camera-Free Mode (`On the Go`)**: Zero-camera periodic gentle blink pulse (~22% opacity fade-in/out) with configurable interval (`5s–60s`, default `15s`), automatic sleep/idle pause, and virtually zero CPU/battery usage.
- **Auto-Switch to Camera-Free on Battery**: Optional toggle to seamlessly switch from camera eye-tracking to Camera-Free Mode whenever power is unplugged, and switch back on AC power.
- **One-Command Local Build**: Run `./build.sh` (requires Xcode Command Line Tools on Apple Silicon) to build `build/BlinkMore.app` from source.
- **🪟 Windows Version**: A native system-tray port for Windows 10/11 with the same eye tracking, Camera-Free Mode and Battery Protection. It also works across multiple monitors. See [`windows/README.md`](windows/README.md).

# BlinkMore
If you like the free version consider [BlinkMore](http://oxremy.github.io/BuyBlinkMore/). Main difference: eye tracking turns on/off based on the app you are using, saving energy by only turning on for apps you choose. I like to use with text-heavy tasks like reading/research. 

## Requirements

- macOS 14 (Sonoma) or later 
- Uses Mac's built-in front facing camera 

## Install

### Download Prebuilt Release (Apple Silicon, macOS 14+)
1. Go to [**Releases**](https://github.com/lingwu05/BlinkMore/releases/latest) and download **`BlinkMore-v1.1-arm64.dmg`**.
2. Open the DMG and drag **`BlinkMore.app`** into **`Applications`**.
3. Since this community fork is ad-hoc signed (not notarized with a paid Apple Developer ID), if macOS blocks the first launch, either go to **System Settings → Privacy & Security → Open Anyway**, or run:
   ```bash
   xattr -cr /Applications/BlinkMore.app
   ```

### Build from Source
```bash
git clone https://github.com/lingwu05/BlinkMore.git
cd BlinkMore
./build.sh
```

## Privacy

Everything happens right on your Mac—no data leaves your device or sticks around after you close the app. No accounts or personal information needed.

## Tips for Best Experience 

- Make sure your Mac's camera has a clear view of your eyes (heads-up: glasses at certain angles may have reflections that obstruct camera view).
- Consider the angle of your camera. Blink detection may not work at extreme angles, like laying in bed with Mac on your lap.
- BlinkMoreFree is perfect for text-heavy tasks like reading––just know it uses a good chunk of your Mac's power.

## Credits

Original project by [oxremy](https://github.com/oxremy). Battery Protection & Camera-Free Mode fork maintained by [lingwu](https://github.com/lingwu05/BlinkMore) under the MIT License.
