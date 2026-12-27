"""Print the most recent verified controller heartbeat without creating new work."""
from pathlib import Path
from datetime import datetime
import json
import time

def latest():
    out=Path(__file__).resolve().parents[1]/'results'/'cpu_advanced_planning_benchmark'
    paths=[out/name for name in ['progress.json','live_pilot.json'] if (out/name).exists()]
    if not paths:
        return {'phase':'not_started'}
    main=json.loads(paths[0].read_text(encoding='utf-8'))
    if len(paths)>1 and main['phase']=='pilot' and not (out/'pilot_progress.json').exists():
        supplemental=json.loads(paths[1].read_text(encoding='utf-8'))
        if time.time()-paths[1].stat().st_mtime<90 and supplemental.get('recovered_cem'):
            return supplemental
    return main

if __name__=='__main__':
    print(json.dumps(latest(),indent=2,ensure_ascii=False))
