@echo off
title Shobdokosh - Install in Chrome
cd /d "%~dp0"
echo.
echo   ============================================
echo    SHOB DOKOSH - Chrome Install Helper
echo   ============================================
echo.
where python >nul 2>nul
if %errorlevel%==0 (
    python INSTALL-ME.py
    goto :end
)
where py >nul 2>nul
if %errorlevel%==0 (
    py INSTALL-ME.py
    goto :end
)
echo   Python not found on this PC.
echo.
echo   Option A) Install Python from https://python.org (tick "Add to PATH")
echo             then double-click this file again.
echo   Option B) Just double-click index.html and use Chrome menu:
echo             Cast, save and share ^> Create shortcut ^> Open as window
echo.
pause
:end
