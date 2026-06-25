import ctypes
import ctypes.wintypes as w
from ctypes import (
    Structure, POINTER, byref, c_uint, c_ulong, c_ushort,
    c_byte, c_wchar_p, c_uint32, c_void_p, c_ulonglong,
    c_int, c_uint64, c_size_t, c_ubyte, WinDLL, CFUNCTYPE,
    create_unicode_buffer, sizeof, addressof, memmove, GetLastError,
)
from enum import IntEnum

kernel32 = WinDLL("kernel32", use_last_error=True)
advapi32 = WinDLL("advapi32", use_last_error=True)
user32 = WinDLL("user32", use_last_error=True)
shell32 = WinDLL("shell32", use_last_error=True)

MAX_PATH = 260
MAX_PROCESS_NAME = 260

class CchMAXPath:
    def __new__(cls):
        return MAX_PATH

# Restart Manager API
RMDLL = WinDLL("rstrtmgr", use_last_error=True)

class RM_SESSION_TYPE(IntEnum):
    RmSessionTypeUnknown = 0
    RmSessionTypeReadOnly = 1
    RmSessionTypeReadWrite = 2

class RM_SHUTDOWN_TYPE(IntEnum):
    RmShutdownTypeNone = 0
    RmShutdownTypeNormal = 1
    RmShutdownTypeForce = 2

class RM_UNIQUE_PROCESS(Structure):
    _fields_ = [
        ("dwProcessId", c_uint),
        ("ProcessStartTime", c_ulonglong),
    ]

class RM_PROCESS_INFO(Structure):
    _fields_ = [
        ("Process", RM_UNIQUE_PROCESS),
        ("strAppName", ctypes.c_wchar * MAX_PATH),
        ("strServiceShortName", ctypes.c_wchar * MAX_PATH),
        ("ApplicationType", c_uint),
        ("AppStatus", c_uint),
        ("TSSessionId", c_uint),
        ("bRestartable", ctypes.c_bool),
    ]

RMDLL.RmStartSession.restype = c_int
RMDLL.RmStartSession.argtypes = [
    POINTER(c_void_p),
    c_int,
    c_wchar_p,
]

RMDLL.RmEndSession.restype = c_int
RMDLL.RmEndSession.argtypes = [c_void_p]

RMDLL.RmRegisterResources.restype = c_int
RMDLL.RmRegisterResources.argtypes = [
    c_void_p,
    c_uint,
    POINTER(c_wchar_p),
    c_uint,
    c_void_p,
    c_uint,
    c_void_p,
]

RMDLL.RmGetList.restype = c_int
RMDLL.RmGetList.argtypes = [
    c_void_p,
    POINTER(c_uint),
    POINTER(c_uint),
    POINTER(RM_PROCESS_INFO),
    POINTER(c_uint),
]

RMDLL.RmShutdown.restype = c_int
RMDLL.RmShutdown.argtypes = [c_void_p, c_uint, c_uint]

RMDLL.RmCancelCurrentTask.restype = c_int
RMDLL.RmCancelCurrentTask.argtypes = [c_void_p]

ERROR_SUCCESS = 0
ERROR_MORE_DATA = 234
ERROR_CANCELLED = 1223
ERROR_SEM_TIMEOUT = 121
ERROR_BAD_ARGUMENTS = 160
ERROR_WRITE_FAULT = 29
ERROR_OUTOFMEMORY = 14
ERROR_ACCESS_DENIED = 5
ERROR_FILE_NOT_FOUND = 2
ERROR_SHARING_VIOLATION = 32
ERROR_LOCK_VIOLATION = 33

class CbMaxRestartManagerPath:
    def __new__(cls):
        return MAX_PATH * 2

def restart_manager_available():
    try:
        return bool(RMDLL)
    except Exception:
        return False

RM_SESSION_KEY_LEN = 256
CCH_RM_SESSION_KEY = RM_SESSION_KEY_LEN + 1

class ProcessAccess(IntEnum):
    PROCESS_QUERY_INFORMATION = 0x0400
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    PROCESS_VM_READ = 0x0010
    PROCESS_TERMINATE = 0x0001

kernel32.OpenProcess.restype = c_void_p
kernel32.OpenProcess.argtypes = [c_uint, w.BOOL, c_uint]

kernel32.CloseHandle.restype = w.BOOL
kernel32.CloseHandle.argtypes = [c_void_p]

kernel32.GetProcessId.restype = c_uint
kernel32.GetProcessId.argtypes = [c_void_p]

kernel32.QueryFullProcessImageNameW.restype = w.BOOL
kernel32.QueryFullProcessImageNameW.argtypes = [c_void_p, c_uint, c_wchar_p, POINTER(c_uint)]

psapi = WinDLL("psapi", use_last_error=True)
psapi.GetModuleFileNameExW.restype = c_uint
psapi.GetModuleFileNameExW.argtypes = [c_void_p, c_void_p, c_wchar_p, c_uint]

kernel32.GetExitCodeProcess.restype = w.BOOL
kernel32.GetExitCodeProcess.argtypes = [c_void_p, POINTER(c_uint)]

kernel32.TerminateProcess.restype = w.BOOL
kernel32.TerminateProcess.argtypes = [c_void_p, c_uint]

kernel32.CreateToolhelp32Snapshot.restype = c_void_p
kernel32.CreateToolhelp32Snapshot.argtypes = [c_uint, c_uint]

kernel32.Process32FirstW.restype = w.BOOL
kernel32.Process32FirstW.argtypes = [c_void_p, c_void_p]

kernel32.Process32NextW.restype = w.BOOL
kernel32.Process32NextW.argtypes = [c_void_p, c_void_p]

TH32CS_SNAPPROCESS = 0x00000002

class PROCESSENTRY32W(Structure):
    _fields_ = [
        ("dwSize", c_uint),
        ("cntUsage", c_uint),
        ("th32ProcessID", c_uint),
        ("th32DefaultHeapID", c_void_p),
        ("th32ModuleID", c_uint),
        ("cntThreads", c_uint),
        ("th32ParentProcessID", c_uint),
        ("pcPriClassBase", c_int),
        ("dwFlags", c_uint),
        ("szExeFile", ctypes.c_wchar * MAX_PATH),
    ]

kernel32.MoveFileExW.restype = w.BOOL
kernel32.MoveFileExW.argtypes = [c_wchar_p, c_wchar_p, c_uint]

MOVEFILE_REPLACE_EXISTING = 0x00000001
MOVEFILE_COPY_ALLOWED = 0x00000002
MOVEFILE_DELAY_UNTIL_REBOOT = 0x00000004
MOVEFILE_WRITE_THROUGH = 0x00000008

kernel32.DeleteFileW.restype = w.BOOL
kernel32.DeleteFileW.argtypes = [c_wchar_p]

kernel32.GetFileAttributesW.restype = c_uint
kernel32.GetFileAttributesW.argtypes = [c_wchar_p]

INVALID_FILE_ATTRIBUTES = 0xFFFFFFFF
FILE_ATTRIBUTE_DIRECTORY = 0x00000010
FILE_ATTRIBUTE_READONLY = 0x00000001

kernel32.SetFileAttributesW.restype = w.BOOL
kernel32.SetFileAttributesW.argtypes = [c_wchar_p, c_uint]

kernel32.GetLastError.restype = c_uint

STILL_ACTIVE = 259
