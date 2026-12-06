#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC_DIR="$ROOT_DIR/BlinkMore"
BUILD_DIR="$ROOT_DIR/build"
APP_NAME="BlinkMore"
APP_BUNDLE="$BUILD_DIR/${APP_NAME}.app"
CONTENTS_DIR="$APP_BUNDLE/Contents"
MACOS_DIR="$CONTENTS_DIR/MacOS"
RESOURCES_DIR="$CONTENTS_DIR/Resources"
BUNDLE_ID="com.oxremy.blinkmorefree.custom"
DEPLOYMENT_TARGET="14.0"

rm -rf "$APP_BUNDLE"
mkdir -p "$MACOS_DIR" "$RESOURCES_DIR"

echo "==> Compiling asset catalog..."
PARTIAL_PLIST="$BUILD_DIR/assetcatalog_generated_info.plist"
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
    <string>1.1</string>
    <key>CFBundleVersion</key>
    <string>2</string>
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
codesign --force --deep --sign - "$APP_BUNDLE"

echo "==> Built: $APP_BUNDLE"
