# File Unlocker 2.0 🔓

> **Delete locked files. Recover anything. finally.**

Windows has a problem: files get stuck, processes hold them hostage, and there's no undo for deletion. This fixes both.

## What it does

| Action | Description |
|--------|-------------|
| **Check Locks** | Shows exactly which processes are holding your file |
| **Unlock & Delete** | Kills the lock, deletes the file, saves a backup |
| **Unlock & Rename** | Frees the file so you can rename it |
| **Undo History** | Every deleted file is backed up — restore anytime |
| **Shell Integration** | Right-click any file in Explorer → instantly unlock |

## The "Undo" trick

When you delete a file through File Unlocker, it's automatically saved to a hidden backup location. You can restore it from the **Undo History** tab — even hours later. No other Windows tool does this.

## Quick start

```bash
python main.py --gui
```

Or double-click `START_HERE.bat`.

### CLI mode

```bash
# Check locks
python main.py --from-shell "C:\path\to\file" --action check

# Unlock & delete with backup
python main.py --from-shell "C:\path\to\file" --action delete

# Register shell context menu
python main.py --register
```

## How it works

```
┌─────────────────────────────────────────────────────────┐
│  Restart Manager API (rstrtmgr.dll)                     │
│  → Finds processes holding file locks                   │
├─────────────────────────────────────────────────────────┤
│  TerminateProcess (kernel32)                            │
│  → Kills locking processes                              │
├─────────────────────────────────────────────────────────┤
│  Backup system (hidden %LOCALAPPDATA%\.FileUnlockerBackups)│
│  → Every delete creates a restore point                 │
├─────────────────────────────────────────────────────────┤
│  Shell extension (registry)                             │
│  → Right-click menu in Explorer                         │
└─────────────────────────────────────────────────────────┘
```

## Requirements

- Windows 10/11
- Python 3.10+ (standard library only — no pip needed)

## Build standalone exe

```bash
pip install pyinstaller
python build.py
# dist/FileUnlocker.exe
```

---

**Why this exists:** Windows has no built-in way to see what's locking a file, no native undo for deletion, and third-party tools are either paid, outdated, or ugly. This is free, open, and clean.
