#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC_DIR="$ROOT_DIR/BlinkMore"
BUILD_DIR="$ROOT_DIR/build"
APP_NAME="BlinkNudge"
APP_VERSION="1.2.0"
BUILD_NUMBER="3"
BUNDLE_ID="io.github.lingwu05.blinknudge"
DEPLOYMENT_TARGET="14.0"

STAGE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/blinknudge-build.XXXXXX")"
trap 'rm -rf "$STAGE_DIR"' EXIT

STAGE_APP="$STAGE_DIR/${APP_NAME}.app"
CONTENTS_DIR="$STAGE_APP/Contents"
MACOS_DIR="$CONTENTS_DIR/MacOS"
RESOURCES_DIR="$CONTENTS_DIR/Resources"
APP_BUNDLE="$BUILD_DIR/${APP_NAME}.app"
DMG_OUT="$BUILD_DIR/${APP_NAME}-v${APP_VERSION}-arm64.dmg"

mkdir -p "$MACOS_DIR" "$RESOURCES_DIR" "$BUILD_DIR"

echo "==> Compiling asset catalog..."
PARTIAL_PLIST="$STAGE_DIR/assetcatalog_generated_info.plist"
xcrun actool "$SRC_DIR/Assets.xcassets" \
  --compile "$RESOURCES_DIR" \
  --platform macosx \
  --minimum-deployment-target "$DEPLOYMENT_TARGET" \
  --app-icon AppIcon \
  --output-partial-info-plist "$PARTIAL_PLIST" >/dev/null

echo "==> Compiling Swift sources..."
SDK_PATH="$(xcrun --show-sdk-path --sdk macosx)"
SWIFT_FILES=(
  "$SRC_DIR/App/BlinkMoreApp.swift"
  "$SRC_DIR/App/AppDelegate.swift"
  "$SRC_DIR/Utilities/Constants.swift"
  "$SRC_DIR/Services/PreferencesService.swift"
  "$SRC_DIR/Services/PermissionsService.swift"
  "$SRC_DIR/Services/PowerMonitorService.swift"
  "$SRC_DIR/Services/FadeService.swift"
  "$SRC_DIR/Services/EyeTrackingService.swift"
  "$SRC_DIR/Services/CameraFreeReminderService.swift"
  "$SRC_DIR/UI/MenuBar/StatusBarController.swift"
  "$SRC_DIR/UI/Onboarding/OnboardingView.swift"
)

xcrun swiftc \
  -swift-version 5 \
  -O \
  -parse-as-library \
  -target "arm64-apple-macosx${DEPLOYMENT_TARGET}" \
  -sdk "$SDK_PATH" \
  -framework AppKit \
  -framework SwiftUI \
  -framework Combine \
  -framework AVFoundation \
  -framework Vision \
  -framework IOKit \
  -framework CoreGraphics \
  -o "$MACOS_DIR/$APP_NAME" \
  "${SWIFT_FILES[@]}"

echo "==> Generating Info.plist..."
cat > "$CONTENTS_DIR/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>NSCameraUsageDescription</key>
    <string>Camera used for eye-tracking to detect blinks and reduce eye strain.</string>
    <key>LSUIElement</key>
    <true/>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleExecutable</key>
    <string>${APP_NAME}</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundleIconName</key>
    <string>AppIcon</string>
    <key>CFBundleIdentifier</key>
    <string>${BUNDLE_ID}</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>${APP_NAME}</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>${APP_VERSION}</string>
    <key>CFBundleVersion</key>
    <string>${BUILD_NUMBER}</string>
    <key>LSMinimumSystemVersion</key>
    <string>${DEPLOYMENT_TARGET}</string>
    <key>NSSupportsAutomaticTermination</key>
    <true/>
    <key>NSSupportsSuddenTermination</key>
    <true/>
</dict>
</plist>
EOF

printf "APPL????" > "$CONTENTS_DIR/PkgInfo"

echo "==> Signing app bundle (ad-hoc)..."
xattr -cr "$STAGE_APP"
codesign --force --deep --sign - "$STAGE_APP"
codesign --verify --deep --strict "$STAGE_APP"

echo "==> Packaging DMG..."
DMG_SRC="$STAGE_DIR/dmg-root"
mkdir -p "$DMG_SRC"
ditto "$STAGE_APP" "$DMG_SRC/${APP_NAME}.app"
ln -s /Applications "$DMG_SRC/Applications"
rm -f "$DMG_OUT"
hdiutil create -volname "$APP_NAME" -srcfolder "$DMG_SRC" -ov -format UDZO "$DMG_OUT" >/dev/null

rm -rf "$APP_BUNDLE"
ditto "$STAGE_APP" "$APP_BUNDLE"

echo "==> Built: $APP_BUNDLE"
echo "==> DMG:   $DMG_OUT"
