"""Windows host resource counters and fixed-work concurrency pilot."""
import os
import ctypes
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hap_benchmark.io import atomic_json, read, sha, peak_rss_bytes, digest
from hap_benchmark.environment import Environment
from hap_benchmark.scenario import load_tape
from hap_benchmark.runtime import validate_record
from .preflight import OUT, HERE, METHODS, DEV_CASES, check, now
from .planners import make, CONFIGS

class Memory(ctypes.Structure):
    _fields_=[('length',ctypes.c_uint32),('load',ctypes.c_uint32)]+[
        (k,ctypes.c_uint64) for k in ('total','available','page','page_available','virt','free','extended')]

def ticks():
    vals=[ctypes.c_ulonglong() for _ in range(3)]
    check(ctypes.windll.kernel32.GetSystemTimes(*(ctypes.byref(n) for n in vals)), 'CPU monitor')
    return vals[0].value, vals[1].value+vals[2].value

def host(prev):
    mem=Memory()
    mem.length=ctypes.sizeof(mem)
    check(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)),'RAM monitor')
    idle,total=ticks()
    cpu=None if total==prev[1] else 100*(1-(idle-prev[0])/(total-prev[1]))
    return dict(cpu_pct=cpu, ram_used_bytes=mem.total-mem.available, ram_available_bytes=mem.available,
                ram_total_bytes=mem.total, logical_cpu=os.cpu_count())

def _work(folder,idx):
    stats=read(OUT/'preflight.json')['stats']
    entries=read(OUT/'seed_manifest.json')['roles']['pilot']
    policies={m:make(m,821+idx,stats) for m in METHODS}
    cases=[Environment(load_tape(OUT/'weather'/'pilot'/entries[i-1]['weather_root']/f'p{p}.npy'))
           for i,p in DEV_CASES]
    for m,policy in policies.items():
        obs=cases[0].observation()
        validate_record(obs,policy.act(obs))
    (folder/f'{idx}.ready').touch()
    wait=time.monotonic()
    while not (folder/'go').exists():
        if time.monotonic()-wait>240:
            raise TimeoutError('CPU sample barrier')
        time.sleep(.025)
    start=time.perf_counter()
    actions={}
    for case in cases:
        obs=case.observation()
        for m,policy in policies.items():
            action=validate_record(obs,policy.act(obs))
            check(action is not None, 'smoke policy')
            actions.setdefault(m,[]).append(int(action))
    end=time.perf_counter()
    return dict(pid=os.getpid(), start=start, end=end, peak_bytes=peak_rss_bytes(), actions=actions)

def benchmark():
    path=OUT/'worker_pilot.json'
    identity=dict(configs=CONFIGS, resources=sha(Path(__file__)), planner=sha(HERE/'planners.py'),
                  beam=sha(HERE/'beam_exact.py') if (HERE/'beam_exact.py').exists() else None,
                  preflight=sha(OUT/'preflight.json'))
    if path.exists():
        old=read(path)
        check(old['identity']==identity,'worker benchmark inputs changed')
        return old
    runs=[]
    target=OUT/'worker_trials'/digest(identity)[:12]
    for n in (1,2,4,6,8):
        finished=target/f'w{n}.json'
        if finished.exists():
            runs.append(read(finished))
            continue
        prev=ticks()
        if n>1 and (n*max(r['peak_bytes_per_worker'] for r in runs)+2*1024**3>host(prev)['ram_available_bytes']
                    or n>=os.cpu_count()):
            break
        folder=target/f'{n}_{time.time_ns()}'
        folder.mkdir(parents=True)
        atomic_json(OUT/'progress.json',dict(phase='worker_pilot',workers=n,completed=0,remaining=400,
                   active_algorithms=METHODS,time_vn=now(),previous_trials=runs))
        with ProcessPoolExecutor(max_workers=n) as pool:
            jobs=[pool.submit(_work,folder,i) for i in range(n)]
            deadline=time.monotonic()+240
            while len(list(folder.glob('*.ready')))<n:
                for job in jobs:
                    if job.done(): job.result()
                if time.monotonic()>deadline:
                    (folder/'go').touch()
                    raise TimeoutError('worker warmup')
                time.sleep(.05)
            prev=ticks()
            (folder/'go').touch()
            results=[job.result() for job in jobs]
            usage=host(prev)
        seconds=max(x['end'] for x in results)-min(x['start'] for x in results)
        item=dict(workers=n, seconds=seconds, panels_per_s=2*n/seconds, host=usage,
                  peak_bytes_per_worker=max(x['peak_bytes'] for x in results),raw=results)
        check(len({r['pid'] for r in results})==n,'concurrency')
        atomic_json(finished,item,immutable=True)
        runs.append(item)
        print(now(),n,item['panels_per_s'],usage,flush=True)
    best=max(r['panels_per_s'] for r in runs)
    selected=min(r['workers'] for r in runs if r['panels_per_s']>=.95*best)
    result=dict(identity=identity, measurements=runs, workers=selected,
                rule='Fewest workers within 5% of maximum measured mixed five-decision panels/s after warmup, preserving 2 GiB host headroom.',
                scope='Two DEV initial observations per worker. Throughput only, no latency inference.')
    atomic_json(path,result,immutable=True)
    return result

if __name__=='__main__':
    print(benchmark()['workers'])
