import os
import sys
import ctypes
import winreg
import subprocess

APP_NAME = "File Unlocker"
APP_REG_PATH = r"Software\FileUnlocker"
CONTEXT_MENU_KEY = r"*\shell\FileUnlocker"
CONTEXT_MENU_DIR_KEY = r"Directory\shell\FileUnlocker"

COMMANDS = {
    "unlock_delete": {
        "name": "Unlock && Delete",
        "description": "Force unlock and delete file",
        "cmd": "--action delete",
    },
    "unlock_rename": {
        "name": "Unlock && Rename",
        "description": "Unlock and rename file",
        "cmd": "--action rename",
    },
    "check_locks": {
        "name": "Check Locks",
        "description": "Show what processes are locking this file",
        "cmd": "--action check",
    },
}


def get_app_exe_path():
    if getattr(sys, "frozen", False):
        return sys.executable
    return sys.executable


def register_shell_extensions():
    exe_path = get_app_exe_path()
    app_key = f'"{exe_path}" --from-shell "%1"'

    try:
        _create_reg_key(winreg.HKEY_CURRENT_USER,
            CONTEXT_MENU_KEY, "", APP_NAME)
        _create_reg_key(winreg.HKEY_CURRENT_USER,
            CONTEXT_MENU_KEY, "Icon", f'"{exe_path}",0')
        _create_reg_key(winreg.HKEY_CURRENT_USER,
            CONTEXT_MENU_KEY, "NoWorkingDirectory", "")

        for cmd_key, cmd_info in COMMANDS.items():
            sub_key = rf"{CONTEXT_MENU_KEY}\shell\{cmd_key}"
            _create_reg_key(winreg.HKEY_CURRENT_USER, sub_key, "", cmd_info["name"])
            _cmd = f'{app_key} {cmd_info["cmd"]}'
            _create_reg_key(winreg.HKEY_CURRENT_USER, rf"{sub_key}\command", "", _cmd)

        _create_reg_key(winreg.HKEY_CURRENT_USER,
            CONTEXT_MENU_DIR_KEY, "", APP_NAME)
        _create_reg_key(winreg.HKEY_CURRENT_USER,
            CONTEXT_MENU_DIR_KEY, "Icon", f'"{exe_path}",0')

        for cmd_key, cmd_info in COMMANDS.items():
            sub_key = rf"{CONTEXT_MENU_DIR_KEY}\shell\{cmd_key}"
            _create_reg_key(winreg.HKEY_CURRENT_USER, sub_key, "", cmd_info["name"])
            _cmd = f'{app_key} {cmd_info["cmd"]}'
            _create_reg_key(winreg.HKEY_CURRENT_USER, rf"{sub_key}\command", "", _cmd)

        return True, "Shell extensions registered"
    except Exception as e:
        return False, str(e)


def unregister_shell_extensions():
    try:
        _delete_reg_tree(winreg.HKEY_CURRENT_USER,
            CONTEXT_MENU_KEY.split("\\", 1)[1] if "\\" in CONTEXT_MENU_KEY else CONTEXT_MENU_KEY)
    except Exception:
        pass

    try:
        _delete_reg_tree(winreg.HKEY_CURRENT_USER, CONTEXT_MENU_DIR_KEY)
    except Exception:
        pass

    return True, "Shell extensions unregistered"


def is_registered():
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, CONTEXT_MENU_KEY,
            0, winreg.KEY_READ
        )
        winreg.CloseKey(key)
        return True
    except WindowsError:
        return False


def _create_reg_key(hkey, path, name, value):
    key = winreg.CreateKeyEx(hkey, path, 0, winreg.KEY_WRITE)
    try:
        winreg.SetValueEx(key, name, 0, winreg.REG_SZ, str(value))
    except TypeError:
        winreg.SetValueEx(key, name, 0, winreg.REG_SZ, value)
    finally:
        winreg.CloseKey(key)


def _delete_reg_tree(hkey, sub_key):
    try:
        winreg.DeleteKeyEx(hkey, sub_key, winreg.KEY_WOW64_64KEY, 0)
    except WindowsError:
        pass
    try:
        key = winreg.OpenKey(hkey, sub_key, 0, winreg.KEY_READ)
        try:
            i = 0
            while True:
                try:
                    child = winreg.EnumKey(key, i)
                    _delete_reg_tree(hkey, f"{sub_key}\\{child}")
                    i = 0
                except WindowsError:
                    break
        finally:
            winreg.CloseKey(key)
        winreg.DeleteKeyEx(hkey, sub_key, winreg.KEY_WOW64_64KEY, 0)
    except WindowsError:
        pass


def handle_shell_invocation(file_path, action):
    from .unlocker import (
        find_locking_processes, unlock_and_delete,
        unlock_and_rename,
    )
    from .backup import backup_file_before_delete

    abs_path = os.path.abspath(file_path)

    if action == "check":
        locks = find_locking_processes(abs_path)
        if not locks:
            return "No locks found. File is accessible."
        lines = [f"File: {abs_path}", f"Locked by {len(locks)} process(es):"]
        for l in locks:
            lines.append(f"  PID {l.pid}: {l.process_name}")
        return "\n".join(lines)

    elif action == "delete":
        backup_file_before_delete(abs_path)
        result = unlock_and_delete(abs_path, force=True)
        msg = f"{'SUCCESS' if result.success else 'FAILED'}: {result.message}"
        if result.locked_by:
            msg += f"\nStill locked by: {len(result.locked_by)} process(es)"
        return msg

    elif action == "rename":
        backup_file_before_delete(abs_path)
        base, ext = os.path.splitext(abs_path)
        new_name = f"{base}.unlocked{ext}"
        result = unlock_and_rename(abs_path, os.path.basename(new_name), force=True)
        return f"{'SUCCESS' if result.success else 'FAILED'}: {result.message}"

    return f"Unknown action: {action}"
