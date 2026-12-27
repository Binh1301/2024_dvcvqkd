"""Verify one production decision per executed slot and summarize pooled latency."""
from __future__ import annotations
from array import array
import argparse
from collections import defaultdict
import csv
import gzip
from pathlib import Path
import numpy as np
import study

BUDGETS=study.SPEC["runtime"]["thresholds_ms"]
HEAD=study.KEY+['protocol_id','scenario_id','rep_id','slot','latency_ns','fallback','mode']
def cell(x):
    return tuple(x[f] for f in study.KEY)

def validate_and_collect(missions,traces,dt):
    if not np.isfinite(dt) or dt<=0:
        raise ValueError('slot duration must be positive')
    lookup={cell(x):x for x in missions}
    if len(lookup)!=len(missions):
        raise ValueError('duplicate mission')
    buffers={}
    for k,x in lookup.items():
        count=float(x['duration_s'])/dt
        if not np.isfinite(count) or count<0 or abs(count-round(count))>1e-6:
            raise ValueError(f'{k}: duration must be an integer number of slots')
        buffers[k]=[array('q',[-1])*round(count),0]
    for x in traces:
        k=cell(x)
        if k not in lookup:
            raise ValueError('unknown mission '+str(k))
        ref=lookup[k]
        if any(x[f]!=ref[f] for f in ('protocol_id','scenario_id','rep_id')):
            raise ValueError('wrong protocol, scenario or replicate')
        if x['mode']!='fixed_work' or x['fallback'] not in ('0','1'):
            raise ValueError('expected fixed_work and a 0/1 fallback indicator')
        t=int(x['slot'])-1
        ns=int(x['latency_ns'])
        buf=buffers[k][0]
        if t<0 or t>=len(buf) or ns<0 or buf[t]!=-1:
            raise ValueError('bad or duplicate call '+str(k))
        buf[t]=ns
        buffers[k][1]+=int(x['fallback'])
    groups=defaultdict(list)
    for (e,c,a,r),(buf,fb) in buffers.items():
        if -1 in buf:
            raise ValueError(f'missing timing {e},{c},{a},{r}')
        for label in (c,'pooled'):
            groups[a,label].append((np.frombuffer(buf,dtype=np.int64),fb))
    return groups

def summarize(groups):
    for (a,c),parts in sorted(groups.items()):
        raw=np.concatenate([z[0] for z in parts])
        n=raw.size
        stats=dict(method=a,coverage=c,missions=len(parts),missions_with_actions=sum(len(z)>0 for z,_ in parts),
                   calls=n,fallback_count=sum(f for _,f in parts))
        stats['fallback_rate']=stats['fallback_count']/n if n else 'NA'
        names=['mean_ms','median_ms','p95_ms','p99_ms','max_ms']
        vals=[float(raw.mean())/1e6,*list(np.quantile(raw,[.5,.95,.99,1.])/1e6)] if n else ['NA']*5
        stats.update(zip(names,vals))
        for b in BUDGETS:
            limit=b*1000000
            misses=int(np.count_nonzero(raw>limit))
            stats[f'misses_{b}ms']=misses
            stats[f'miss_rate_{b}ms']=misses/n if n else 'NA'
            stats[f'missions_with_miss_{b}ms']=sum(bool(np.any(z>limit)) for z,_ in parts)
        yield stats

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile',choices=study.PROFILES,default=study.SPEC['default_target_profile'])
    p.add_argument('--missions',type=Path,required=True)
    p.add_argument('--decisions',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--slot-s',type=float,default=study.SPEC['check_against_repository']['slot_s'])
    args=p.parse_args()
    missions=study.read_csv(args.missions)
    study.complete_panel(args.profile,missions)
    op=gzip.open if args.decisions.suffix=='.gz' else open
    with op(args.decisions,'rt',encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if set(HEAD)-set(reader.fieldnames or []):
            raise ValueError('missing decision-log fields')
        groups=validate_and_collect(missions,reader,args.slot_s)
    study.write_new(args.out,summarize(groups))
    print('Wrote pooled fixed-work statistics. Miss rates are fractions.')
if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,OverflowError) as exc:
        raise SystemExit(str(exc))

