"""Freeze the independent CPU panel after all ten full development missions."""
from pathlib import Path
from statistics import mean
import numpy as np
from hap_benchmark.io import atomic_json,digest,read,sha
from hap_benchmark.scenario import load_tape
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.simulation.mission import validate
from hap_uav_cvqkd.qkd import terminal_key
from hap_uav_cvqkd.resources import config
from .preflight import OUT,HERE,check,now,weather,evidence
from .missions import design,schedule,accepted,identity
from .profiling import profile
from .report import report

def verify_mission(row):
    cfg=config()
    tape=load_tape(row['tape_path'])
    with np.load(row['trajectory_path'],allow_pickle=False) as arrays:
        validate(arrays,cfg)
        q=arrays['q']
        n=len(q)-1
        check(n==row['duration_s'] and n==len(arrays['latency_ns'])==len(arrays['selected']),'slot accounting')
        check(np.array_equal(q[0],cfg.initial_xy),'initial position')
        check(arrays['energy'].sum()==row['energy_j'],'receipt energy')
        actual=arrays['actual']
        # Re-sample with native arrival geometry only after path commitment.
        for t,x in enumerate(q):
            obs=BinaryCloudSnapshot(tape[t],None,t*cfg.dt_s,cfg)
            check(obs.sample_blockage(x[None])[0]==actual[t],'experienced cloud mismatch')
        clear=int((actual[1:]==0).sum())
        check(clear==row['clear_s'] and abs(1-clear/n-row['blockage_ratio'])<1e-12,'cloud accounting')
        key=terminal_key(q,actual,1e8)[0]/1e9
        check(key==row['key_gbit'],'terminal key disagreement')
    return dict(cell_id=row['cell_id'],receipt_sha256=row['receipt_sha256'],verified_slots=n,
                exact_arrivals=True,exact_key=True,key_gbit=key)

def certification(role,plan,rows):
    checks=[]
    indexed={r['cell_id']:r for r in rows}
    check(len(rows)==len(indexed)==len(plan['schedule']),'missing or duplicate mission')
    for cell in plan['schedule']:
        ident=identity(role,cell,plan)
        row=accepted(role,ident,plan)
        check(indexed[cell['cell_id']]==row,'archived row changed')
        dest=OUT/'validation'/role/(row['cell_id']+'.json')
        v=read(dest) if dest.exists() else verify_mission(row)
        check(v['cell_id']==row['cell_id'] and v['receipt_sha256']==row['receipt_sha256']
              and v['key_gbit']==row['key_gbit'] and v['exact_key'] and v['exact_arrivals']
              and v['verified_slots']==row['duration_s'],'stale numerical replay')
        atomic_json(dest,v,immutable=True)
        checks.append(v)
    return checks

def freeze(audit,manifest,plan,rows):
    check(len(rows)==10 and plan==design(audit,manifest),'need complete DEV evidence')
    check(evidence()==(audit,manifest),'source or seed guard changed')
    pilot=certification('pilot',plan,rows)
    body=dict(plan,phase='FROZEN_CPU_ONLY',pilot_design=digest(plan),pilot_receipts=pilot,
        schedule=schedule('evaluation',manifest),
        worker_pilot=sha(OUT/'worker_pilot.json'), smoke=sha(OUT/'test_smoke.log'),
        statistical_unit='20 independent weather roots, paired across methods and four coverage levels. One search RNG per cell.',
        confidence='Pointwise 95% percentile bootstrap across roots, 10000 draws, seed 817303. No multiplicity-adjusted superiority claim.',
        latency='Fresh serial process per method. 100 warmup calls, 3 passes, up to 12 observed EACEG states per root and coverage, stratified by battery and candidate branch.',
        trajectory_case='First allocated weather root at 60 percent',
        reporting_sources={k:sha(HERE/k) for k in ('report.py','profiling.py','confirmation.py','storage.py','controller.py','monitor.py','resources.py')})
    path=OUT/'protocol.lock.json'
    atomic_json(path,body,immutable=True)
    return body

