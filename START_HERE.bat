@echo off
title File Unlocker 2.0
cd /d "%~dp0src\FileUnlocker"

echo.
echo   ============================================
echo     File Unlocker 2.0
echo     Unlock locked files / Undo deletion
echo   ============================================
echo.

:: Try to find Python
set PYTHON=
for %%p in (python python3 py) do (
    for /f "delims=" %%v in ('where %%p 2^>nul') do (
        set PYTHON=%%v
        goto :found
    )
)

:: Try MSYS2 Python
if exist "%LOCALAPPDATA%\..\..\msys64\ucrt64\bin\python.exe" (
    set PYTHON=%LOCALAPPDATA%\..\..\msys64\ucrt64\bin\python.exe
    goto :found
)

:: Try common locations
if exist "C:\msys64\ucrt64\bin\python.exe" (
    set PYTHON=C:\msys64\ucrt64\bin\python.exe
    goto :found
)
if exist "C:\Python312\python.exe" (
    set PYTHON=C:\Python312\python.exe
    goto :found
)
if exist "C:\Python311\python.exe" (
    set PYTHON=C:\Python311\python.exe
    goto :found
)

:found
if "%PYTHON%"=="" (
    echo   Python not found!
    echo   Please install Python from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo   Using: %PYTHON%
echo.

"%PYTHON%" main.py --gui

if errorlevel 1 (
    echo.
    echo   An error occurred. Press any key to exit.
    pause
)
