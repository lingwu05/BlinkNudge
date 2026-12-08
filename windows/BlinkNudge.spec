# PyInstaller spec for BlinkNudge (Windows). Build with:  build.bat
from PyInstaller.utils.hooks import collect_dynamic_libs, collect_data_files

datas = [("assets", "assets")]
datas += collect_data_files("mediapipe", includes=["**/*.dll", "**/*.pyd"])
binaries = collect_dynamic_libs("mediapipe")

a = Analysis(
    ["run.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=["pystray._win32", "pygrabber.dshow_graph", "mediapipe.tasks.python.vision"],
    excludes=["matplotlib", "jax", "jaxlib", "scipy", "pandas", "IPython", "notebook",
              "sounddevice", "tensorflow", "torch", "pytest"],
    noarchive=False,
)
# Trim things we never use: OpenCV's ffmpeg backend (we capture via DirectShow),
# Haar cascades, and SSL libs (no networking).
_DROP = ("opencv_videoio_ffmpeg", "cv2\\data\\", "cv2/data/", "libcrypto", "libssl", "_ssl")
a.binaries = [b for b in a.binaries if not any(d in b[0] for d in _DROP)]
a.datas = [d for d in a.datas if not any(x in d[0] for x in _DROP)]

pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="BlinkNudge",
    icon="assets/BlinkNudge.ico",
    console=False,
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="BlinkNudge", upx=False)
