"""Make a nominal run matrix and analyze completed, paired missions. No simulator is embedded."""
from __future__ import annotations
import argparse
import csv
from collections import Counter
import json
from pathlib import Path
from itertools import product
import math
import random

ROOT = Path(__file__).resolve().parent
SPEC = json.loads((ROOT / 'benchmark_protocol.json').read_text(encoding='utf-8'))
METHOD = {m['id']:m for m in SPEC['methods']}
PROFILES = SPEC['profiles']
COVER = SPEC['scenario']['target_coverage_pct']
N = SPEC['scenario']['evaluation_seed_count']
KEY = ['env_index','coverage_pct','method','rep']
FIELDS = KEY + ['protocol_id','weather_root','scenario_id','config_id','rep_id',
                'status','key_gbit','energy_j','duration_s','clear_s','violations']
def matrix(profile):
    """Opaque env_index and rep are ordinal identifiers, never actual experiment seeds."""
    for e,c in product(range(1,N+1), COVER):
        for a in PROFILES[profile]:
            for r in range(1, METHOD[a]['reps']+1):
                yield dict(zip(KEY, [str(e),str(c),a,str(r)]))

def write_new(path,rows,cols=None):
    rows=list(rows)
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols or list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def read_csv(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        head=reader.fieldnames or []
        if len(set(head))!=len(head) or set(FIELDS)-set(head):
            raise ValueError('Invalid header or missing fields: '+str(sorted(set(FIELDS)-set(head))))
        return list(reader)

def complete_panel(profile,rows):
    expected={tuple(x[k] for k in KEY) for x in matrix(profile)}
    seen=set()
    values={}
    assigned={}
    def consistent(name,key,value):
        if assigned.setdefault((name,key),value)!=value:
            raise ValueError(f'Inconsistent {name} for {key}')
    for line,x in enumerate(rows,2):
        if any(not str(x.get(k) or '').strip() for k in KEY+['status']):
            raise ValueError(f'Line {line}: missing ID or status')
        key=tuple(x[k] for k in KEY)
        if key not in expected or key in seen:
            raise ValueError(f'Duplicate or unknown cell {key}')
        seen.add(key)
        if x['status']!='ok':
            raise ValueError(f'{key}: {x["status"]}. Retain failures and report them separately.')
        if any(x.get(k) is None or not str(x[k]).strip() for k in FIELDS):
            raise ValueError(f'{key}: empty field')
        if float(x['violations'])!=0:
            raise ValueError(f'{key}: constraint violation')
        e,c,a,r=key
        consistent('protocol','all',x['protocol_id'])
        consistent('root',e,x['weather_root'])
        consistent('index',x['weather_root'],e)
        consistent('matched scenario',(e,c),x['scenario_id'])
        consistent('scenario pair',x['scenario_id'],(e,c))
        consistent('method config',a,x['config_id'])
        consistent('replicate id',(a,r),x['rep_id'])
        consistent('different replicates',(a,x['rep_id']),r)
        nums=[float(x[z]) for z in ('key_gbit','energy_j','duration_s','clear_s')]
        if any(not math.isfinite(z) or z<0 for z in nums) or nums[3]>nums[2]+1e-8:
            raise ValueError(f'{key}: invalid number')
        if nums[3]==0 and nums[0]!=0:
            raise ValueError(f'{key}: key without any clear transmission')
        values[(int(e),int(c),a,int(r))]=nums[0]
    if expected-seen:
        raise ValueError(f'{len(expected-seen)} missing cells. Do not substitute zeros.')
    return values

def holm(pvalues):
    order=sorted(pvalues,key=pvalues.get)
    high=0.
    out={}
    for i,k in enumerate(order):
        high=max(high,(len(order)-i)*pvalues[k])
        out[k]=min(1.,high)
    return out

def estimate(profile,data):
    import numpy as np
    from scipy.stats import t as student
    cfg=SPEC['statistics']
    names=PROFILES[profile]
    Y={a:np.array([[[data[e,c,a,r] for r in range(1,METHOD[a]['reps']+1)]
                    for c in COVER] for e in range(1,N+1)],dtype=float) for a in names}
    panel={a:arr.mean(axis=2) for a,arr in Y.items()}
    rng=np.random.default_rng(cfg['bootstrap_rng_seed'])
    idx=rng.integers(0,N,size=(cfg['bootstrap_repetitions'],N))
    def ci(x):
        lo,hi=np.quantile(x[idx].mean(axis=1),[0.025,0.975])
        return float(lo),float(hi)
    p={}
    pairs=[]
    stats=[]
    for col,cov in [(None,'macro')]+list(enumerate(COVER)):
        block={a:arr.mean(axis=1) if col is None else arr[:,col] for a,arr in panel.items()}
        for a,x in block.items():
            lo,hi=ci(x)
            stats.append(dict(method=a,coverage=cov,n_roots=N,reps=METHOD[a]['reps'],
                        mean_gbit=x.mean(),sd_across_roots=x.std(ddof=1),ci_lo=lo,ci_hi=hi))
        for ref in ('ltr_v1','eaceg'):
            for a,x in block.items():
                if a==ref:
                    continue
                diff=block[ref]-x
                lo,hi=ci(diff)
                row=dict(reference=ref,comparator=a,coverage=cov,n_roots=N,
                         delta_gbit=diff.mean(),ci_lo=lo,ci_hi=hi,
                         relative_pct=100*diff.mean()/x.mean() if x.mean()>0 else 'NA',
                         wins=int((diff>0).sum()),ties=int((diff==0).sum()),losses=int((diff<0).sum()),
                         p_raw='NA',p_holm='NA')
                if col is None and ref==cfg['primary_reference'] and a in cfg['primary_contrasts']:
                    sd=diff.std(ddof=1)
                    if sd>0 and diff.max()!=diff.min():
                        p[a]=float(2*student.sf(abs(diff.mean())*math.sqrt(N)/sd,N-1))
                        row['p_raw']=p[a]
                    else:
                        p[a]=1.0  # retain slot in Holm family, do not claim significance
                        row['p_raw']='undefined_zero_variance'
                pairs.append(row)
    if set(p)!=set(cfg['primary_contrasts']):
        raise ValueError('Incomplete family of primary tests')
    adj=holm(p)
    for row in pairs:
        if isinstance(row['p_raw'],float):
            row['p_holm']=adj[row['comparator']]
    reps=[dict(method=a,kind=METHOD[a]['kind'],rep=r+1,mean_gbit=arr[:,:,r].mean())
          for a,arr in Y.items() for r in range(arr.shape[2])]
    return stats,pairs,reps

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('operation',choices=['counts','plan','check','analyze'])
    ap.add_argument('--profile',choices=PROFILES,default=SPEC['default_target_profile'])
    ap.add_argument('--input',type=Path)
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    profile=args.profile
    if args.operation=='counts':
        for name,ids in PROFILES.items():
            print(name,len(ids),'methods,',sum(1 for _ in matrix(name)),'prospective missions')
        return
    if args.operation=='plan':
        if not args.out:
            ap.error('plan requires --out <new.csv>')
        rows=list(matrix(profile))
        random.Random(61453).shuffle(rows)
        write_new(args.out,rows,FIELDS)
        print(f'{len(rows)} planned rows, no seeds or results generated')
        return
    if not args.input:
        ap.error('use --input <missions.csv>')
    rows=read_csv(args.input)
    print('Row status:',dict(Counter(x.get('status') for x in rows)))
    data=complete_panel(profile,rows)
    print(f'{len(data)} complete paired rows. Confirm provenance and hardware logs independently.')
    if args.operation=='analyze':
        if not args.out:
            ap.error('analyze requires --out <new_folder>')
        estimates=estimate(profile,data)
        args.out.mkdir(parents=True,exist_ok=False)
        for name,table in zip(('means','paired','replicates'),estimates):
            write_new(args.out/(name+'.csv'),table)
        print('Intervals and tests conditional on fitted models and search replicates.')
if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError) as exc:
        raise SystemExit(str(exc))
