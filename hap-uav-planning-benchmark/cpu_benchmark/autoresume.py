"""Single Windows logon/resume entrypoint for the CPU panel only."""
import os
import sys
import time
from pathlib import Path
from filelock import FileLock,Timeout
from hap_benchmark.io import read,atomic_json,sha
from .preflight import OUT,now
from .storage import enable
from .controller import run,Adopted
from .monitor import Progress

def bridge():
    # Wait for the original supervisor to finish its existing work without
    # restarting a single live process. Track the independently resumed CEM.
    monitor=Progress(read(OUT/'worker_pilot.json')['workers'])
    plan=read(OUT/'pilot_design.json')
    first=True
    last=0
    while True:
        try:
            with FileLock(str(OUT/'controller.lock'),timeout=0):
                return
        except Timeout:
            pass
        if (OUT/'complete.json').exists(): return
        rows=[]
        active=[]
        for r in plan['schedule']:
            folder=OUT/'missions'/'pilot'/r['cell_id']
            if (folder/'receipt.json').is_file():
                rows.append(read(folder/'receipt.json')['row'])
            elif (folder/'mission.lock').exists() and Adopted(folder).poll() is None:
                active.append(r)
        if first or len(rows)!=len(monitor.pilot) or time.monotonic()-last>15:
            first=False
            last=time.monotonic()
            monitor.pilot=rows
            monitor.update('pilot',active,filename='live_pilot.json',recovered_cem='Verified 200-slot checkpoint')
        time.sleep(2)

def main():
    enable()
    if (OUT/'complete.json').is_file():
        import subprocess
        subprocess.run(['schtasks.exe','/Change','/TN','HapUavCpuPlanning20261227','/DISABLE'],
                       creationflags=subprocess.CREATE_NO_WINDOW,check=True)
        return
    try:
        with FileLock(str(OUT/'autoresume.lock'),timeout=0):
            stamp=time.time_ns()
            log=OUT/'logs'/f'resume_{stamp}.log'
            log.parent.mkdir(exist_ok=True)
            with log.open('a',encoding='utf-8',buffering=1) as f:
                sys.stdout=sys.stderr=f
                try:
                    print(now(),'Auto-resume monitor ready',os.getpid())
                    bridge()
                    if not (OUT/'complete.json').is_file():
                        print(now(),'Checking receipts and adopting unfinished missions')
                        run()
                except BaseException:
                    import traceback
                    traceback.print_exc(file=f)
                    raise
                finally:
                    sys.stdout,sys.stderr=sys.__stdout__,sys.__stderr__
    except Timeout as exc:
        if Path(exc.lock_file).name!='autoresume.lock': raise

if __name__=='__main__':
    main()
