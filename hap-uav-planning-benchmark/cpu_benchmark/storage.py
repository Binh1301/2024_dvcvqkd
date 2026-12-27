"""Bounded retry for transient Windows file sharing conflicts during atomic writes."""
import os
import sys
import time
import pickle
from pathlib import Path
from filelock import FileLock
from hap_benchmark import io, runner
from hap_benchmark.environment import Environment
from hap_benchmark.scenario import load_tape
from .preflight import OUT,check,now
from .missions import worker, identity
from .planners import make

class RetryingOS:
    def __getattr__(self,name):
        return getattr(os,name)
    def replace(self,src,dst):
        for i in range(11):
            try:
                return os.replace(src,dst)
            except PermissionError as exc:
                if getattr(exc,'winerror',None) not in (5,32,33) or i==10:
                    raise
                time.sleep(min(.03*2**i,1.))

def enable():
    # Scope the I/O adapter to artifact writers, preserving the original modules on disk.
    io.os=runner.os=RetryingOS()

def recover_cem():
    folder=OUT/'missions'/'pilot'/'r02_p60_cem'
    plan=io.read(OUT/'pilot_design.json')
    ident=identity('pilot',next(r for r in plan['schedule'] if r['cell_id']==folder.name),plan)
    archive=OUT/'recovery'/'cem_p60'
    archive.mkdir(parents=True,exist_ok=True)
    with FileLock(str(folder/'mission.lock'),timeout=0):
        path=folder/'checkpoint.pkl'
        newer=folder/'checkpoint.pkl.tmp'
        check(not (folder/'receipt.json').exists(),'mission already complete')
        old=pickle.loads(path.read_bytes())
        new=pickle.loads(newer.read_bytes())
        check(len(old['decisions'])==175 and len(new['decisions'])==200
              and old['decisions']==new['decisions'][:175],'common prefix')
        for f,state in [(path,old),(newer,new)]:
            check(state['identity']==ident and state['producer_id']==plan['native_producer_id'],'identity')
            env=Environment(load_tape(ident['tape_path']))
            env.load_state_dict(state['environment'])
            check(env.slot==len(state['decisions']) and not env.done,'mission length')
            policy=make('cem',ident['rng_seed'],plan['stats'])
            policy.load_state_dict(state['policy'])
            check(policy.state_dict()==state['policy'],'RNG round trip')
            with (archive/f.name).open('xb') as out:
                out.write(f.read_bytes())
            check(io.sha(f)==io.sha(archive/f.name),'archive')
        for name in ('energy','actual','qpath','headings','remaining','selected'):
            prefix=old['environment'][name]
            check(prefix==new['environment'][name][:len(prefix)],'state prefix')
        io.os.replace(newer,path)
        io.atomic_json(archive/'restoration.json',dict(time_vn=now(),slots=200,from_slots=175,
            prefix_verified=True,environment_restored=True,rng_round_trip=True,sha256=io.sha(path),
            reason='Windows sharing conflict on atomic replace. Recovered fully written temporary checkpoint.'),
            immutable=True)

if __name__=='__main__':
    enable()
    if sys.argv[1:] == ['recover-pilot']:
        recover_cem()
    else:
        worker(*sys.argv[1:])
