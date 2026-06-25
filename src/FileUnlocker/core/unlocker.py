from ctypes import (
    c_void_p, c_uint, c_wchar_p, byref, create_unicode_buffer,
    sizeof, addressof, POINTER, memmove, pointer,
)
from ctypes.wintypes import BOOL
import os
import time

from .native import (
    RMDLL, kernel32,
    MAX_PATH, CchMAXPath,
    RM_UNIQUE_PROCESS, RM_PROCESS_INFO,
    ERROR_SUCCESS, ERROR_MORE_DATA,
    ERROR_SEM_TIMEOUT, ERROR_CANCELLED,
    ERROR_ACCESS_DENIED, ERROR_FILE_NOT_FOUND,
    ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION,
    MOVEFILE_REPLACE_EXISTING, MOVEFILE_COPY_ALLOWED,
    MOVEFILE_DELAY_UNTIL_REBOOT,
    INVALID_FILE_ATTRIBUTES, FILE_ATTRIBUTE_DIRECTORY,
    FILE_ATTRIBUTE_READONLY, STILL_ACTIVE,
)

class LockInfo:
    def __init__(self, pid, process_name, start_time, app_name="", session_id=0):
        self.pid = pid
        self.process_name = process_name
        self.start_time = start_time
        self.app_name = app_name
        self.session_id = session_id

    def __repr__(self):
        return f"LockInfo(pid={self.pid}, name={self.process_name})"

class UnlockResult:
    def __init__(self, success=False, action="", message="", locked_by=None):
        self.success = success
        self.action = action
        self.message = message
        self.locked_by = locked_by or []

    def __repr__(self):
        return f"UnlockResult(success={self.success}, action={self.action})"

def get_error_message(error_code):
    import ctypes
    buf = create_unicode_buffer(512)
    ctypes.windll.kernel32.FormatMessageW(
        0x00001000, None, error_code, 0, buf, 512, None
    )
    return buf.value.strip() or f"Error {error_code}"

def find_locking_processes(file_path):
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path):
        return []

    session_handle = c_void_p()
    session_key = create_unicode_buffer(256)

    result = RMDLL.RmStartSession(
        byref(session_handle), 0, session_key
    )
    if result != ERROR_SUCCESS:
        return []

    try:
        file_path_w = c_wchar_p(abs_path)
        result = RMDLL.RmRegisterResources(
            session_handle, 1, byref(file_path_w),
            0, None, 0, None
        )
        if result != ERROR_SUCCESS:
            return []

        n_proc_info_needed = c_uint(0)
        n_proc_info = c_uint(10)
        lpdwRebootReasons = c_uint(0)
        proc_info = (RM_PROCESS_INFO * 10)()

        result = RMDLL.RmGetList(
            session_handle,
            byref(n_proc_info_needed),
            byref(n_proc_info),
            proc_info,
            byref(lpdwRebootReasons),
        )

        if result == ERROR_MORE_DATA:
            n_actual = n_proc_info_needed.value
            proc_info = (RM_PROCESS_INFO * n_actual)()
            n_proc_info = c_uint(n_actual)
            result = RMDLL.RmGetList(
                session_handle,
                byref(n_proc_info_needed),
                byref(n_proc_info),
                proc_info,
                byref(lpdwRebootReasons),
            )

        if result != ERROR_SUCCESS:
            return []

        locks = []
        for i in range(n_proc_info.value):
            pi = proc_info[i]
            pid = pi.Process.dwProcessId

            process_name = ""
            try:
                h_process = kernel32.OpenProcess(0x1000 | 0x0400, False, pid)
                if h_process:
                    try:
                        buf = create_unicode_buffer(MAX_PATH)
                        size = c_uint(MAX_PATH)
                        if kernel32.QueryFullProcessImageNameW(h_process, 0, buf, byref(size)):
                            process_name = buf.value
                        else:
                            process_name = pi.strAppName
                    finally:
                        kernel32.CloseHandle(h_process)
            except Exception:
                process_name = pi.strAppName or f"PID {pid}"

            lock = LockInfo(
                pid=pid,
                process_name=process_name,
                start_time=pi.Process.ProcessStartTime,
                app_name=pi.strAppName,
                session_id=pi.TSSessionId,
            )
            locks.append(lock)

        return locks

    finally:
        RMDLL.RmEndSession(session_handle)


