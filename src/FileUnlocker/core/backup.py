import os
import json
import time
import shutil
import hashlib
import threading
from datetime import datetime
from pathlib import Path

BACKUP_DIR_NAME = ".FileUnlockerBackups"
BACKUP_INDEX_FILE = "backup_index.json"
BACKUP_MAX_AGE_HOURS = 72
BACKUP_MAX_COUNT = 100

_backup_lock = threading.Lock()

def get_backup_root():
    return os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), BACKUP_DIR_NAME)


def ensure_backup_root():
    backup_root = get_backup_root()
    os.makedirs(backup_root, exist_ok=True)
    return backup_root


def load_index():
    index_path = os.path.join(get_backup_root(), BACKUP_INDEX_FILE)
    if not os.path.exists(index_path):
        return []
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_index(index):
    with _backup_lock:
        index_path = os.path.join(get_backup_root(), BACKUP_INDEX_FILE)
        try:
            with open(index_path, "w", encoding="utf-8") as f:
                json.dump(index, f, ensure_ascii=False, indent=2)
        except IOError:
            pass


def add_backup(original_path):
    abs_path = os.path.abspath(original_path)
    if not os.path.exists(abs_path):
        return None

    is_dir = os.path.isdir(abs_path)

    backup_root = ensure_backup_root()
    timestamp = int(time.time() * 1000)
    file_hash = hashlib.md5(abs_path.encode("utf-8")).hexdigest()[:12]
    backup_name = f"{timestamp}_{file_hash}_{os.path.basename(abs_path) or 'root'}"

    if is_dir:
        backup_path = os.path.join(backup_root, backup_name)
    else:
        backup_path = os.path.join(backup_root, backup_name)

    try:
        if is_dir:
            shutil.copytree(abs_path, backup_path, symlinks=True, ignore_dangling_symlinks=True)
        else:
            shutil.copy2(abs_path, backup_path)

        entry = {
            "id": f"{timestamp}_{file_hash}",
            "original_path": abs_path,
            "backup_path": backup_path,
            "timestamp": timestamp,
            "is_dir": is_dir,
            "size": get_dir_size(backup_path) if is_dir else os.path.getsize(abs_path),
            "name": os.path.basename(abs_path) or abs_path,
        }

        index = load_index()
        index.insert(0, entry)

        while len(index) > BACKUP_MAX_COUNT:
            old = index.pop()
            remove_backup_file(old)

        cutoff = time.time() * 1000 - BACKUP_MAX_AGE_HOURS * 3600 * 1000
        index = [e for e in index if e["timestamp"] >= cutoff and os.path.exists(e.get("backup_path", ""))]
        save_index(index)

        return entry
    except (shutil.Error, IOError, OSError) as e:
        return None


def get_dir_size(path):
    total = 0
    try:
        for dirpath, dirnames, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    total += os.path.getsize(fp)
                except OSError:
                    pass
    except OSError:
        pass
    return total


def remove_backup_file(entry):
    backup_path = entry.get("backup_path", "")
    if os.path.exists(backup_path):
        try:
            if entry.get("is_dir"):
                shutil.rmtree(backup_path, ignore_errors=True)
            else:
                os.remove(backup_path)
        except OSError:
            pass


def restore_backup(backup_id):
    index = load_index()
    for entry in index:
        if entry["id"] == backup_id:
            backup_path = entry["backup_path"]
            original_path = entry["original_path"]
            is_dir = entry.get("is_dir", False)

            if not os.path.exists(backup_path):
                return False, "Backup file not found"

            try:
                if os.path.exists(original_path):
                    if is_dir:
                        shutil.rmtree(original_path, ignore_errors=True)
                    else:
                        os.remove(original_path)

                parent = os.path.dirname(original_path)
                os.makedirs(parent, exist_ok=True)

                if is_dir:
                    shutil.copytree(backup_path, original_path, symlinks=True)
                else:
                    shutil.copy2(backup_path, original_path)

                return True, f"Restored to: {original_path}"
            except (shutil.Error, IOError, OSError) as e:
                return False, str(e)

    return False, "Backup not found in index"


def backup_file_before_delete(file_path):
    return add_backup(file_path)


def clean_old_backups():
    index = load_index()
    cutoff = time.time() * 1000 - BACKUP_MAX_AGE_HOURS * 3600 * 1000
    new_index = []
    for entry in index:
        if entry["timestamp"] < cutoff:
            remove_backup_file(entry)
        elif not os.path.exists(entry.get("backup_path", "")):
            remove_backup_file(entry)
        else:
            new_index.append(entry)
    save_index(new_index)
    return len(index) - len(new_index)


def get_backup_history():
    index = load_index()
    result = []
    for entry in index:
        exists = os.path.exists(entry.get("backup_path", ""))
        entry["backup_exists"] = exists
        result.append(entry)
    return result


def format_timestamp(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000).strftime("%Y-%m-%d %H:%M:%S")


def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024*1024):.1f} MB"
    else:
        return f"{size_bytes / (1024*1024*1024):.2f} GB"
