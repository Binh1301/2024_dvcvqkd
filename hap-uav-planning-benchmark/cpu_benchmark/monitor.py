"""Track completed receipts, checkpoint positions and measured CPU throughput."""
from datetime import datetime, timedelta
from statistics import mean
import os
import pickle
from .preflight import OUT, METHODS, VNT, now
from .resources import ticks,host
from hap_benchmark.io import atomic_json, read

def eta(pilot,done,workers,active=()):
    by_method={}
    work=0
    for m in METHODS:
        completed=[r for r in done if r['method']==m]
        samples=completed or [r for r in pilot if r['method']==m]
        avg=mean(r['elapsed_s'] for r in samples) if samples else None
        by_method[m]=dict(completed=len(completed),remaining=80-len(completed),
                          mean_mission_s=avg, observations=len(samples),
                          based_on='evaluation' if completed else 'pilot')
        if avg is not None:
            work+=avg*(80-len(completed))
    valid=all(m['observations'] for m in by_method.values()) and workers>0
    if valid:
        for cell in active:
            work-=min(cell.get('elapsed_s',0),by_method[cell['method']]['mean_mission_s'])
    seconds=round(max(0,work)/workers) if valid else None
    finish=(datetime.now(VNT)+timedelta(seconds=seconds)).isoformat(timespec='seconds') if valid else None
    return dict(by_method=by_method,eta_remaining_s=seconds,estimated_completion_vn=finish,
                scope='Evaluation mission time only. Sum of method-specific measured active wall costs over remaining cells / worker count. Excludes weather, startup, downtime and serial profiling. Pilot costs initially span two DEV cases, then replaced per method.')

def shared_read(path):
    if os.name!='nt':
        return path.read_bytes()
    import ctypes, msvcrt
    from ctypes import wintypes
    api=ctypes.WinDLL('kernel32',use_last_error=True)
    create=api.CreateFileW
    create.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,
                     wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE]
    create.restype=wintypes.HANDLE
    # Include FILE_SHARE_DELETE so atomic checkpoint publication can proceed.
    handle=create(str(path),0x80000000,7,None,3,128,None)
    if handle==ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    with os.fdopen(msvcrt.open_osfhandle(handle,os.O_RDONLY|os.O_BINARY),'rb') as f:
        return f.read()

def checkpoint_status(role,cell):
    folder=OUT/'missions'/role/cell['cell_id']
    path=folder/'checkpoint.pkl'
    info={k:cell[k] for k in ('method','env_index','coverage_pct','cell_id')}
    if path.exists():
        # Owned local mission files only. Read all bytes first so writer is never held during unpickling.
        try:
            state=pickle.loads(shared_read(path))
            info.update(completed_slots=len(state['decisions']),elapsed_s=state['elapsed_s'],
                        remaining_j=state['environment']['remaining'][-1])
        except (PermissionError,FileNotFoundError):
            pass
    return info

class Progress:
    def __init__(self,workers):
        self.workers=workers
        self.prev=ticks()
        self.pilot=[]
        self.done=[]
    def update(self,phase,active=(),filename='progress.json',**extra):
        usage=host(self.prev)
        self.prev=ticks()
        details=[checkpoint_status(phase,c) for c in active]
        data=dict(phase=phase, time_vn=now(), controller_pid=os.getpid(),
                  workers=self.workers, active_workers=len(details), active=details,
                  active_algorithms=sorted({x['method'] for x in details}),
                  pilot_completed=len(self.pilot),pilot_remaining=10-len(self.pilot),
                  completed=len(self.done),remaining=400-len(self.done), evaluation_total=400,
                  host=usage, **eta(self.pilot,self.done,self.workers,details if phase=='evaluation' else []),
                  **extra)
        if phase in ('serial_profiling','statistics_and_figures','validating_evaluation','complete'):
            data.update(eta_remaining_s=None,estimated_completion_vn=None,workers=1 if phase!='complete' else 0)
        atomic_json(OUT/filename,data)
        return data