def try_kill_process(pid, force=False):
    h_process = kernel32.OpenProcess(0x0001 | 0x0400 | 0x1000, False, pid)
    if not h_process:
        return False

    try:
        exit_code = c_uint(0)
        kernel32.GetExitCodeProcess(h_process, byref(exit_code))
        if exit_code.value != STILL_ACTIVE:
            return True

        if force:
            result = kernel32.TerminateProcess(h_process, 1)
            return bool(result)

        from .native import advapi32
        advapi32.SetNamedSecurityInfoW = None
        result = kernel32.TerminateProcess(h_process, 1)
        return bool(result)
    finally:
        kernel32.CloseHandle(h_process)


def unlock_and_delete(file_path, force=False, use_movelist=False):
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path):
        return UnlockResult(
            success=False, action="delete",
            message=f"File not found: {abs_path}"
        )

    locking_processes = find_locking_processes(abs_path)

    killed = []
    for lock in locking_processes:
        if try_kill_process(lock.pid, force=force):
            killed.append(lock)
        if force:
            try_kill_process(lock.pid, force=True)

    if killed:
        time.sleep(0.5)

    for _ in range(5):
        try:
            os.remove(abs_path)
            return UnlockResult(
                success=True, action="delete",
                message=f"Deleted: {abs_path}",
                locked_by=[l for l in locking_processes if l not in killed],
            )
        except PermissionError:
            time.sleep(0.3)
        except OSError as e:
            if "used by another process" in str(e).lower():
                time.sleep(0.3)
            else:
                return UnlockResult(
                    success=False, action="delete",
                    message=str(e),
                    locked_by=find_locking_processes(abs_path),
                )

    if use_movelist:
        temp_path = os.path.join(
            os.environ.get("TEMP", "C:\\Temp"),
            f"unlock_{int(time.time())}_{os.path.basename(abs_path)}"
        )
        result = kernel32.MoveFileExW(
            abs_path, temp_path,
            MOVEFILE_REPLACE_EXISTING | MOVEFILE_COPY_ALLOWED
        )
        if result:
            kernel32.MoveFileExW(temp_path, None, MOVEFILE_DELAY_UNTIL_REBOOT)
            return UnlockResult(
                success=True, action="delete_pending",
                message=f"Will delete on reboot: {abs_path}",
            )

    final_locks = find_locking_processes(abs_path)
    return UnlockResult(
        success=False, action="delete",
        message="File is still locked",
        locked_by=final_locks,
    )


def unlock_and_rename(file_path, new_name, force=False):
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path):
        return UnlockResult(success=False, action="rename", message="File not found")

    parent = os.path.dirname(abs_path)
    new_path = os.path.join(parent, new_name)

    locking_processes = find_locking_processes(abs_path)
    for lock in locking_processes:
        try_kill_process(lock.pid, force=force)

    if locking_processes:
        time.sleep(0.5)

    for _ in range(5):
        try:
            os.rename(abs_path, new_path)
            return UnlockResult(
                success=True, action="rename",
                message=f"Renamed to: {new_name}",
            )
        except PermissionError:
            time.sleep(0.3)
        except OSError as e:
            return UnlockResult(
                success=False, action="rename",
                message=str(e),
                locked_by=find_locking_processes(abs_path),
            )

    return UnlockResult(
        success=False, action="rename",
        message="Failed to rename - file still locked",
        locked_by=find_locking_processes(abs_path),
    )


def is_file_locked(file_path):
    return len(find_locking_processes(file_path)) > 0


def get_file_info(file_path):
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path):
        return None

    info = {
        "path": abs_path,
        "name": os.path.basename(abs_path),
        "size": os.path.getsize(abs_path),
        "modified": os.path.getmtime(abs_path),
        "is_dir": os.path.isdir(abs_path),
        "locked_by": [],
    }

    try:
        info["locked_by"] = [
            {"pid": l.pid, "name": l.process_name}
            for l in find_locking_processes(abs_path)
        ]
    except Exception:
        pass

    return info
