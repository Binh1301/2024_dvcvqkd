"""Single-mission entrypoint, fixed policy identities and restart verification."""
from pathlib import Path
import sys
import math
from filelock import FileLock
from hap_benchmark.io import ROOT,atomic_json,digest,read,sha,derive_seed
from hap_benchmark.runner import run_mission, online_producer_identity
from hap_benchmark.scenario import load_tape, COVERAGES
from .preflight import OUT,HERE,METHODS,DEV_CASES,check
from .planners import make,CONFIGS

def producers():
    names=('__init__.py','planners.py','beam_exact.py','preflight.py','missions.py')
    return {k:sha(HERE/k) for k in names}|{'io.py':sha(ROOT/'src/hap_benchmark/io.py')}

def schedule(role,manifest):
    check(role in ('pilot','evaluation'),'invalid phase')
    cases=DEV_CASES if role=='pilot' else [(i,p) for i in range(1,21) for p in COVERAGES]
    rows=[]
    for i,p in cases:
        entry=manifest['roles'][role][i-1]
        check(entry['index']==i,'root ordering')
        for method in METHODS:
            seed=derive_seed('cpu-only-v1',role,entry['weather_root'],p,method)%2**32
            rows.append(dict(env_index=i,weather_root=entry['weather_root'],coverage_pct=p,method=method,
                cell_id=f'r{i:02d}_p{p}_{method}',config_id=digest(CONFIGS[method]),rng_seed=seed,rep=1,
                rep_id=f'{method}-{seed}'))
    check(len({x['cell_id'] for x in rows})==len(rows),'duplicate cell')
    return rows

def design(audit,manifest):
    check(tuple(CONFIGS)==METHODS,'unexpected method')
    return dict(phase='CPU_DEVELOPMENT', manifest=digest(manifest),preflight=digest(audit),
        native_producer_id=audit['native_producer_id'], producers=producers(),stats=audit['stats'],
        configs=CONFIGS, schedule=schedule('pilot',manifest),
        selection='Retain all requested fixed budgets after successful full DEV missions. No yield-based selection.',
        objective='Native mission PE-limited estimate once per trajectory at 1e8 symbols/s. Search proxy uses predicted clear slots plus expected train-calibrated surviving clear slots. No true future mask in planner.',
        deployment='One first action per slot. One reproducible policy RNG stream per root, coverage and method.',
        original_heldout_accessed=False,original_stage4='NOT_RUN')

def identity(role,row,plan):
    folder=OUT/'weather'/role/row['weather_root']
    meta=read(folder/'scenario.json')
    name=meta['tapes'][str(row['coverage_pct'])]
    tape=folder/name
    check(name==f"p{row['coverage_pct']}.npy" and sha(tape)==meta['files'][name], 'tape integrity')
    return dict(row,protocol_id=digest(plan),scenario_id=digest([meta['scenario_id'],row['coverage_pct'],meta['files'][name]]),
                tape_path=str(tape),tape_sha256=meta['files'][name],split=role)

def accepted(role,ident,plan):
    folder=OUT/'missions'/role/ident['cell_id']
    if not (folder/'receipt.json').exists():
        return None
    r=read(folder/'receipt.json')
    row=r['row']
    check(r['status']=='ok' and r['producer_id']==plan['native_producer_id']
          and r['identity']==ident==read(folder/'identity.json')
          and all(row[k]==v for k,v in ident.items()),'receipt identity')
    check(set(r['artifacts'])=={'identity.json','trajectory.npz','decisions.csv.gz'},'incomplete artifacts')
    for name,h in r['artifacts'].items():
        check(sha(folder/name)==h,'artifact checksum')
    check(row['violations']==0 and row['status']=='ok' and 0<row['duration_s']<=3000
          and row['termination_reason'] in ('HORIZON_REACHED','NO_FEASIBLE_ACTION')
          and row['energy_j']<=359640.000001 and math.isfinite(row['key_gbit'])
          and OUT/row['trajectory_path']==folder/'trajectory.npz','unresolved mission')
    return dict(row,trajectory_path=str(folder/'trajectory.npz'),receipt_sha256=sha(folder/'receipt.json'))

def worker(role,cell_id,expected):
    check(role in ('pilot','evaluation'),'phase')
    manifest=read(OUT/'seed_manifest.json')
    audit=read(OUT/'preflight.json')
    plan=read(OUT/('protocol.lock.json' if role=='evaluation' else 'pilot_design.json'))
    check(digest(plan)==expected and plan['manifest']==digest(manifest)
          and plan['preflight']==digest(audit) and plan['configs']==CONFIGS
          and plan['native_producer_id']==digest(online_producer_identity())
          and plan['producers']==producers() and plan['schedule']==schedule(role,manifest),'changed study inputs')
    if role=='evaluation':
        check(plan['phase']=='FROZEN_CPU_ONLY' and len(plan['pilot_receipts'])==10
              and plan['pilot_design']==digest(design(audit,manifest)),'pilot/lock incomplete')
    else:
        check(plan==design(audit,manifest),'development protocol mismatch')
    row=next(x for x in plan['schedule'] if x['cell_id']==cell_id)
    ident=identity(role,row,plan)
    folder=OUT/'missions'/role/cell_id
    folder.mkdir(parents=True,exist_ok=True)
    with FileLock(str(folder/'mission.lock'),timeout=0):
        if accepted(role,ident,plan) is not None:
            return
        policy=make(row['method'],row['rng_seed'],audit['stats'])
        tape=load_tape(ident['tape_path'])
        run_mission(OUT,role,ident,policy,tape,checkpoint_every=25 if row['method'] in ('mcts','cem') else 100)
        check(accepted(role,ident,plan) is not None, 'missing final receipt')

if __name__=='__main__':
    worker(*sys.argv[1:])
