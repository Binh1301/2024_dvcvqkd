"""CPU-only worker supervisor. Resume committed checkpoints after reboots."""
from collections import deque
from pathlib import Path
import os
import sys
import subprocess
import time
import traceback
from filelock import FileLock,Timeout
from hap_benchmark.io import ROOT,atomic_json,read,digest,sha,csv_write
from .preflight import OUT,HERE,check,prepare,now,weather
from .resources import benchmark,host,ticks
from .monitor import Progress
from .storage import enable
from .missions import identity,accepted,design,schedule,producers

class Adopted:
    """Watch a surviving worker through its mission lock without signalling it."""
    def __init__(self,path):
        self.path=path
    def poll(self):
        try:
            with FileLock(str(self.path/'mission.lock'),timeout=0):
                return 0 if (self.path/'receipt.json').exists() else 1
        except Timeout:
            return None

def execute(role,plan,monitor):
    target=monitor.pilot if role=='pilot' else monitor.done
    pending=deque()
    for row in plan['schedule']:
        ident=identity(role,row,plan)
        receipt=accepted(role,ident,plan)
        if receipt is None:
            pending.append(ident)
        else:
            target.append(receipt)
    check(len(target)+len(pending)==(10 if role=='pilot' else 400),'bad panel')
    active={}
    for ident in list(pending):
        folder=OUT/'missions'/role/ident['cell_id']
        if (folder/'mission.lock').exists():
            existing=Adopted(folder)
            if existing.poll() is None:
                active[existing]=ident
                pending.remove(ident)
    error=None
    changed=True
    last=0
    while active or pending:
        for proc,ident in list(active.items()):
            code=proc.poll()
            if code is None: continue
            del active[proc]
            changed=True
            if code:
                error=f"{role} {ident['cell_id']} exit {code}, see worker log"
                continue
            result=accepted(role,ident,plan)
            check(result is not None,'worker stopped without receipt')
            target.append(result)
            print(now(),role,len(target),ident['cell_id'],result['elapsed_s'],flush=True)
            monitor.update(role,active.values())
        if error and not active: raise RuntimeError(error)
        while not error and pending and len(active)<monitor.workers:
            if active and host(monitor.prev)['ram_available_bytes']<2*1024**3: break
            ident=pending.popleft()
            folder=OUT/'logs'/role
            folder.mkdir(parents=True,exist_ok=True)
            with (folder/(ident['cell_id']+'.log')).open('ab') as handle:
                proc=subprocess.Popen([sys.executable,'-B','-X','utf8','-m','cpu_benchmark.storage',role,
                    ident['cell_id'],digest(plan)],cwd=ROOT,stdout=handle,stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NO_WINDOW)
            active[proc]=ident
            changed=True
        if changed or time.monotonic()-last>15:
            monitor.update(role,active.values(),pending=len(pending),error=error)
            last=time.monotonic()
            changed=False
        if active: time.sleep(1)
    if error: raise RuntimeError(error)
    target.sort(key=lambda r:r['cell_id'])
    csv_write(OUT/(role+'_missions.csv'),target)

def pilot():
    audit,manifest=prepare()
    plan=design(audit,manifest)
    atomic_json(OUT/'pilot_design.json',plan,immutable=True)
    smoke=(OUT/'test_smoke.log').read_text(encoding='utf-16')
    check('Ran 26 tests' in smoke and smoke.strip().endswith('OK') and 'FAILED (' not in smoke,'smoke test record')
    bench=benchmark()
    check(bench['identity']['configs']==plan['configs'],'worker drift')
    monitor=Progress(bench['workers'])
    execute('pilot',plan,monitor)
    check(len(monitor.pilot)==10,'incomplete DEV')
    status=monitor.update('pilot_complete')
    if not (OUT/'pilot_progress.json').exists():
        atomic_json(OUT/'pilot_progress.json',status,immutable=True)
        print('PILOT_COMPLETE',status,flush=True)
    return audit,manifest,plan,monitor

def run():
    enable()
    if (OUT/'complete.json').exists():
        return
    try:
        with FileLock(str(OUT/'controller.lock'),timeout=0):
            if (OUT/'complete.json').exists(): return
            try:
                audit,manifest,plan,monitor=pilot()
                from .confirmation import finish
                finish(audit,manifest,plan,monitor,execute)
            except Exception as exc:
                log=OUT/'failures'/f'{time.time_ns()}.json'
                err=dict(time_vn=now(),phase='review_required',reason=str(exc),traceback=traceback.format_exc(),
                         last_progress=read(OUT/'progress.json') if (OUT/'progress.json').exists() else {})
                atomic_json(log,err,immutable=True)
                atomic_json(OUT/'progress.json',dict(phase='review_required',failure=str(log),time_vn=now()))
                raise
    except Timeout as e:
        if Path(e.lock_file).name!='controller.lock': raise

if __name__=='__main__':
    run()
