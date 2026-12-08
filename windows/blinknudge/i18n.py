"""Tiny i18n: Simplified Chinese when the Windows UI language is Chinese, English otherwise."""
import ctypes
import os

_ZH = {
    "status_tracking": "状态：眼动追踪中 · {power}",
    "status_camera_free": "状态：无摄像头模式 · {power}",
    "status_paused_battery": "状态：摄像头已暂停 · 电池供电",
    "status_off": "状态：已关闭 · {power}",
    "power_ac": "交流电源",
    "power_battery": "电池",
    "eye_tracking": "眼动追踪（摄像头）",
    "camera_free": "无摄像头模式（定时提醒）",
    "camera": "摄像头",
    "no_camera": "未找到摄像头",
    "blink_threshold": "多久不眨眼开始变暗",
    "fade_speed": "变暗速度",
    "sensitivity": "眨眼检测灵敏度",
    "sens_high": "高",
    "sens_medium": "中",
    "sens_low": "低",
    "fade_color": "遮罩颜色",
    "camera_free_interval": "无摄像头提醒间隔",
    "battery": "电池与电源",
    "auto_pause": "拔掉电源时自动关闭摄像头",
    "auto_switch": "电池供电时切换到无摄像头模式",
    "launch_at_login": "开机自动启动",
    "how_it_works": "使用说明",
    "sponsor": "☕ 赞助作者",
    "github": "GitHub 项目主页",
    "credit": "BlinkNudge by lingwu · 基于 oxremy 的 BlinkMore",
    "quit": "退出",
    "seconds": "{n} 秒",
    "colors": {
        "black": "黑色", "gray": "灰色", "white": "白色", "red": "红色", "purple": "紫色",
        "blue": "蓝色", "green": "绿色", "yellow": "黄色", "orange": "橙色",
    },
    "camera_error_title": "无法打开摄像头",
    "camera_error": "无法打开摄像头，可能被其他程序占用，或在 设置 → 隐私和安全性 → 摄像头 中被禁止。",
    "timeout_notice": "屏幕持续变暗超过 6 秒，眼动追踪已自动关闭。",
    "welcome": "BlinkNudge 已在托盘运行。右键图标打开菜单，开启「眼动追踪」或「无摄像头模式」。",
    "help_title": "BlinkNudge 使用说明",
    "help": (
        "BlinkNudge 通过摄像头检测你是否眨眼。\n\n"
        "• 盯着屏幕太久不眨眼，屏幕会慢慢变暗；眨一下眼立刻恢复。\n"
        "• 变暗持续 6 秒仍未眨眼（比如人走开了），会自动关闭眼动追踪。\n"
        "• 无摄像头模式：不用摄像头，按固定间隔让屏幕轻轻暗一下，提醒眨眼，几乎不耗电。\n"
        "• 电池保护：拔掉电源时自动关闭摄像头，插回电源时自动恢复。\n\n"
        "隐私：所有画面只在本机内存中处理，不保存、不上传。"
    ),
    "sponsor_title": "赞助作者",
    "sponsor_text": "如果 BlinkNudge 对你的眼睛有帮助，欢迎请作者喝杯咖啡 ☕",
    "sponsor_missing": "赞助二维码暂未提供，感谢你的心意！",
    "close": "关闭",
}

_EN = {
    "status_tracking": "Status: Eye Tracking · {power}",
    "status_camera_free": "Status: Camera-Free Mode · {power}",
    "status_paused_battery": "Status: Camera Paused · On Battery",
    "status_off": "Status: Off · {power}",
    "power_ac": "AC Power",
    "power_battery": "Battery",
    "eye_tracking": "Eye Tracking (Camera)",
    "camera_free": "Camera-Free Mode (On the Go)",
    "camera": "Camera",
    "no_camera": "No camera found",
    "blink_threshold": "Blink Threshold",
    "fade_speed": "Fade Speed",
    "sensitivity": "Blink Sensitivity",
    "sens_high": "High",
    "sens_medium": "Medium",
    "sens_low": "Low",
    "fade_color": "Fade Color",
    "camera_free_interval": "Camera-Free Interval",
    "battery": "Battery & Power",
    "auto_pause": "Auto-Pause Camera on Battery",
    "auto_switch": "Switch to Camera-Free on Battery",
    "launch_at_login": "Launch at Login",
    "how_it_works": "How It Works",
    "sponsor": "☕ Sponsor",
    "github": "GitHub Project",
    "credit": "BlinkNudge by lingwu · Based on oxremy's BlinkMore",
    "quit": "Quit",
    "seconds": "{n}s",
    "colors": {
        "black": "Black", "gray": "Gray", "white": "White", "red": "Red", "purple": "Purple",
        "blue": "Blue", "green": "Green", "yellow": "Yellow", "orange": "Orange",
    },
    "camera_error_title": "Camera unavailable",
    "camera_error": "Could not open the camera. It may be in use by another app, or blocked in Settings → Privacy & security → Camera.",
    "timeout_notice": "Screen stayed faded for 6 s, eye tracking was turned off.",
    "welcome": "BlinkNudge is running in the system tray. Right-click the icon to enable Eye Tracking or Camera-Free Mode.",
    "help_title": "How BlinkNudge Works",
    "help": (
        "BlinkNudge uses your webcam to detect blinks.\n\n"
        "• Stare too long without blinking and the screen slowly fades. Blink to restore it instantly.\n"
        "• If the fade lasts 6 s with no blink (e.g. you walked away), eye tracking turns off.\n"
        "• Camera-Free Mode: no camera; a gentle periodic dim reminds you to blink. Nearly zero power.\n"
        "• Battery Protection: turns the camera off when unplugged and back on when plugged in.\n\n"
        "Privacy: frames are processed in memory on this PC only. Nothing is saved or uploaded."
    ),
    "sponsor_title": "Sponsor",
    "sponsor_text": "If BlinkNudge helps your eyes, consider buying the author a coffee ☕",
    "sponsor_missing": "Sponsor QR code not available yet. Thanks for the thought!",
    "close": "Close",
}


def _detect_zh() -> bool:
    forced = os.environ.get("BLINKMORE_LANG", "").lower()
    if forced:
        return forced.startswith("zh")
    try:
        lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        return (lang_id & 0x3FF) == 0x04  # LANG_CHINESE
    except Exception:
        return False


STRINGS = _ZH if _detect_zh() else _EN


def t(key: str, **kwargs) -> str:
    value = STRINGS[key]
    return value.format(**kwargs) if kwargs else value


def color_name(key: str) -> str:
    return STRINGS["colors"][key]
