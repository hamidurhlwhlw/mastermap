@echo off
title Shobdokosh - Local Server
cd /d "%~dp0"
where python >nul 2>nul && (start "" http://localhost:8081 & python start-server.py & goto :eof)
where py >nul 2>nul && (start "" http://localhost:8081 & py start-server.py & goto :eof)
echo.
echo  Python not found. Install Python from python.org,
echo  OR drop this folder on https://app.netlify.com/drop for a free HTTPS link.
echo  Then open Chrome -^> Install icon.
echo.
pause
