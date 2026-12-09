# শব্দকোষ — Android APK

## ফোনে ইনস্টল
1. `Shobdokosh.apk` ফাইলটি Chrome দিয়ে ডাউনলোড করুন। ZIP বা source project লাগবে না।
2. ডাউনলোড করা APK-তে ট্যাপ করুন।
3. Android চাইলে যে app দিয়ে ফাইল খুলছেন, শুধু সেটির জন্য **Allow from this source** অনুমতি দিন।
4. **Install → Open** চাপুন। ইনস্টলের পরে ওই অনুমতি বন্ধ করে দিতে পারেন।
5. Play Protect বন্ধ করবেন না। কোনো নিরাপত্তা সতর্কতা এলে যাচাই ছাড়া অতিক্রম করবেন না।

এটি Chrome-এর ⋮ → Install PWA নয়; Chrome দিয়ে ডাউনলোড করা Android APK। Netlify, GitHub Pages, localhost server বা Python লাগবে না।

## কী আছে
- ৬৮টি এককথায় প্রকাশ।
- ৬২টি সমার্থক শব্দগুচ্ছ।
- ৫২ জোড়া বিপরীত শব্দ।
- ৮৩টি সংক্ষিপ্ত রূপ।
- ১৫টি পারিভাষিক শব্দ।
- ২৮টি উৎস-মেলানো নির্বাচিত প্রশ্ন: সরকারি প্রাথমিক শিক্ষক নিয়োগ (১৯টি), বেসরকারি শিক্ষক নিবন্ধন (৮টি), ৪৪তম বিসিএস (১টি)।
- Search, light/dark theme, model quiz এবং ফোনে quiz progress সংরক্ষণ।

## তথ্যের সীমা
আপনার সর্বশেষ নির্বাচন অনুযায়ী সীমিত, উৎস-মেলানো সংগ্রহ রাখা হয়েছে। এটি ২০১৩–২০২৬ সালের প্রতিটি সরকারি/বেসরকারি পরীক্ষার পূর্ণ সংগ্রহ নয়। উৎসে পাওয়া সমাধান সরকারি final answer key-এর বিকল্প নয়। প্রশ্নে পরীক্ষার নাম, তারিখ ও উৎস দেখানো হয়। সাধারণ শব্দকোষের যেসব শব্দের পরীক্ষার প্রমাণ পাওয়া যায়নি, সেগুলোর জন্য পরীক্ষায় আসার দাবি করা হয়নি। মূল বিকল্প পাওয়া যায়নি এমন NTRCA প্রশ্ন Q&A হিসেবে দেখানো হয়; সেগুলোকে বাস্তব MCQ হিসেবে quiz-এ ব্যবহার করা হয়নি।

ভুল/অস্পষ্ট পুরোনো ডেটা বাদ দেওয়ায় এই নির্বাচিত সংস্করণের প্রশ্নসংখ্যা আগের খসড়ার চেয়ে কম।

## অফলাইন ও গোপনীয়তা
সব HTML, তথ্য ও icon APK-তেই থাকে। অ্যাপ Internet permission চায় না; প্রথমবার খোলার জন্যও ওয়েব হোস্টিং লাগে না। Quiz progress আপনার ফোনের WebView local storage-এ থাকে; uninstall/clear storage করলে মুছে যাবে।

## সামঞ্জস্য ও পরীক্ষা
- APK-এর minimum Android version: Android 6 (API 23)। এটি manifest-এর requirement, প্রতিটি Android version-এ বাস্তব পরীক্ষা করার দাবি নয়।
- Android Gradle build, lint এবং APK signature verification-এর ফল `VERIFICATION.md`-এ আছে।
- ফোন-আকারের desktop Chromium-এ ৮টি screen, random quiz answer matching ও progress persistence পরীক্ষা করা হয়েছে।
- **বাস্তব Android ফোন বা Android emulator-এ install/launch/airplane-mode পরীক্ষা করা হয়নি।** আপনার নির্দিষ্ট ফোনে সফল install নিশ্চিত বলে দাবি করছি না।

## Signing
এটি ব্যক্তিগতভাবে ইনস্টলের উপযোগী debug-signed build; Google Play-এ প্রকাশিত production release নয়। ভবিষ্যতে অন্য signing key-এর build ইনস্টল করতে পুরোনো app সরাতে হতে পারে; তাতে progress মুছবে।

## GitHub থেকে আবার build (ঐচ্ছিক)
Source ZIP Extract করে ভেতরের app/, tools/, settings.gradle, build.gradle, gradle.properties repository root-এ upload করুন। .github/workflows/build-apk.yml-ও অবশ্যই রাখুন; hidden folder upload না হলে GitHub-এর Create new file দিয়ে এই নাম দিয়ে ফাইলের লেখা paste করুন। Actions → Build Android APK → Run workflow → সফল হলে Shobdokosh-Android-APK artifact ডাউনলোড করুন। ZIP-এর ভেতরে APK থাকবে।
