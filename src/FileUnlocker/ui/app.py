import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

from .styles import AppTheme

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core import (
    find_locking_processes, unlock_and_delete,
    unlock_and_rename, is_file_locked, get_file_info,
    restore_backup, get_backup_history, add_backup,
    backup_file_before_delete, clean_old_backups,
    register_shell_extensions, unregister_shell_extensions,
    is_registered,
    format_timestamp, format_size,
)


class FileUnlockerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("File Unlocker 2.0")
        self.root.geometry("960x680")
        self.root.minsize(800, 560)

        AppTheme.apply(root)
        self.root.configure(bg=AppTheme.BG_BASE)

        self._current_file = None
        self._build_ui()
        self._load_backup_history()

    def _build_ui(self):
        self._create_topbar()
        self._create_main_area()
        self._create_statusbar()

    def _create_topbar(self):
        bar = tk.Frame(self.root, bg=AppTheme.BG_SURFACE, height=52)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)

        inner = tk.Frame(bar, bg=AppTheme.BG_SURFACE)
        inner.pack(fill=tk.BOTH, expand=True, padx=AppTheme.PAD_XL)

        icon_label = tk.Label(inner, text="\uD83D\uDD13", font=("Segoe UI", 20),
                              bg=AppTheme.BG_SURFACE, fg=AppTheme.TEXT_HEADING)
        icon_label.pack(side=tk.LEFT, padx=(0, AppTheme.PAD_MD))

        texts = tk.Frame(inner, bg=AppTheme.BG_SURFACE)
        texts.pack(side=tk.LEFT)
        tk.Label(texts, text="File Unlocker",
                font=(AppTheme.FONT_FAMILY, 13, "bold"),
                bg=AppTheme.BG_SURFACE, fg=AppTheme.TEXT_HEADING).pack(anchor=tk.W)
        tk.Label(texts, text="Find, unlock, and recover locked files",
                font=(AppTheme.FONT_FAMILY, 10),
                bg=AppTheme.BG_SURFACE, fg=AppTheme.TEXT_MUTED).pack(anchor=tk.W)

        self.reg_button = tk.Button(
            inner, text="Register Shell Extension",
            font=(AppTheme.FONT_FAMILY, 10),
            bg=AppTheme.BG_ELEVATED, fg=AppTheme.TEXT_MUTED,
            activebackground=AppTheme.BG_HOVER, activeforeground=AppTheme.TEXT_BODY,
            bd=0, padx=14, pady=6, cursor="hand2",
            command=self._toggle_shell,
        )
        self.reg_button.pack(side=tk.RIGHT, padx=(AppTheme.PAD_MD, 0))

        clean_btn = tk.Button(
            inner, text="Clean Backups",
            font=(AppTheme.FONT_FAMILY, 10),
            bg=AppTheme.BG_ELEVATED, fg=AppTheme.TEXT_MUTED,
            activebackground=AppTheme.BG_HOVER, activeforeground=AppTheme.TEXT_BODY,
            bd=0, padx=14, pady=6, cursor="hand2",
            command=self._clean_backups,
        )
        clean_btn.pack(side=tk.RIGHT, padx=(AppTheme.PAD_MD, 0))

    def _create_main_area(self):
        main = tk.Frame(self.root, bg=AppTheme.BG_BASE)
        main.pack(fill=tk.BOTH, expand=True)

        self.notebook = ttk.Notebook(main, style="TNotebook")
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self._create_locks_tab()
        self._create_history_tab()

    def _make_card(self, parent, **kw):
        pad = kw.pop("pad", AppTheme.PAD_LG)
        card = tk.Frame(parent, bg=AppTheme.BG_CARD, **kw)
        card.pack(fill=tk.X, padx=AppTheme.PAD_LG, pady=(AppTheme.PAD_LG, 0))
        inner = tk.Frame(card, bg=AppTheme.BG_CARD)
        inner.pack(fill=tk.X, padx=pad, pady=pad)
        return card, inner

    def _set_file_info_display(self, text, color=AppTheme.TEXT_BODY):
        self.file_info_label.config(text=text, fg=color)

    def _set_status(self, text, color=AppTheme.TEXT_MUTED):
        self.status_var.set(text)
        self.status_label.config(fg=color)

    def _create_locks_tab(self):
        tab = tk.Frame(self.notebook, bg=AppTheme.BG_BASE)
        self.notebook.add(tab, text="  File Locks  ")

        card, inner = self._make_card(tab)
        tk.Label(inner, text="Check which processes are locking a file",
                font=(AppTheme.FONT_FAMILY, AppTheme.FONT_SIZE_LG, "bold"),
                bg=AppTheme.BG_CARD, fg=AppTheme.TEXT_HEADING).pack(anchor=tk.W)

        tk.Label(inner, text="Select a file to see what's holding it hostage",
                font=(AppTheme.FONT_FAMILY, AppTheme.FONT_SIZE_SM),
                bg=AppTheme.BG_CARD, fg=AppTheme.TEXT_MUTED).pack(anchor=tk.W,
                pady=(2, AppTheme.PAD_MD))

        row = tk.Frame(inner, bg=AppTheme.BG_CARD)
        row.pack(fill=tk.X)

        self.file_path_var = tk.StringVar()
        entry = tk.Entry(row, textvariable=self.file_path_var,
                        font=(AppTheme.FONT_FAMILY, AppTheme.FONT_SIZE_BASE),
                        bg=AppTheme.BG_INPUT, fg=AppTheme.TEXT_BODY,
                        insertbackground=AppTheme.ACCENT_PRIMARY,
                        bd=0, relief="flat", highlightthickness=1,
                        highlightcolor=AppTheme.BORDER_SUBTLE,
                        highlightbackground=AppTheme.BORDER_SUBTLE)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6, ipadx=8)

        browse_btn = self._make_button(row, "Browse", AppTheme.BG_ELEVATED, AppTheme.TEXT_BODY,
                                       AppTheme.BG_HOVER, command=self._browse_file)
        browse_btn.pack(side=tk.RIGHT, padx=(AppTheme.PAD_MD, 0))

        check_btn = self._make_button(inner, "Check Locks", AppTheme.ACCENT_PRIMARY,
                                      AppTheme.TEXT_HEADING, AppTheme.ACCENT_PRIMARY_HOVER,
                                      bold=True, command=self._check_locks)
        check_btn.pack(anchor=tk.W, pady=(AppTheme.PAD_MD, 0))

        # File info
        info_card = tk.Frame(tab, bg=AppTheme.BG_CARD)
        info_card.pack(fill=tk.X, padx=AppTheme.PAD_LG, pady=(AppTheme.PAD_MD, 0))
        self.file_info_label = tk.Label(info_card, text="No file selected",
                                        font=(AppTheme.FONT_FAMILY, AppTheme.FONT_SIZE_SM),
                                        bg=AppTheme.BG_CARD, fg=AppTheme.TEXT_MUTED)
        self.file_info_label.pack(anchor=tk.W, padx=AppTheme.PAD_LG, pady=AppTheme.PAD_MD)

        # Table
        tbl_frame = tk.Frame(tab, bg=AppTheme.BG_BASE)
        tbl_frame.pack(fill=tk.BOTH, expand=True, padx=AppTheme.PAD_LG,
                       pady=(AppTheme.PAD_MD, 0))

        columns = ("pid", "process", "path", "session")
        self.locks_tree = ttk.Treeview(tbl_frame, columns=columns,
                                        show="headings", height=8)
        self.locks_tree.heading("pid", text="PID")
        self.locks_tree.heading("process", text="Process Name")
        self.locks_tree.heading("path", text="Executable Path")
        self.locks_tree.heading("session", text="Session")
        self.locks_tree.column("pid", width=70, anchor=tk.CENTER)
        self.locks_tree.column("process", width=200)
        self.locks_tree.column("path", width=380)
        self.locks_tree.column("session", width=70, anchor=tk.CENTER)

        vsb = ttk.Scrollbar(tbl_frame, orient=tk.VERTICAL,
                            command=self.locks_tree.yview)
        self.locks_tree.configure(yscrollcommand=vsb.set)

        self.locks_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Action buttons
        act_card = tk.Frame(tab, bg=AppTheme.BG_CARD)
        act_card.pack(fill=tk.X, padx=AppTheme.PAD_LG, pady=AppTheme.PAD_LG)

        inner_act = tk.Frame(act_card, bg=AppTheme.BG_CARD)
        inner_act.pack(fill=tk.X, padx=AppTheme.PAD_LG, pady=AppTheme.PAD_MD)

        self.del_btn = self._make_button(inner_act, "Unlock & Delete",
                                          AppTheme.ACCENT_DANGER, AppTheme.TEXT_HEADING,
                                          "#dc2626", bold=True, pad_x=20,
                                          command=self._unlock_delete)
        self.del_btn.pack(side=tk.LEFT, padx=(0, AppTheme.PAD_MD))

        self.rename_btn = self._make_button(inner_act, "Unlock & Rename",
                                             AppTheme.ACCENT_PRIMARY, AppTheme.TEXT_HEADING,
                                             AppTheme.ACCENT_PRIMARY_HOVER, bold=True,
                                             command=self._unlock_rename)
        self.rename_btn.pack(side=tk.LEFT, padx=(0, AppTheme.PAD_MD))

        self.refresh_btn = self._make_button(inner_act, "Refresh",
                                              AppTheme.BG_ELEVATED, AppTheme.TEXT_BODY,
                                              AppTheme.BG_ELEVATED,
                                              command=self._check_locks)
        self.refresh_btn.pack(side=tk.RIGHT)

    def _create_history_tab(self):
        tab = tk.Frame(self.notebook, bg=AppTheme.BG_BASE)
        self.notebook.add(tab, text="  Undo History  ")

        card, inner = self._make_card(tab)
        tk.Label(inner, text="Recover deleted files",
                font=(AppTheme.FONT_FAMILY, AppTheme.FONT_SIZE_LG, "bold"),
                bg=AppTheme.BG_CARD, fg=AppTheme.TEXT_HEADING).pack(anchor=tk.W)
        tk.Label(inner, text="Every deleted file is backed up automatically. Restore anytime.",
                font=(AppTheme.FONT_FAMILY, AppTheme.FONT_SIZE_SM),
                bg=AppTheme.BG_CARD, fg=AppTheme.TEXT_MUTED).pack(anchor=tk.W, pady=(2, 0))

        tbl_frame = tk.Frame(tab, bg=AppTheme.BG_BASE)
        tbl_frame.pack(fill=tk.BOTH, expand=True, padx=AppTheme.PAD_LG,
                       pady=(AppTheme.PAD_MD, 0))

        columns = ("id", "name", "original", "time", "size", "status")
        self.history_tree = ttk.Treeview(tbl_frame, columns=columns,
                                          show="headings", height=12)
        self.history_tree.heading("id", text="#")
        self.history_tree.heading("name", text="File Name")
        self.history_tree.heading("original", text="Original Path")
        self.history_tree.heading("time", text="Backup Time")
        self.history_tree.heading("size", text="Size")
        self.history_tree.heading("status", text="Status")
        self.history_tree.column("id", width=50, anchor=tk.CENTER)
        self.history_tree.column("name", width=160)
        self.history_tree.column("original", width=320)
        self.history_tree.column("time", width=160)
        self.history_tree.column("size", width=80, anchor=tk.E)
        self.history_tree.column("status", width=90, anchor=tk.CENTER)

        vsb = ttk.Scrollbar(tbl_frame, orient=tk.VERTICAL,
                            command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=vsb.set)
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        act_card = tk.Frame(tab, bg=AppTheme.BG_CARD)
        act_card.pack(fill=tk.X, padx=AppTheme.PAD_LG, pady=AppTheme.PAD_LG)

        inner_act = tk.Frame(act_card, bg=AppTheme.BG_CARD)
        inner_act.pack(fill=tk.X, padx=AppTheme.PAD_LG, pady=AppTheme.PAD_MD)

        self.restore_btn = self._make_button(inner_act, "Restore Selected",
                                              AppTheme.ACCENT_SUCCESS, AppTheme.TEXT_HEADING,
                                              "#16a34a", bold=True, command=self._restore_backup)
        self.restore_btn.pack(side=tk.LEFT, padx=(0, AppTheme.PAD_MD))

        self.refresh_history_btn = self._make_button(inner_act, "Refresh",
                                                      AppTheme.BG_ELEVATED, AppTheme.TEXT_BODY,
                                                      AppTheme.BG_ELEVATED,
                                                      command=self._load_backup_history)
        self.refresh_history_btn.pack(side=tk.RIGHT)

    def _make_button(self, parent, text, bg, fg, active_bg, bold=False,
                     pad_x=12, pad_y=None, command=None):
        if pad_y is None:
            pad_y = AppTheme.PAD_SM + 2
        btn = tk.Button(parent, text=text,
                       font=(AppTheme.FONT_FAMILY, AppTheme.FONT_SIZE_BASE,
                             "bold" if bold else "normal"),
                       bg=bg, fg=fg, activebackground=active_bg,
                       activeforeground=fg, bd=0, relief="flat",
                       padx=pad_x, pady=pad_y, cursor="hand2",
                       command=command)
        return btn

    def _browse_file(self):
        path = filedialog.askopenfilename(title="Select a file to check")
        if path:
            self.file_path_var.set(path)
            self._check_locks()

    def _check_locks(self):
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showwarning("No file", "Please select a file first")
            return

        abs_path = os.path.abspath(file_path)
        self._set_file_info_display(f"Checking: {abs_path}", AppTheme.TEXT_MUTED)
        self._set_status("Scanning for locks...", AppTheme.ACCENT_INFO)
        self._current_file = abs_path
        self.root.update_idletasks()

        for item in self.locks_tree.get_children():
            self.locks_tree.delete(item)

        if not os.path.exists(abs_path):
            self._set_file_info_display("File not found", AppTheme.ACCENT_DANGER)
            self._set_status("File not found", AppTheme.ACCENT_DANGER)
            return

        file_info = get_file_info(abs_path)
        if file_info:
            size_str = format_size(file_info["size"]) if not file_info.get("is_dir") else "DIR"
            modified = datetime.fromtimestamp(file_info["modified"]).strftime("%Y-%m-%d %H:%M")
            self._set_file_info_display(
                f"  {os.path.basename(abs_path)}   |   {size_str}   |   modified {modified}"
            )

        locks = find_locking_processes(abs_path)

        if not locks:
            self.locks_tree.insert("", tk.END, values=(
                "-", "No locks found", "File is fully accessible", "-"
            ))
            self._set_status("File is free — no locks detected", AppTheme.ACCENT_SUCCESS)
            return

        for i, lock in enumerate(locks):
            proc_name = (os.path.basename(lock.process_name)
                        if lock.process_name else f"PID {lock.pid}")
            tag = "even" if i % 2 == 0 else "odd"
            self.locks_tree.insert("", tk.END,
                values=(str(lock.pid), proc_name, lock.process_name,
                       str(lock.session_id)))

        self._set_status(f"Locked by {len(locks)} process(es)", AppTheme.ACCENT_DANGER)

    def _unlock_delete(self):
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showwarning("No file", "Select a file first")
            return

        abs_path = os.path.abspath(file_path)
        locks = find_locking_processes(abs_path)
        lock_msg = ""
        if locks:
            names = "\n".join(f"  - PID {l.pid}: {os.path.basename(l.process_name)}"
                            for l in locks[:5])
            if len(locks) > 5:
                names += f"\n  - ... and {len(locks) - 5} more"
            lock_msg = f"\n\nHeld by:\n{names}"

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete this file?\n\n{abs_path}"
            f"{lock_msg}\n\n"
            "A backup will be saved in case you need to undo.",
            icon="warning"
        )
        if not confirm:
            return

        self._set_status("Backing up...", AppTheme.ACCENT_INFO)
        self.root.update_idletasks()
        backup_entry = backup_file_before_delete(abs_path)

        self._set_status("Unlocking and deleting...", AppTheme.ACCENT_INFO)
        self.root.update_idletasks()

        result = unlock_and_delete(abs_path, force=True)

        if result.success:
            self._set_status("Deleted successfully", AppTheme.ACCENT_SUCCESS)
            messagebox.showinfo("Deleted", f"File deleted.\n\n{result.message}")
        else:
            self._set_status("Failed to delete", AppTheme.ACCENT_DANGER)
            msg = result.message
            if result.locked_by:
                msg += "\n\nStill locked by:"
                for l in result.locked_by[:5]:
                    msg += f"\n  PID {l.pid}: {os.path.basename(l.process_name)}"
            messagebox.showerror("Delete Failed", msg)

        self._load_backup_history()
        self._check_locks()

    def _unlock_rename(self):
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showwarning("No file", "Select a file first")
            return

        abs_path = os.path.abspath(file_path)
        base, ext = os.path.splitext(os.path.basename(abs_path))
        new_name = f"{base}.unlocked{ext}"

        from tkinter.simpledialog import askstring
        new_name = askstring("Rename File", "Enter new name:", initialvalue=new_name)
        if not new_name:
            return

        confirm = messagebox.askyesno("Confirm Rename", f"Rename to:\n{new_name}")
        if not confirm:
            return

        self._set_status("Unlocking and renaming...", AppTheme.ACCENT_INFO)
        self.root.update_idletasks()

        result = unlock_and_rename(abs_path, new_name, force=True)

        if result.success:
            self._set_status("Renamed successfully", AppTheme.ACCENT_SUCCESS)
            messagebox.showinfo("Renamed", f"File renamed.\n\n{result.message}")
        else:
            self._set_status("Rename failed", AppTheme.ACCENT_DANGER)
            messagebox.showerror("Rename Failed", result.message)

    def _load_backup_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        history = get_backup_history()
        if not history:
            self.history_tree.insert("", tk.END, values=(
                "-", "No backups yet", "Deleted files appear here", "-", "-", "-"
            ))
            return

        for i, entry in enumerate(history):
            exists = entry.get("backup_exists", False)
            status_text = "Available" if exists else "Missing"
            status_color = AppTheme.ACCENT_SUCCESS if exists else AppTheme.ACCENT_DANGER
            ts = format_timestamp(entry["timestamp"])
            size = format_size(entry.get("size", 0))

            item_id = self.history_tree.insert("", tk.END, values=(
                entry["id"][:8],
                entry.get("name", "?"),
                entry.get("original_path", "?"),
                ts, size, status_text,
            ))

    def _restore_backup(self):
        sel = self.history_tree.selection()
        if not sel:
            messagebox.showwarning("No selection", "Select a backup entry to restore")
            return

        values = self.history_tree.item(sel[0], "values")
        short_id = values[0]

        history = get_backup_history()
        target = None
        for entry in history:
            if entry["id"].startswith(short_id):
                target = entry
                break

        if not target:
            messagebox.showerror("Error", "Backup entry not found")
            return

        orig = target.get("original_path", "?")
        if not messagebox.askyesno("Confirm Restore", f"Restore to:\n{orig}"):
            return

        self._set_status("Restoring...", AppTheme.ACCENT_INFO)
        self.root.update_idletasks()

        success, msg = restore_backup(target["id"])
        if success:
            self._set_status("Restored successfully", AppTheme.ACCENT_SUCCESS)
            messagebox.showinfo("Restored", f"File restored.\n\n{msg}")
        else:
            self._set_status("Restore failed", AppTheme.ACCENT_DANGER)
            messagebox.showerror("Restore Failed", msg)

        self._load_backup_history()

    def _clean_backups(self):
        count = clean_old_backups()
        self._load_backup_history()
        self._set_status(f"Cleaned {count} old backup(s)", AppTheme.ACCENT_SUCCESS)

    def _toggle_shell(self):
        if is_registered():
            unregister_shell_extensions()
            self.reg_button.config(text="Register Shell Extension",
                                   fg=AppTheme.TEXT_MUTED)
            self._set_status("Shell extensions unregistered", AppTheme.TEXT_MUTED)
        else:
            ok, msg = register_shell_extensions()
            if ok:
                self.reg_button.config(text="Unregister Shell Extension",
                                       fg=AppTheme.ACCENT_SUCCESS)
                self._set_status("Shell extensions registered!", AppTheme.ACCENT_SUCCESS)
            else:
                self._set_status(f"Failed: {msg}", AppTheme.ACCENT_DANGER)

    def _create_statusbar(self):
        bar = tk.Frame(self.root, bg=AppTheme.BG_SURFACE, height=24)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)

        self.status_var = tk.StringVar(value="Ready")
        self.status_label = tk.Label(bar, textvariable=self.status_var,
                                     font=(AppTheme.FONT_FAMILY, AppTheme.FONT_SIZE_XS),
                                     bg=AppTheme.BG_SURFACE, fg=AppTheme.TEXT_MUTED)
        self.status_label.pack(side=tk.LEFT, padx=AppTheme.PAD_LG)

    def update_shell_button_state(self):
        if is_registered():
            self.reg_button.config(text="Unregister Shell Extension",
                                   fg=AppTheme.ACCENT_SUCCESS)
        self._set_status("Ready", AppTheme.TEXT_MUTED)


def launch_gui():
    root = tk.Tk()
    app = FileUnlockerApp(root)
    app.update_shell_button_state()
    root.mainloop()
