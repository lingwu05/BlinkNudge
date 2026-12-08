<p align="center"><a href="README.md">English</a> | <b>简体中文</b></p>

# BlinkNudge Windows 版

BlinkNudge Windows 版是一个系统托盘程序：盯着屏幕太久不眨眼，屏幕就会变暗。它同样包含 BlinkNudge 的电池保护和无摄像头（外出）模式。

## 功能

- **眼动追踪**：通过摄像头和 MediaPipe Face Landmarker 计算眼睛纵横比（EAR），判断眼睛是睁着还是闭着。连续 *N* 秒（3–12 秒）不眨眼，屏幕会慢慢变暗；眨一下眼立刻恢复。
- **安全超时**：屏幕变暗持续 6 秒仍未眨眼（比如你走开了），眼动追踪会自动关闭。
- **无摄像头模式**：不开摄像头，每隔 5–60 秒让屏幕轻轻暗一下（约 22%），提醒你眨眼。键盘鼠标 5 分钟没有操作时自动跳过提醒。
- **电池保护**：笔记本拔掉电源时自动关闭摄像头，插回电源后自动恢复。也可以设置成用电池时切换到无摄像头模式。
- 遮罩覆盖**所有显示器**，鼠标可以直接点穿，不会抢走窗口焦点。
- 可以调整遮罩颜色、变暗速度、眨眼检测灵敏度、使用哪个摄像头，也可以设置开机自动启动。
- 界面语言跟随 Windows 显示语言，支持中文和英文。

## 系统要求

- Windows 10 / 11（x64）
- 任意摄像头（无摄像头模式不需要）

## 安装（预编译版本）

1. 从 [Releases](https://github.com/lingwu05/BlinkNudge/releases) 下载 `BlinkNudge-win-x64.zip`，解压到任意位置。
2. 运行 `BlinkNudge.exe`，系统托盘会出现一个眼睛图标，右键点击打开菜单。
3. 程序没有代码签名，第一次运行时 SmartScreen 可能会弹出警告，点 **更多信息 → 仍要运行** 即可。

## 从源码构建

```bat
cd windows
build.bat
```

如果装了 `uv` 会优先使用，否则使用 `py -3.12`。构建时会自动下载 MediaPipe 模型，最终生成
`dist\BlinkNudge\BlinkNudge.exe` 和 `dist\BlinkNudge-win-x64.zip`。

开发时直接运行：

```bat
cd windows
.venv\Scripts\python -m blinknudge
```

检查打包后的摄像头检测是否正常：`BlinkNudge.exe --selftest result.txt`

## 与 macOS 代码的对应关系

| macOS（Swift） | Windows（Python） |
|---|---|
| AVFoundation + Vision `VNDetectFaceLandmarksRequest` | OpenCV（DirectShow）+ MediaPipe Face Landmarker |
| `FadeService`（NSWindow 遮罩） | `fade.py`（分层、可点穿的 Tk 窗口） |
| `StatusBarController`（NSStatusItem） | `app.py`（pystray 托盘菜单） |
| `PowerMonitorService`（IOKit） | `winapi.is_on_battery()`（`GetSystemPowerStatus`） |
| `CGEventSource` 空闲时间 | `GetLastInputInfo` |
| UserDefaults | `%APPDATA%\BlinkNudge\settings.json` |

## 隐私

摄像头画面只在你电脑的内存里处理，处理完立即丢弃，不保存、不上传。
