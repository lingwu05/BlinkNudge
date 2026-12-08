@echo off
REM One-command Windows build: produces dist\BlinkNudge\BlinkNudge.exe and dist\BlinkNudge-win-x64.zip
setlocal
cd /d "%~dp0"

where uv >nul 2>&1
if %errorlevel%==0 (
    if not exist .venv uv venv --python 3.12 .venv || goto :error
    uv pip install --python .venv -r requirements.txt pyinstaller || goto :error
) else (
    if not exist .venv py -3.12 -m venv .venv || goto :error
    .venv\Scripts\python -m pip install -r requirements.txt pyinstaller || goto :error
)

if not exist assets\face_landmarker.task (
    echo Downloading MediaPipe face landmarker model...
    curl -sSL -o assets\face_landmarker.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task || goto :error
)

.venv\Scripts\python -m PyInstaller --noconfirm --clean BlinkNudge.spec || goto :error
powershell -NoProfile -Command "Compress-Archive -Force -Path dist\BlinkNudge -DestinationPath dist\BlinkNudge-win-x64.zip" || goto :error

echo.
echo Done: dist\BlinkNudge\BlinkNudge.exe
exit /b 0

:error
echo Build failed.
exit /b 1
