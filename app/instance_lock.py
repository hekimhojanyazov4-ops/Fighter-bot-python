import ctypes
from ctypes import wintypes


class SingleInstance:
    """Windows named mutex prevents accidental duplicate bot instances."""

    ERROR_ALREADY_EXISTS = 183

    def __init__(self, name):
        self.name = name
        self.handle = None
        self.acquired = False
        self._kernel32 = None

    def __enter__(self):
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        create_mutex = kernel32.CreateMutexW
        create_mutex.argtypes = (
            wintypes.LPVOID,
            wintypes.BOOL,
            wintypes.LPCWSTR,
        )
        create_mutex.restype = wintypes.HANDLE

        release_mutex = kernel32.ReleaseMutex
        release_mutex.argtypes = (wintypes.HANDLE,)
        release_mutex.restype = wintypes.BOOL

        close_handle = kernel32.CloseHandle
        close_handle.argtypes = (wintypes.HANDLE,)
        close_handle.restype = wintypes.BOOL

        self._kernel32 = kernel32
        self.handle = create_mutex(None, True, self.name)
        if not self.handle:
            raise OSError("Could not create application mutex")
        self.acquired = (
            ctypes.get_last_error() != self.ERROR_ALREADY_EXISTS
        )
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.handle:
            if self.acquired:
                self._kernel32.ReleaseMutex(self.handle)
            self._kernel32.CloseHandle(self.handle)
            self.handle = None
