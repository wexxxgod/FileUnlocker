from ctypes import (
    c_void_p, c_uint, byref, create_unicode_buffer, sizeof, POINTER,
)
import time

from .native import (
    kernel32, MAX_PATH, STILL_ACTIVE,
    PROCESSENTRY32W, TH32CS_SNAPPROCESS,
    ProcessAccess,
)


def get_process_name(pid):
    h_process = kernel32.OpenProcess(
        ProcessAccess.PROCESS_QUERY_LIMITED_INFORMATION.value,
        False, pid
    )
    if not h_process:
        return f"PID {pid}"

    try:
        buf = create_unicode_buffer(MAX_PATH)
        size = c_uint(MAX_PATH)
        if kernel32.QueryFullProcessImageNameW(h_process, 0, buf, byref(size)):
            return buf.value
        exit_code = c_uint(0)
        if kernel32.GetExitCodeProcess(h_process, byref(exit_code)):
            if exit_code.value != STILL_ACTIVE:
                return f"PID {pid} (terminated)"
        return f"PID {pid}"
    finally:
        kernel32.CloseHandle(h_process)


def list_all_processes():
    snapshot = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if not snapshot or snapshot == c_void_p(-1).value:
        return []

    processes = []
    try:
        pe = PROCESSENTRY32W()
        pe.dwSize = sizeof(PROCESSENTRY32W)

        if kernel32.Process32FirstW(snapshot, byref(pe)):
            while True:
                processes.append({
                    "pid": pe.th32ProcessID,
                    "name": pe.szExeFile,
                    "parent_pid": pe.th32ParentProcessID,
                    "threads": pe.cntThreads,
                })
                if not kernel32.Process32NextW(snapshot, byref(pe)):
                    break
    finally:
        kernel32.CloseHandle(snapshot)

    return processes


def get_child_processes(parent_pid):
    processes = list_all_processes()
    children = []
    for p in processes:
        if p["parent_pid"] == parent_pid:
            children.append(p)
            children.extend(get_child_processes(p["pid"]))
    return children


def kill_process_tree(pid, force=False):
    children = get_child_processes(pid)
    killed = []

    from .unlocker import try_kill_process
    for child in children:
        if try_kill_process(child["pid"], force=force):
            killed.append(child["pid"])

    from .unlocker import try_kill_process
    if try_kill_process(pid, force=force):
        killed.append(pid)

    return killed
