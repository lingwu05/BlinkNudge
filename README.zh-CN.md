<p align="center"><a href="README.md">English</a> | <b>简体中文</b></p>

<details>
<summary>☕ <b>赞助作者（微信支付）</b></summary>
<br>
<img src="windows/assets/sponsor_wechat.jpg" alt="微信支付赞助二维码" width="220">
</details>

![BlinkNudge 截图](BlinkMoreFreeScreenCap.png "BlinkNudge")

# BlinkNudge

BlinkNudge 是一款开源的护眼小工具，在 macOS 上常驻菜单栏，在 Windows 上常驻系统托盘。它通过摄像头检测你有没有眨眼：盯着屏幕太久不眨眼，屏幕就会慢慢变暗，提醒你多眨眨眼，缓解眼睛疲劳。

BlinkNudge 基于 oxremy 的 [BlinkMoreFree](https://github.com/oxremy/BlinkMore) 开发，在原版基础上增加了 Windows 版、电池感知的摄像头控制和无摄像头提醒模式。

## 新功能

- **🪟 Windows 版**：原生的 Windows 10/11 系统托盘程序，眼动追踪、无摄像头模式、电池保护一样不少，还支持多显示器。详见 [`windows/README.zh-CN.md`](windows/README.zh-CN.md)。
- **拔电源自动关闭摄像头（电池保护）**：自动检测电脑是插着电源还是用电池。拔掉电源时关闭摄像头省电，插回电源后自动恢复眼动追踪。
- **无摄像头模式（外出模式）**：不使用摄像头，按你设定的间隔（`5–60 秒`，默认 `15 秒`）让屏幕轻轻暗一下（约 22% 不透明度）。电脑休眠或你离开时自动暂停，几乎不占 CPU、不耗电。
- **电池供电时自动切换到无摄像头模式**：可选设置。拔掉电源时从摄像头眼动追踪切换到无摄像头模式，插回电源后切回眼动追踪。
- **一条命令本地构建**：macOS 上运行 `./build.sh` 生成 `build/BlinkNudge.app`（需要 Apple Silicon 和 Xcode Command Line Tools）；Windows 上运行 `windows\build.bat`。

## 喜欢原版？

BlinkNudge 建立在 oxremy 的工作之上。欢迎看看 oxremy 的付费版 [BlinkMore](http://oxremy.github.io/BuyBlinkMore/)：它会根据你正在使用的应用自动开关眼动追踪，摄像头只在你指定的应用里工作。

## 系统要求

- **macOS**：macOS 14 (Sonoma) 或更高版本，使用 Mac 内置前置摄像头
- **Windows**：Windows 10/11 x64，任意摄像头（无摄像头模式不需要摄像头）

## 安装

### macOS：下载预编译版本（Apple Silicon，macOS 14+）
1. 打开 [**Releases**](https://github.com/lingwu05/BlinkNudge/releases/latest)，下载 `BlinkMore-v1.1-arm64.dmg`。Mac 版在下次发布前暂时沿用旧名字。
2. 打开 DMG，把 App 拖进 **`应用程序`** 文件夹。
3. 这个版本是 ad-hoc 签名的，没有经过 Apple 付费开发者账号公证。如果 macOS 阻止首次打开，请到 **系统设置 → 隐私与安全性 → 仍要打开**，或者运行：
   ```bash
   xattr -cr /Applications/BlinkNudge.app
   ```

### Windows
从 [**Releases**](https://github.com/lingwu05/BlinkNudge/releases/latest) 下载 `BlinkNudge-win-x64.zip`，解压后运行 `BlinkNudge.exe`。详见 [`windows/README.zh-CN.md`](windows/README.zh-CN.md)。

### 从源码构建
```bash
git clone https://github.com/lingwu05/BlinkNudge.git
cd BlinkNudge
./build.sh            # macOS
windows\build.bat     # Windows
```

## 隐私

所有处理都在你的电脑上完成。数据不会离开你的设备，关闭程序后也不会留下任何记录。不需要注册账号，也不收集任何个人信息。

## 使用建议

- 确保摄像头能清楚地拍到你的眼睛。戴眼镜时，某些角度的反光可能会挡住摄像头的视线。
- 注意摄像头的角度。角度太极端时（比如躺在床上、笔记本放在腿上）可能检测不到眨眼。
- BlinkNudge 很适合阅读等需要长时间看文字的场景。摄像头追踪会多耗一些电，用电池时可以试试无摄像头模式。

## 致谢

BlinkNudge 基于 [oxremy](https://github.com/oxremy) 的 [BlinkMoreFree](https://github.com/oxremy/BlinkMore)。Windows 版、电池保护和无摄像头模式由 [lingwu](https://github.com/lingwu05/BlinkNudge) 开发维护。基于 MIT 协议发布。
