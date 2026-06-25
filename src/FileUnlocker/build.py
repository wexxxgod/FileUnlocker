#!/usr/bin/env python3
"""
Build standalone executable using PyInstaller.
Run: python build.py
"""
import os
import sys
import shutil
import subprocess

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(PROJECT_DIR, "dist")
RESOURCES_DIR = os.path.join(PROJECT_DIR, "resources")

PYINSTALLER_ARGS = [
    "pyinstaller",
    "--onefile",
    "--windowed",
    "--name", "FileUnlocker",
    "--icon", os.path.join(RESOURCES_DIR, "icon.ico") if os.path.exists(os.path.join(RESOURCES_DIR, "icon.ico")) else "",
    "--add-data", f"{PROJECT_DIR}{os.pathsep}.",
    "--hidden-import", "core",
    "--hidden-import", "ui",
    "--hidden-import", "core.unlocker",
    "--hidden-import", "core.process",
    "--hidden-import", "core.backup",
    "--hidden-import", "core.shell",
    "--hidden-import", "core.native",
    "--hidden-import", "ui.app",
    "--hidden-import", "ui.styles",
    "--clean",
    "--noconfirm",
    os.path.join(PROJECT_DIR, "main.py"),
]


def create_icon():
    icon_dir = os.path.join(PROJECT_DIR, "resources")
    os.makedirs(icon_dir, exist_ok=True)
    icon_path = os.path.join(icon_dir, "icon.ico")
    if not os.path.exists(icon_path):
        try:
            import base64
            ico_b64 = (
                "AAABAAEAEBAAAAEAIABoBAAAFgAAACgAAAAQAAAAIAAAAAEAIAAAAAAA"
                "AAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD/"
                "//////8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
            )
            with open(icon_path, "wb") as f:
                f.write(base64.b64decode(ico_b64))
        except Exception:
            pass
    return icon_path if os.path.exists(icon_path) else None


def main():
    icon_path = create_icon()
    if icon_path:
        args = []
        for a in PYINSTALLER_ARGS:
            if a == "--icon" and os.path.exists(icon_path):
                args.extend(["--icon", icon_path])
            elif a and not a.startswith("--icon"):
                args.append(a)
    else:
        args = [a for a in PYINSTALLER_ARGS if not a.startswith("--icon")]

    f_args = [a for a in args if a]

    print("Building File Unlocker with PyInstaller...")
    print(f"Command: {' '.join(fArgs)}")

    try:
        result = subprocess.run(f_args, cwd=PROJECT_DIR, check=True)
        print(f"\n✅ Build complete!")
        print(f"📦 Executable: {os.path.join(OUTPUT_DIR, 'FileUnlocker.exe')}")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Build failed: {e}")
        return 1
    except FileNotFoundError:
        print("\n❌ PyInstaller not found. Install it:")
        print("   pip install pyinstaller")
        return 1


if __name__ == "__main__":
    sys.exit(main())
