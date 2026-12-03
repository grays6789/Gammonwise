#!/usr/bin/env bash
# Applies Gammonwise's settings to the generated Xcode project (ios/ is recreated on every build).
set -euo pipefail
PLIST=ios/App/App/Info.plist
PBX=ios/App/App.xcodeproj/project.pbxproj
pb() { /usr/libexec/PlistBuddy -c "$1" "$PLIST" 2>/dev/null || true; }

pb "Delete :CFBundleDisplayName"; pb "Add :CFBundleDisplayName string Gammonwise"
# No encryption beyond what iOS provides: skips the export-compliance question on every upload
pb "Delete :ITSAppUsesNonExemptEncryption"; pb "Add :ITSAppUsesNonExemptEncryption bool false"
# Portrait only on iPhone (the board is laid out for a tall screen)
pb "Delete :UISupportedInterfaceOrientations"
pb "Add :UISupportedInterfaceOrientations array"
pb "Add :UISupportedInterfaceOrientations:0 string UIInterfaceOrientationPortrait"
pb "Delete :UIRequiresFullScreen"; pb "Add :UIRequiresFullScreen bool true"
pb "Delete :UIStatusBarStyle"; pb "Add :UIStatusBarStyle string UIStatusBarStyleDefault"
pb "Delete :UIViewControllerBasedStatusBarAppearance"; pb "Add :UIViewControllerBasedStatusBarAppearance bool true"

# iPhone only, so App Store Connect asks for iPhone screenshots only
sed -i '' 's/TARGETED_DEVICE_FAMILY = "1,2";/TARGETED_DEVICE_FAMILY = 1;/g' "$PBX"
# Versions come from build settings, so the workflow can set them per build
pb "Set :CFBundleShortVersionString \$(MARKETING_VERSION)"
pb "Set :CFBundleVersion \$(CURRENT_PROJECT_VERSION)"
echo "iOS project configured."
