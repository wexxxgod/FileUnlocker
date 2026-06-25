from .unlocker import (
    find_locking_processes, unlock_and_delete,
    unlock_and_rename, is_file_locked,
    get_file_info, LockInfo, UnlockResult, try_kill_process,
)
from .process import (
    get_process_name, list_all_processes,
    get_child_processes, kill_process_tree,
)
from .backup import (
    add_backup, restore_backup, backup_file_before_delete,
    clean_old_backups, get_backup_history,
    format_timestamp, format_size,
)
from .shell import (
    register_shell_extensions, unregister_shell_extensions,
    is_registered, handle_shell_invocation,
)
