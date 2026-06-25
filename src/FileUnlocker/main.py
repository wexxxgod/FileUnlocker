#!/usr/bin/env python3
import os
import sys
import ctypes
import argparse
import traceback

from core import (
    handle_shell_invocation, register_shell_extensions,
    unregister_shell_extensions, is_registered,
    find_locking_processes,
)


def ensure_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def run_as_admin():
    if ensure_admin():
        return True
    try:
        exe = sys.executable
        script = os.path.abspath(__file__)
        args = " ".join(f'"{a}"' if " " in a else a for a in sys.argv[1:])
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", exe, f'"{script}" {args}', None, 1
        )
        return None
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser(description="File Unlocker 2.0")
    parser.add_argument("--from-shell", metavar="FILE", help="Called from shell context menu")
    parser.add_argument("--action", choices=["delete", "rename", "check"],
                       help="Action to perform")
    parser.add_argument("--register", action="store_true", help="Register shell extensions")
    parser.add_argument("--unregister", action="store_true", help="Unregister shell extensions")
    parser.add_argument("--admin", action="store_true", help="Run with admin privileges")
    parser.add_argument("--gui", action="store_true", help="Launch GUI (default)")

    args, unknown = parser.parse_known_args()

    if args.admin and not ensure_admin():
        result = run_as_admin()
        if result is None:
            return
        sys.exit(0 if result else 1)

    if args.register:
        success, msg = register_shell_extensions()
        print(f"{'✅' if success else '❌'} {msg}")
        return

    if args.unregister:
        success, msg = unregister_shell_extensions()
        print(f"{'✅' if success else '❌'} {msg}")
        return

    if args.from_shell and args.action:
        try:
            result = handle_shell_invocation(args.from_shell, args.action)
            ctypes.windll.user32.MessageBoxW(0, result, "File Unlocker", 0)
            return
        except Exception as e:
            err_msg = f"Error: {e}\n\n{traceback.format_exc()}"
            ctypes.windll.user32.MessageBoxW(0, err_msg, "File Unlocker Error", 0x10)
            return

    if args.from_shell and not args.action:
        launch_gui_for_file(args.from_shell)
        return

    launch_gui()


def launch_gui_for_file(file_path):
    from ui.app import FileUnlockerApp
    import tkinter as tk
    root = tk.Tk()
    app = FileUnlockerApp(root)
    app.file_path_var.set(os.path.abspath(file_path))
    app._check_locks()
    app.update_shell_button_state()
    root.mainloop()


def launch_gui():
    from ui.app import launch_gui
    launch_gui()


if __name__ == "__main__":
    main()