def pilot_report(rows):
    progress=read(OUT/'pilot_progress.json')
    resource=progress['host']
    labels=dict(eaceg='EACEG',ltr_v1='LTR-EACEG V1',beam='Beam Search MPC',mcts='MCTS',cem='CEM-MPC')
    summary=['# Kết quả pilot CPU', '',
             f"Hoàn thành 10/10 mission phát triển lúc {progress['time_vn']}. "
             "Bước kế tiếp là xác minh đầy đủ các kết quả trước khi khóa cấu hình. "
             "Tại thời điểm này chưa có mission đánh giá độc lập nào hoàn thành, còn 400 mission.", '',
             '| Thuật toán | 20% Gbit | 60% Gbit | Trung bình giây/mission | Còn lại |',
             '|---|---:|---:|---:|---:|']
    for m,name in labels.items():
        pair=sorted([r for r in rows if r['method']==m],key=lambda r:r['coverage_pct'])
        check([r['coverage_pct'] for r in pair]==[20,60],'pilot cases')
        summary.append(f"| {name} | {pair[0]['key_gbit']:.6f} | {pair[1]['key_gbit']:.6f} | "
                       f"{mean(r['elapsed_s'] for r in pair):.2f} | 80 |")
    summary+=['',f"Máy sử dụng {resource['ram_used_bytes']/2**30:.2f}/{resource['ram_total_bytes']/2**30:.2f} GiB RAM. "
              f"Mức sử dụng CPU tại lần lấy mẫu cuối là {resource['cpu_pct']}%. "
              f"Giới hạn song song là {progress['workers']} worker. Các worker pilot đã hoàn tất.",
              '',f"Ước tính ban đầu cho riêng 400 mission là {progress['eta_remaining_s']/3600:.2f} giờ "
              f"với mốc dự kiến {progress['estimated_completion_vn']} theo giờ Việt Nam. "
              "Cách tính lấy 80 lần tổng thời gian trung bình của từng thuật toán chia cho số worker. "
              "Dữ liệu chỉ gồm hai trường hợp phát triển với hai seed khác nhau. Tải song song thay đổi trong quá trình chạy. "
              "Dự báo chưa tính thời gian tạo mây, khởi tạo, đo độ trễ tuần tự, phân tích, nghỉ máy hoặc khởi động lại.",
              '',"Các giá trị khóa là ước lượng có xét giới hạn ước lượng tham số. Chưa thể kết luận ưu thế hoặc bảo mật composable từ pilot."]
    path=OUT/'PILOT_REPORT_VI.md'
    if not path.exists():
        temp=path.with_suffix('.tmp')
        temp.write_text('\n'.join(summary)+'\n',encoding='utf-8')
        temp.replace(path)

def finish(audit,manifest,plan,monitor,execute):
    pilot_report(monitor.pilot)
    monitor.update('validating_pilot')
    lock=freeze(audit,manifest,plan,monitor.pilot)
    check(len(lock['schedule'])==400,'evaluation panel')
    # On resume, keep completed counts visible during re-validation of each tape.
    for cell in lock['schedule']:
        if (OUT/'missions'/'evaluation'/cell['cell_id']/'receipt.json').exists():
            monitor.done.append(accepted('evaluation',identity('evaluation',cell,lock),lock))
    for entry in manifest['roles']['evaluation']:
        monitor.update('evaluation_weather',building_root=entry['index'],evaluation_protocol=digest(lock))
        weather('evaluation',entry,manifest,lock)
    monitor.done.clear()
    execute('evaluation',lock,monitor)
    monitor.update('validating_evaluation')
    validation=certification('evaluation',lock,monitor.done)
    atomic_json(OUT/'numerical_verification.json',dict(checked=len(validation),missions=validation,
                protocol=digest(lock)),immutable=True)
    monitor.update('serial_profiling',serial_profile_workers=1)
    profiles=profile(OUT,monitor.done,audit['stats'])
    monitor.update('statistics_and_figures')
    report(OUT,monitor.done,profiles)
    check(lock==freeze(audit,manifest,plan,monitor.pilot),'protocol changes')
    final=dict(status='COMPLETE_CPU_PLANNING',time_vn=now(),missions=len(validation),
               pilot_missions=len(monitor.pilot),controlled_rows=len(profiles),protocol=digest(lock),
               report=read(OUT/'latest_report.json'),original_stage4='NOT_RUN',
               original_heldout_accessed=False,composable_security_ready=False)
    atomic_json(OUT/'complete.json',final,immutable=True)
    monitor.update('complete',report=final['report'])
