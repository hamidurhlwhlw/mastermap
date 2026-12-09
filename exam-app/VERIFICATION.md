# যাচাই প্রতিবেদন

স্বয়ংক্রিয়ভাবে তৈরি: 2026-12-09 13:51 UTC

## যা পরীক্ষা করা হয়েছে (এই পরিবেশে)

| পরীক্ষা | ফল |
|---|---|
| অ্যাসেট/ডেটা প্রি-ফ্লাইট (`check_project.py`) | উত্তীর্ণ |
| APK বিল্ড (`gradle :app:assembleDebug`) | উত্তীর্ণ — `app/build/outputs/apk/debug/app-debug.apk` |
| APK ম্যানিফেস্টে INTERNET অনুমতি | নেই (যাচাই: `aapt2 dump permissions`) |
| অফলাইন UI পরীক্ষা (`tools/test_web.py`) | উত্তীর্ণ — সব স্ক্রিন, সার্চ, বই-পৃষ্ঠা, শব্দ, পরীক্ষা ট্যাব, কুইজ, বুকমার্ক, ডার্ক মোড |
| বাইরের অনুরোধ ব্লক করে রিলোড | কাজ করেছে, কোনো বাইরের অনুরোধ যায়নি |
| ডেটা রিলিজ-গেট (`release_gate.py`) | ব্যর্থ — প্রত্যাশিত, কারণ বই অসম্পূর্ণ |

### প্রি-ফ্লাইট আউটপুট

```
{
 "ok": true,
 "problems": [],
 "notes": [],
 "counts": {
  "pagesTotal": 963,
  "pagesWithOcr": 963,
  "pagesReviewed": 0,
  "questions": 2,
  "words": 189,
  "flags": 44,
  "postRecords": 388,
  "organizations": 45,
  "examSourcePages": 94,
  "examSourcePagesWithoutQuestions": 146,
  "bankEvidenceSamples": 2,
  "pagesWithQuestionLikeLines": 494,
  "pagesLowQuality": 588,
  "bookCitations": 994,
  "bookCitationsDistinct": 584,
  "draftQuestions": 1548,
  "draftQuestionsWithOptions": 257
 },
 "dataBytes": 5454699
}
```

### ডেটা রিলিজ-গেট আউটপুট

```
{
  "release_ready": false,
  "database": "/home/user/book-transcription/book-work-in-progress.sqlite",
  "total_pages": 963,
  "structured_questions": 2,
  "blocking_issues": [
    "shekor: only 0/420 pages fully verified",
    "mp3: only 0/543 pages fully verified",
    "unreviewed question transcription: 2",
    "answers not independently verified: 2"
  ],
  "note": "Data completeness only; APK build, offline operation, UI, safety and device installation require separate tests."
}
```

## যা পরীক্ষা করা হয়নি (এবং কেন)

* **আসল Android ফোনে ইনস্টল/চালানো** — এই পরিবেশে ফোন বা KVM এমুলেটর নেই। তাই APK তৈরি ও স্বাক্ষর যাচাই হয়েছে, চালানো হয়নি।
* **OCR নির্ভুলতা** — কোনো পৃষ্ঠা হাতে মিলিয়ে যাচাই করা হয়নি; তাই কিছুই “যাচাইকৃত” নয়।
* **প্রশ্নের সঠিকতা/পরীক্ষায় উপস্থিতি** — মূল প্রশ্নপত্র পাওয়া যায়নি।

উপরের তালিকা না মেলানো পর্যন্ত অ্যাপ নিজেকে “সম্পূর্ণ” বলবে না; হোম স্ক্রিনে বর্তমান কভারেজ দেখানো থাকে।
