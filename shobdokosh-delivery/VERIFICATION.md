# শব্দকোষ Android — যাচাই প্রতিবেদন

## পরীক্ষিত ফল
- Java 17 + Gradle 8.9 + Android Gradle Plugin 8.7.3 দিয়ে Android APK build: **BUILD SUCCESSFUL**।
- সব lint task নতুন করে চালানো হয়েছে (`--rerun-tasks`): **No issues found**। JavaScript প্রয়োজনীয় হওয়ায় সেই lint advisory-তে কারণসহ সীমিত suppression আছে; remote scripts, INTERNET permission বা JavaScript bridge নেই।
- Android SDK `apksigner verify`: **Verifies**, v1 এবং v2 signature valid। Certificate: Android Debug।
- Android SDK `aapt dump badging`: package `bd.shobdokosh.offline`, launchable `MainActivity`, minimum SDK 23, target SDK 35, version `1.0-selected`।
- APK ZIP integrity: PASS। Manifest ও compiled DEX আছে।
- APK-এর packaged HTML এবং পরীক্ষা করা source HTML byte-for-byte একই: PASS।
- Web UI mobile-sized desktop Chromium-এ তিন দফা পরীক্ষা করা হয়েছে; প্রতিবার আটটি screen ও ১০০টি random quiz-key check (মোট ৩০০): PASS।
- ওই web পরীক্ষায় localStorage progress persistence: PASS; JavaScript error: ০।
- app-এ সব তথ্য/আইকন bundled এবং Internet permission অনুপস্থিত: static inspection PASS।

## যা পরীক্ষা হয়নি
**Android emulator বা বাস্তব Android ফোনে APK install, launch ও airplane-mode পরীক্ষা করা হয়নি।** Desktop Chromium-এর ফল Android WebView-এর সরাসরি পরীক্ষা নয়। Signature valid হওয়া বা manifest সঠিক থাকা আপনার নির্দিষ্ট ফোনে successful install প্রমাণ করে না। GitHub Actions workflow প্রস্তুত আছে, কিন্তু build এখানে স্থানীয় Android SDK দিয়ে করা হয়েছে, GitHub-এ নয়।

## ডেটা নির্বাচন
আগের খসড়ার অস্পষ্ট/ভুল বা পুনঃযাচাই-বাকি bulk প্রশ্ন বাদ দেওয়া হয়েছে। নির্বাচিত সংস্করণে ২৮টি উৎস-মেলানো প্রশ্ন (সরকারি প্রাথমিক ১৯, বেসরকারি শিক্ষক নিবন্ধন ৮, বিসিএস ১) রয়েছে। উত্তরগুলো প্রকাশিত শিক্ষামূলক সমাধান থেকে নির্বাচিত—সরকারি final answer key বলে দাবি করা হয়নি। প্রতিটি নির্বাচিত প্রশ্নে পরীক্ষার নাম, তারিখ ও উৎস দেখানো হয়। এটি ২০১৩–২০২৬ সময়সীমার সব পরীক্ষার পূর্ণ সংগ্রহ নয়।

সাধারণ শব্দকোষের তথ্যকে পরীক্ষায় উপস্থিতির প্রমাণ ছাড়া exam-tag দেওয়া হয়নি। মূল MCQ বিকল্প অনুপস্থিত থাকা ৮টি NTRCA প্রশ্ন Q&A হিসেবে আছে এবং বাস্তব-MCQ quiz pool-এ ঢোকেনি।

## সরবরাহ করা প্রমাণ
- `Android-build.txt`
- `Android-lint-run.txt` এবং `Android-lint.txt`
- `APK-signature.txt`
- `APK-compatibility.txt`
- `web-check-2.json`, `web-check-3.json`
- `SHA256SUMS.txt`

## সতর্কতা
এটি debug-signed personal sideload APK; Play Store production release নয়। ভবিষ্যতের অন্য-key build-এর সঙ্গে update compatibility নিশ্চিত নয়। কোনো Play Protect সতর্কতা এলে যাচাই ছাড়া bypass করবেন না।
