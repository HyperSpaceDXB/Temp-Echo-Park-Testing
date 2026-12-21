"""Process dedicated GPU memory including CUDA context and TensorRT, on Windows."""
import ctypes as c
from ctypes import wintypes as w
import os
import threading
import pynvml as nv


class CounterValue(c.Structure):
    _fields_ = [('status',w.DWORD),('value',c.c_longlong)]


class Item(c.Structure):
    _fields_ = [('name',w.LPWSTR),('value',CounterValue)]


class ProcessVRAM:
    def __init__(self):
        self.peak = 0
        self.other = False
        self.stop = threading.Event()
        self.t = threading.Thread(target=self.sample,daemon=True)
        self.t.start()

    def sample(self):
        pdh = c.WinDLL('pdh')
        query, counter = w.HANDLE(), w.HANDLE()
        device = nv.nvmlDeviceGetHandleByIndex(0)  # NVML initialized by h.Run
        prefix = 'pid_%s_' % os.getpid()
        if pdh.PdhOpenQueryW(None,0,c.byref(query)):
            return
        try:
            if pdh.PdhAddEnglishCounterW(query,r'\GPU Process Memory(*)\Dedicated Usage',0,c.byref(counter)):
                return
            while not self.stop.is_set():
                if not self.other:
                    try:
                        tasks = nv.nvmlDeviceGetComputeRunningProcesses(device) + nv.nvmlDeviceGetGraphicsRunningProcesses(device)
                        self.other = any(p.pid != os.getpid() for p in tasks)
                    except nv.NVMLError:
                        self.other = True
                if not pdh.PdhCollectQueryData(query):
                    size, count = w.DWORD(), w.DWORD()
                    args = (counter,0x400,c.byref(size),c.byref(count))
                    pdh.PdhGetFormattedCounterArrayW(*args,None)
                    if size.value:
                        buf = c.create_string_buffer(size.value)
                        if not pdh.PdhGetFormattedCounterArrayW(*args,buf):
                            items = c.cast(buf,c.POINTER(Item))
                            used = sum(it.value.value for it in items[:count.value]
                                       if it.name.startswith(prefix) and it.value.status in (0,1))
                            self.peak = max(self.peak,used/2**20)
                self.stop.wait(0.15)
        finally:
            pdh.PdhCloseQuery(query)

    def finish(self):
        self.stop.set()
        self.t.join()
        return self.peak
