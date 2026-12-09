# Android build implementation

The build → artifact workflow pattern follows the user-supplied example:
https://github.com/amirisback/automated-build-android-app-with-github-action/blob/master/.github/workflows/android-ci-generate-apk-aab-upload.yml

This is a minimal native Java Android WebView project, not a copy of that repository's app. No Capacitor, Cordova or third-party runtime library is required. WebViewClient.shouldInterceptRequest serves bundled assets under a fixed HTTPS-shaped local origin. No web server or DNS request is required. INTERNET permission is absent; external navigation is blocked, file/content access disabled, and no JavaScript-to-native bridge exposed. JavaScript is required only for packaged search/quiz code; that intentional use is documented at the lint suppression.

Build toolchain: Android Gradle Plugin 8.7.3, Gradle 8.9, Java 17, compile/target SDK 35, minimum SDK 23. CI uses gradle/actions/setup-gradle rather than gradlew. CI is prepared but has not been run on GitHub. Local Android SDK build and lint were run in the workspace; see VERIFICATION.md.

The delivered APK uses Android's debug signing certificate for personal sideloading. It is not Play Store-published or production-release signed. A stable, private release key must be managed separately for long-term production updates. Do not commit a private keystore. Each fresh GitHub runner can generate a different debug key, making in-place upgrades incompatible.

Bundled data was narrowed after review; older unverified bulk BCS data is not included in the Android APK. REVIEWED-DATA.json records the selected question sources. General dictionary items are not claimed to have appeared in exams without supporting evidence.

No Android emulator or real Android phone was available for actual install/launch/airplane-mode tests. APK signature and static compatibility checks are not a substitute for those device tests.
