#!/bin/bash
cd "$(dirname "$0")"
echo
echo "  শব্দকোষ — ইনস্টল হেল্পার চালু হচ্ছে…"
echo
if command -v python3 >/dev/null 2>&1; then
  python3 INSTALL-ME.py
else
  echo "  Python 3 পাওয়া যায়নি। অথবা শুধু index.html খুলে Chrome মেনু ব্যবহার করুন।"
  read -p "  Enter চাপুন…"
fi
