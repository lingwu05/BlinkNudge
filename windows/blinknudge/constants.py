"""Constants mirrored from the macOS version (BlinkMore/Utilities/Constants.swift)."""

APP_NAME = "BlinkNudge"
APP_VERSION = "1.1.0-win"
AUTHOR_URL = "https://github.com/lingwu05/BlinkNudge"

# Fade-in speed (seconds)
DEFAULT_FADE_SPEED = 3
FADE_SPEED_CHOICES = [1, 2, 3, 4, 5]

# Seconds without blinking before the screen starts fading
DEFAULT_BLINK_THRESHOLD = 7
BLINK_THRESHOLD_CHOICES = list(range(3, 13))

# Eye Aspect Ratio thresholds. MediaPipe's 478-point mesh yields slightly
# larger EAR values than Apple Vision, so the three steps are re-tuned
# (open eyes ~0.28-0.32, closed eyes < 0.12).
# Lower threshold = eyes count as "open" more easily = more sensitive.
EAR_SENSITIVITY = {"high": 0.15, "medium": 0.19, "low": 0.23}
DEFAULT_EAR_SENSITIVITY = "medium"

FADE_COLORS = {
    "black": (0, 0, 0),
    "gray": (128, 128, 128),
    "white": (255, 255, 255),
    "red": (230, 51, 51),
    "purple": (153, 51, 204),
    "blue": (51, 102, 230),
    "green": (51, 179, 77),
    "yellow": (230, 204, 51),
    "orange": (230, 128, 26),
}
DEFAULT_FADE_COLOR = "black"

FADE_OUT_DURATION = 0.05  # near-instant fade out after a blink
FADE_TIMEOUT = 6.0  # turn eye tracking off after 6 s of continuous full fade

# Power & camera-free mode (lingwu fork features)
DEFAULT_AUTO_PAUSE_ON_BATTERY = True
DEFAULT_AUTO_SWITCH_CAMERA_FREE_ON_BATTERY = False
DEFAULT_CAMERA_FREE_INTERVAL = 15
CAMERA_FREE_INTERVAL_CHOICES = list(range(5, 65, 5))
CAMERA_FREE_PULSE_PEAK = 0.22
CAMERA_FREE_PULSE_FADE_IN = 0.45
CAMERA_FREE_PULSE_HOLD = 0.15
CAMERA_FREE_PULSE_FADE_OUT = 0.55
CAMERA_FREE_IDLE_THRESHOLD = 300.0  # skip pulse if user idle >= 5 min

# Camera processing
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
PROCESS_EVERY_N_FRAMES = 2

POWER_POLL_INTERVAL_MS = 5000
