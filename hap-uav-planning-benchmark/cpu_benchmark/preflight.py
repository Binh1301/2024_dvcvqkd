"""Audit existing results and allocate a separate CPU study."""
import hashlib
import inspect
import platform
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from datetime import datetime, timezone, timedelta
import numpy as np
from filelock import FileLock
from hap_benchmark.audit import (verify_release, installed_identity, _known_seed_hashes,
                                 DEFAULT_RELEASE, FROZEN_SHA256)
from hap_benchmark.io import ROOT, atomic_json, digest, sha, read
from hap_benchmark.runner import online_producer_identity
from hap_benchmark.scenario import build, validate_seed, COVERAGES
from hap_benchmark.environment import KMAX
from hap_uav_cvqkd.resources import config
from hap_uav_cvqkd.qkd import terminal_key

OUT = ROOT / 'results' / 'cpu_advanced_planning_benchmark'
OLD = ROOT / 'runs' / '20261226_extended_01'
HERE = Path(__file__).resolve().parent
VNT = timezone(timedelta(hours=7))
METHODS = ('eaceg','ltr_v1','beam','mcts','cem')
DEV_CASES = ((1,20),(2,60))
NAMESPACE = 'cpu-independent-planning-v1-20261227'

def now():
    return datetime.now(VNT).isoformat(timespec='seconds')

def check(value, reason):
    if not value:
        raise ValueError(reason)

def token(seed):
    return hashlib.sha256(str(seed).encode('ascii')).hexdigest()

def allocate(registry, denied):
    used = set(denied)
    roots = set()
    for entries in registry["roles"].values():
        for row in entries:
            check(token(row['weather_seed']) not in used and row['weather_root'] not in roots, 'old registry collision')
            used.add(token(row['weather_seed']))
            roots.add(row['weather_root'])
    roles = {'pilot': [{k:r[k] for k in ('index','weather_root','weather_seed')}
                       for r in registry['roles']['dev'][:2]], 'evaluation': []}
    i = 0
    while len(roles['evaluation']) < 20:
        raw = hashlib.sha256(f'{NAMESPACE}:weather:{i}'.encode()).digest()
        i += 1
        seed = int(np.random.SeedSequence(np.frombuffer(raw,dtype='<u4')).generate_state(1)[0])
        root = raw[:16].hex()
        if token(seed) in used or root in roots:
            continue
        validate_seed(seed)
        roles['evaluation'].append(dict(index=len(roles['evaluation'])+1,weather_root=root,weather_seed=seed))
        used.add(token(seed))
        roots.add(root)
    return dict(namespace=NAMESPACE, roles=roles, excluded_existing_roots=sum(map(len,registry['roles'].values())),
                denylist_hash_count=len(denied), collisions_skipped=i-20,
                pilot_cases=[list(x) for x in DEV_CASES], protected_data_accessed=False,
                exclusions='All allocated extended roots, authorized public seed metadata and reserved hashes. Unlisted historical seeds unknown.')

def verified_stats(producer):
    old = read(OLD/'train_statistics.json')
    rows = old['rows']
    check(len(rows)==16 and {(r['env_index'],r['coverage_pct']) for r in rows}==
          {(i,p) for i in range(1,5) for p in COVERAGES}, 'train coverage')
    registry = read(OLD/'seed_manifest.json')['roles']['train']
    for r in rows:
        folder = OLD/'missions'/'train_statistics'/r['cell_id']
        rec = read(folder/'receipt.json')
        check(rec['producer_id']==producer and rec['row']==r and r['status']=='ok'
              and r['method']=='eaceg' and r['weather_root']==registry[r['env_index']-1]['weather_root']
              and rec['identity']==read(folder/'identity.json'), 'training receipt')
        for name,h in rec['artifacts'].items():
            check(sha(folder/name)==h, 'training artifact integrity')
    duration=sum(r['duration_s'] for r in rows)
    stats=dict(ubar=sum(r['clear_s'] for r in rows)/duration,ebar=sum(r['energy_j'] for r in rows)/duration)
    check(all(v==old[k] for k,v in stats.items()), 'train calibration drift')
    return stats

def evidence():
    release = verify_release(expected_entries=190)
    wheel = installed_identity()
    check(FROZEN_SHA256 in wheel['files'].values(), 'unexpected LTR checkpoint')
    producer = digest(online_producer_identity())
    stats = verified_stats(producer)
    prior = {}
    for group in ('lightweight','full_regression'):
        found = [f for f in (OLD/'audit'/group).glob('*/receipt.json') if read(f)['status']=='CURRENTLY_VERIFIED_PASS']
        check(found, 'prerequisite '+group)
        prior[group]=sha(sorted(found)[-1])
    check(read(OLD/'weather_verification.json')['status']=='CURRENTLY_VERIFIED_PASS', 'weather regression')
    denied, sources = _known_seed_hashes(DEFAULT_RELEASE)
    reg = read(OLD/'seed_manifest.json')
    manifest = allocate(reg,denied)
    cfg = config()
    pars=inspect.signature(terminal_key).parameters
    check((cfg.dt_s,cfg.energy_j,KMAX)==(1,359640,3000) and any(x.default==1e8 for x in pars.values()),'physical parameters')
    audit = dict(status='PASS', source_sha256=release['snapshot_sha256'], native_files=wheel['verified_files'],
        frozen_ltr_sha256=FROZEN_SHA256, native_producer_id=producer, prior_regressions=prior,
        native_config=asdict(cfg), fs=100000000, kmax=KMAX, coverages=list(COVERAGES),
        train_statistics_sha256=sha(OLD/'train_statistics.json'), verified_train_missions=16,stats=stats,
        weather_verification_sha256=sha(OLD/'weather_verification.json'), seed_guard=sources,
        original_stage4='NOT_RUN', composable_security_ready=False, original_heldout_accessed=False,
        python=platform.python_version(), packages={x:version(x) for x in ('numpy','scipy','scikit-learn','xgboost')},
        excluded_manifest_sha256=sha(OLD/'seed_manifest.json'), request_sha256=sha(OUT/'REQUEST.txt'),
        seed_manifest_digest=digest(manifest))
    return audit,manifest

def weather(role,entry,manifest,lock=None):
    check(entry in manifest['roles'][role] and role in ('pilot','evaluation'), 'unregistered weather')
    check(read(OUT/'seed_manifest.json')==manifest, 'seed registry changed')
    if role=='evaluation':
        check(lock is not None and read(OUT/'protocol.lock.json')==lock
              and lock['manifest']==digest(manifest) and lock['phase']=='FROZEN_CPU_ONLY', 'evaluation locked')
    folder = OUT/'weather'/role/entry['weather_root']
    folder.mkdir(parents=True,exist_ok=True)
    with FileLock(str(folder/'build.lock')):
        meta = build(entry['weather_seed'],folder)
        check(meta['builder_sha256']==sha(ROOT/'src/hap_benchmark/scenario.py'), 'weather producer')
        check(digest({k:v for k,v in meta.items() if k!='scenario_id'})==meta['scenario_id'],'weather metadata')
    return folder,meta

def prepare():
    OUT.mkdir(parents=True,exist_ok=True)
    with FileLock(str(OUT/'preflight.lock')):
        audit,manifest=evidence()
        atomic_json(OUT/'seed_manifest.json',manifest,immutable=True)
        atomic_json(OUT/'preflight.json',audit,immutable=True)
        for e in manifest['roles']['pilot']:
            weather('pilot',e,manifest)
        return audit,manifest

if __name__=='__main__':
    print(prepare()[0]['stats'])
