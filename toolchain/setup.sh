#!/usr/bin/env bash
# One-time toolchain for a local Android build. Re-creatable; not part of app source.
set -euo pipefail
ROOT=/home/user/toolchain
SDK=/home/user/android-sdk
mkdir -p "$ROOT" "$SDK"
cd "$ROOT"
if [ ! -d gradle-8.9 ]; then
  curl -sSL -o gradle.zip https://services.gradle.org/distributions/gradle-8.9-bin.zip
  unzip -q gradle.zip && rm gradle.zip
fi
if [ ! -d "$SDK/cmdline-tools/latest" ]; then
  curl -sSL -o cmdline.zip https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip
  mkdir -p "$SDK/cmdline-tools" && unzip -q cmdline.zip -d "$SDK/cmdline-tools" && rm cmdline.zip
  mv "$SDK/cmdline-tools/cmdline-tools" "$SDK/cmdline-tools/latest"
fi
export ANDROID_HOME="$SDK" ANDROID_SDK_ROOT="$SDK" JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java-17-openjdk-amd64}"
yes | "$SDK/cmdline-tools/latest/bin/sdkmanager" --licenses >/dev/null 2>&1 || true
"$SDK/cmdline-tools/latest/bin/sdkmanager" --install "platform-tools" "platforms;android-35" "build-tools;35.0.0" >/dev/null
echo "TOOLCHAIN READY"
"$ROOT/gradle-8.9/bin/gradle" --version | head -5
