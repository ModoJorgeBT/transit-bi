"""T-024: JSON events with allowlisted fields, never SQL strings or raw exceptions."""

import json
import os
import re
import sys
import threading
import time

ALLOWED = {"event","request_id","job_id","run_id","source_file_id","phase","rows","elapsed_seconds","peak_memory_bytes","error_code"}


def event(**values):
    def sanitize(value):
        if isinstance(value,str) and re.search(r"(?i)(authorization|bearer\s|password|pwd\s*=|token|connection.?string|driver\s*=)",value):
            return "[REDACTED]"
        return value
    return json.dumps({k:sanitize(v) for k,v in values.items() if k in ALLOWED},default=str,allow_nan=False)


class Stage:
    def __init__(self, phase, **identifiers):
        self.phase,self.identifiers,self.rows = phase,identifiers,0

    def __enter__(self):
        self.started = time.monotonic()
        self.peak = resident_bytes()
        self.stop = threading.Event()
        def sample():
            while not self.stop.wait(0.05):
                self.peak = max(self.peak,resident_bytes())
        self.sampler = threading.Thread(target=sample,daemon=True)
        self.sampler.start()
        return self

    def __exit__(self, kind, value, trace):
        self.stop.set()
        self.sampler.join(timeout=1)
        self.peak = max(self.peak,resident_bytes())
        self.result = event(event="stage_finished",phase=self.phase,rows=self.rows,elapsed_seconds=time.monotonic()-self.started,peak_memory_bytes=self.peak,error_code="stage_failed" if kind else None,**self.identifiers)
        print(self.result,flush=True)


def resident_bytes():
    """RSS sampled every 50 ms, including Arrow/ODBC native memory."""
    if sys.platform=='win32':
        import ctypes
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_ = [('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(name,ctypes.c_size_t) for name in ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
        counters = Counters()
        counters.cb = ctypes.sizeof(counters)
        process = ctypes.windll.kernel32.GetCurrentProcess
        process.restype = wintypes.HANDLE
        query = ctypes.windll.psapi.GetProcessMemoryInfo
        # c_void_p avoids racing per-call Structure classes when nested stages
        # sample concurrently; the layout and cb still validate the native buffer.
        query.argtypes = [wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD]
        if not query(process(),ctypes.byref(counters),counters.cb):
            raise OSError('Memory sampling unavailable')
        return counters.WorkingSetSize
    with open('/proc/self/statm',encoding='ascii') as stream:
        return int(stream.read().split()[1])*os.sysconf('SC_PAGE_SIZE')
