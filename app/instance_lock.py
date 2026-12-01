import ctypes


class SingleInstance:
    """Windows named mutex prevents accidental duplicate bot instances."""

    ERROR_ALREADY_EXISTS = 183

    def __init__(self, name):
        self.name = name
        self.handle = None
        self.acquired = False

    def __enter__(self):
        kernel32 = ctypes.windll.kernel32
        self.handle = kernel32.CreateMutexW(None, False, self.name)
        if not self.handle:
            raise OSError("Could not create application mutex")
        self.acquired = kernel32.GetLastError() != self.ERROR_ALREADY_EXISTS
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.handle:
            if self.acquired:
                ctypes.windll.kernel32.ReleaseMutex(self.handle)
            ctypes.windll.kernel32.CloseHandle(self.handle)
            self.handle = None
