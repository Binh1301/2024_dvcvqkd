"""Record authorized archival metadata and validated completed work, without fitting models."""
from pathlib import Path
from hap_benchmark.io import read,sha,atomic_json
from .preflight import OUT,OLD,check

def snapshot():
    reg=read(OLD/'seed_manifest.json')
    train=read(OLD/'train_statistics.json')['rows']
    summary=[]
    for r in train:
        entry=reg['roles']['train'][r['env_index']-1]
        summary.append({k:r[k] for k in ('cell_id','method','weather_root','coverage_pct','duration_s')}|
                       {'weather_seed':entry['weather_seed']})
    training=[]
    for sub in ('smoke_training','training'):
        for path in sorted((OLD/sub).rglob('progress.json')):
            state=read(path)
            checkpoint=state['checkpoint']
            f=path.parent/checkpoint['file']
            check(sha(f)==checkpoint['sha256'],'checkpoint digest mismatch')
            training.append(dict(method=state['method'],steps=state['steps'],status=state['status'],
                target_steps=state['target_steps'],training_seed=state['training_seed'],
                path=f.relative_to(OLD).as_posix(),sha256=checkpoint['sha256']))
    check(read(OUT/'verified_training_pause.json')==read(OLD/'training/a2c/pilot/lr0.0001_terminal/progress.json'),
          'paused training changed')
    inventory=dict(extended_run=OLD.name,training=training,completed_train_eaceg=summary,
        old_extended_missions={k:len(list((OLD/'missions'/k).glob('*/receipt.json')))
                                for k in ('train_statistics','development','evaluation')},
        old_extended_lock=(OLD/'protocol.lock.json').exists(),
        pause='A2C saved at its SIGINT handler. The worker lock blocked automatic dispatch of additional neural training.',
        old_followup_task='HapUavStage2Extended20261226 disabled, queue retained.',
        new_task='HapUavCpuPlanning20261227', old_experiments_restarted=False,
        comparison_scope='Previously exposed development runs and smoke trajectories excluded from the independent CPU panel.')
    atomic_json(OUT/'prior_inventory.json',inventory,immutable=True)
    print(len(summary),len(training))

if __name__=='__main__':snapshot()
