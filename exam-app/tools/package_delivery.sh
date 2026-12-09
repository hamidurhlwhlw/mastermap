#!/usr/bin/env bash
# Rebuild data, verify, build the APK and copy deliverable artefacts.
set -euo pipefail
APP=/home/user/exam-app
OUT=/home/user/delivery
export JAVA_HOME=/home/user/toolchain/jdk-17.0.21.1+2
export ANDROID_HOME=/home/user/android-sdk
export ANDROID_SDK_ROOT=/home/user/android-sdk
export GRADLE_USER_HOME=/home/user/.gradle
GRADLE=/home/user/toolchain/gradle-8.9/bin/gradle

cd "$APP"
echo "== 1/6 refresh data =="
python3 tools/extract_citations.py >/dev/null
python3 tools/extract_questions.py >/dev/null
python3 tools/build_data.py >/dev/null
python3 tools/check_project.py >/dev/null

echo "== 2/6 reports =="
python3 tools/make_reports.py || true

echo "== 3/6 apk =="
"$GRADLE" --no-daemon :app:assembleDebug -q

echo "== 4/6 apk checks =="
APK=app/build/outputs/apk/debug/app-debug.apk
AAPT=/home/user/android-sdk/build-tools/35.0.0/aapt2
APKSIGNER=/home/user/android-sdk/build-tools/35.0.0/apksigner
PERM=$("$AAPT" dump permissions "$APK")
if echo "$PERM" | grep -q 'android.permission.INTERNET'; then echo "INTERNET permission present — abort"; exit 1; fi
"$APKSIGNER" verify "$APK" >/dev/null

echo "== 5/6 delivery =="
mkdir -p "$OUT"
cp "$APK" "$OUT/Shobdokosh-Exam-2.0-preview.apk"
(cd "$OUT" && sha256sum Shobdokosh-Exam-2.0-preview.apk > SHA256SUMS.txt)

echo "== 6/6 source zip =="
cd /home/user
rm -f "$OUT/shobdokosh-exam-source.zip"
zip -qr "$OUT/shobdokosh-exam-source.zip" exam-app \
  -x 'exam-app/app/build/*' 'exam-app/.gradle/*' 'exam-app/local.properties' 'exam-app/test-output/*'
ls -l "$OUT"
