@echo off
title Dibosh Master - Local Server
cd /d "%~dp0"
where python >nul 2>nul && (start "" http://localhost:8000 & python start-server.py & goto :eof)
where py >nul 2>nul && (start "" http://localhost:8000 & py start-server.py & goto :eof)
echo.
echo  Python পাওয়া যায়নি। অনুগ্রহ করে python.org থেকে Python ইনস্টল করুন,
echo  অথবা ফোল্ডারটি Netlify Drop-এ (https://app.netlify.com/drop) ফেলে দিন —
echo  সাথে সাথে HTTPS লিংক পাবেন, সেখানে Chrome-এ ⊕ ইনস্টল বাটন আসবে।
echo.
pause
