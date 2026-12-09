from pathlib import Path
import shutil,re
P=Path('/home/user/shobdokosh-android')
def put(p,s):
 f=P/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s)
put('settings.gradle','''pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories { google(); mavenCentral() } }
rootProject.name = 'Shobdokosh'
include ':app'
''')
put('build.gradle',"plugins { id 'com.android.application' version '8.7.3' apply false }\n")
put('gradle.properties','android.useAndroidX=true\norg.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8\n')
put('app/build.gradle','''plugins { id 'com.android.application' }
android {
 namespace 'bd.shobdokosh.offline'
 compileSdk 35
 defaultConfig {
  applicationId 'bd.shobdokosh.offline'
  minSdk 23
  targetSdk 35
  versionCode 1
  versionName '0.1-preview'
 }
 compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }
}
dependencies { implementation 'androidx.webkit:webkit:1.12.1' }
''')
put('app/src/main/AndroidManifest.xml','''<manifest xmlns:android="http://schemas.android.com/apk/res/android">
 <application android:label="শব্দকোষ" android:icon="@drawable/app_icon" android:theme="@android:style/Theme.Material.Light.NoActionBar" android:allowBackup="false" android:supportsRtl="true" android:usesCleartextTraffic="false">
  <activity android:name=".MainActivity" android:exported="true">
   <intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter>
  </activity>
 </application>
</manifest>
''')
put('app/src/main/java/bd/shobdokosh/offline/MainActivity.java','''package bd.shobdokosh.offline;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;
import android.view.View;
import androidx.webkit.WebViewAssetLoader;

public class MainActivity extends Activity {
 private WebView web;
 private static final String HOME = "https://appassets.androidplatform.net/assets/index.html";
 @Override public void onCreate(Bundle state) {
  super.onCreate(state);
  web = new WebView(this);
  // Respect status/navigation bars, including edge-to-edge enforcement on Android 15.
  web.setOnApplyWindowInsetsListener((v, i) -> {
   v.setPadding(i.getSystemWindowInsetLeft(), i.getSystemWindowInsetTop(),
       i.getSystemWindowInsetRight(), i.getSystemWindowInsetBottom());
   return i;
  });
  setContentView(web);
  WebSettings settings = web.getSettings();
  settings.setJavaScriptEnabled(true);
  settings.setDomStorageEnabled(true);
  settings.setAllowFileAccess(false);
  settings.setAllowContentAccess(false);
  settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
  final WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
      .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this)).build();
  web.setWebViewClient(new WebViewClient() {
   @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
    return loader.shouldInterceptRequest(r.getUrl());
   }
   @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
    return !"appassets.androidplatform.net".equals(r.getUrl().getHost());
   }
  });
  if (state == null || web.restoreState(state) == null) web.loadUrl(HOME);
 }
 @Override protected void onSaveInstanceState(Bundle out) { web.saveState(out); super.onSaveInstanceState(out); }
 @Override public void onBackPressed() { if (web.canGoBack()) web.goBack(); else super.onBackPressed(); }
 @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
''')
assets=P/'app/src/main/assets';assets.mkdir(parents=True,exist_ok=True)
s=Path('/home/user/shobdokosh-pwa/index.html').read_text()
s=s.replace("if ('serviceWorker' in navigator &&", "if (false && 'serviceWorker' in navigator &&")
s=s.replace("if (typeof num === 'string') return", "if (typeof num === 'string' && !/^\\d+$/.test(num)) return")
s=s.replace("<body>",'''<body>
<div style="background:#fff1ca;color:#5a3200;padding:12px;font-size:13px">পরীক্ষামূলক সংস্করণ: সব সরকারি/বেসরকারি পরীক্ষার তথ্য এখনো সম্পূর্ণ নয়। কিছু উত্তর ও তারিখ যাচাই বাকি।</div>''',1)
s += '\n<style>#installTopBtn{display:none!important}</style>\n'
(assets/'index.html').write_text(s)
shutil.copytree('/home/user/shobdokosh-pwa/icons',assets/'icons',dirs_exist_ok=True)
(P/'app/src/main/res/drawable').mkdir(parents=True,exist_ok=True)
shutil.copy('/home/user/shobdokosh-pwa/icons/icon-192.png',P/'app/src/main/res/drawable/app_icon.png')
put('.gitignore','.gradle/\n**/build/\nlocal.properties\n*.jks\n*.keystore\n')
put('.github/workflows/build-apk.yml','''name: Build Android APK
on:
  push:
    branches: [main, master]
  workflow_dispatch:
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'
      - uses: android-actions/setup-android@v3
      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.9'
      - name: Verify bundled offline project
        run: python3 tools/check-project.py
      - name: Install Android SDK components
        run: sdkmanager "platforms;android-35" "build-tools;35.0.0"
      - name: Build debug APK and lint
        run: gradle --no-daemon :app:assembleDebug :app:lintDebug
      - name: Name APK and write checksum
        run: |
          mkdir -p output
          cp app/build/outputs/apk/debug/app-debug.apk output/Shobdokosh-preview.apk
          cd output && sha256sum Shobdokosh-preview.apk > SHA256SUMS.txt
      - name: Upload installable APK
        uses: actions/upload-artifact@v4
        with:
          name: Shobdokosh-Android-APK
          path: output/*
          if-no-files-found: error
          retention-days: 30
''')
put('tools/check-project.py','''from pathlib import Path
import xml.etree.ElementTree as ET
p=Path(__file__).resolve().parents[1]
ET.parse(p/'app/src/main/AndroidManifest.xml')
s=(p/'app/src/main/assets/index.html').read_text()
assert 'REAL_QS' in s and 'DOMContentLoaded' in s
assert 'android.permission.INTERNET' not in (p/'app/src/main/AndroidManifest.xml').read_text()
assert (p/'app/src/main/res/drawable/app_icon.png').is_file()
assert 'WebViewAssetLoader' in (p/'app/src/main/java/bd/shobdokosh/offline/MainActivity.java').read_text()
print('PASS: XML, bundled app, offline permission policy, icon, local asset loader')
''')
put('BUILD-NOTES.md','''# Build approach and limitations
Workflow adapted to this project from the build/upload pattern in:
https://github.com/amirisback/automated-build-android-app-with-github-action/blob/master/.github/workflows/android-ci-generate-apk-aab-upload.yml

This is a new minimal native Android WebView wrapper, not a copy of that repository's Android app. No Capacitor or Cordova is required. AndroidX WebViewAssetLoader serves packaged files locally. INTERNET permission is deliberately absent. JavaScript and DOM storage support local search, quizzes and preferences.

Uses Gradle Actions with Gradle 8.9 instead of a Gradle wrapper; therefore no gradlew is required. Android Gradle Plugin 8.7.3, SDK 35 and Java 17 are selected explicitly.

Status: source/asset checks only in this workspace. GitHub Actions has NOT been run; Android APK compilation, installation and airplane-mode testing have NOT been verified. This is NOT a finished tested APK.

Debug APK is automatically signed for testing. Runner debug keys may change between builds, preventing in-place updates; uninstalling loses local progress. Use a securely stored stable release key for a durable production release. Never upload a private signing key in the source ZIP.

Data is an unfinished preview, not a complete 2013–2026 government/non-government exam collection. Some answer keys, classifications, dates and citations still need review. Do not rely on the question bank as an authoritative answer key.
''')
