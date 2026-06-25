@echo off
title File Unlocker 2.0
echo Starting File Unlocker 2.0...
echo.

"%~dp0..\..\..\msys64\ucrt64\bin\python.exe" "%~dp0main.py" --gui

if errorlevel 1 (
    echo.
    echo An error occurred. Press any key to exit.
    pause >nul
)
