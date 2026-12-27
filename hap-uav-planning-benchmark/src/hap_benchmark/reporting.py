"""Evidence-based study reports; missing results never become zero-key runs."""
from __future__ import annotations
import csv
from pathlib import Path
import time
import numpy as np
from .io import atomic_json, csv_write, read, sha

METHODS = ("ltr_v1","eaceg","a2c","dqn","ppo","d3qn","beam","mcts","ranknet","cem","sac")
LABELS = dict(zip(METHODS,("LTR-EACEG V1","EACEG","Masked A2C","Masked DQN","Masked PPO","n-step Dueling DDQN","Beam MPC","UCT-MCTS","RankNet hybrid","Categorical CEM-MPC","Discrete SAC")))


def table(path):
    if not path.exists():return []
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))


def number(value):
    try:
        x=float(value)
        return x if np.isfinite(x) else None
    except (TypeError,ValueError):return None


def fmt(value):
    value=number(value)
    return "NOT_RUN/NA" if value is None else f"{value:.6g}"


def training_counts(run):
    result={m:dict(steps=0,elapsed_s=0.0,complete_fits=0,planned_steps=3400000 if m in ("a2c","dqn","ppo","d3qn","sac") else 0) for m in METHODS}
    for path in sorted((run/"training").glob("**/progress.json")):
        x=read(path);m=x.get("method")
        if m not in result:continue
        result[m]["steps"]+=int(x.get("steps",0))
        result[m]["elapsed_s"]+=float(x.get("elapsed_s",0))
        result[m]["complete_fits"]+=int(x.get("status")=="COMPLETE_BUDGET_LIMITED")
    for path in sorted((run/"training"/"ranknet").glob("rep*/receipt.json")):
        x=read(path);result["ranknet"]["elapsed_s"]+=float(x.get("elapsed_s",0))
        result["ranknet"]["complete_fits"]+=int(x.get("status")=="ok")
    return result


def _verified_analysis(run, analysis):
    missions=run/"missions.csv"
    if not analysis.get("confirmatory") or analysis.get("actual_rows")!=2160 or not missions.exists():return False
    if analysis.get("source_sha256")!=sha(missions) or len(table(missions))!=2160:return False
    checks=analysis.get("output_hashes",{})
    if not checks:return False
    return all((run/"analysis"/name).is_file() and sha(run/"analysis"/name)==checksum for name,checksum in checks.items())


def write_reports(run_dir, *, finalize=False):
    run=Path(run_dir).resolve()
    seal=run/"artifact_manifest.json"
    if seal.exists():
        existing=read(seal)
        for relative,checksum in existing["files"].items():
            if sha(run/relative)!=checksum:raise ValueError("Sealed study artifact changed: "+relative)
        return dict(status="CURRENTLY_VERIFIED_PASS",sealed_files=len(existing["files"]))
    analysis=read(run/"analysis"/"status.json") if (run/"analysis"/"status.json").exists() else {}
    confirmatory=_verified_analysis(run,analysis)
    if finalize:
        from .lifecycle import verify_lock
        verify_lock(run)
        if not confirmatory or analysis.get("actual_rows")!=2160 or analysis.get("timing_status")!="CURRENTLY_VERIFIED_PASS":
            raise ValueError("Final reports require the verified complete extended evaluation and raw timings")
    counts=training_counts(run)
    means={x["method"]:x for x in table(run/"analysis"/"means.csv") if x.get("coverage")=="macro"}
    pairs={x["comparator"]:x for x in table(run/"analysis"/"paired.csv") if x.get("coverage")=="macro" and x.get("reference")=="ltr_v1"}
    timings={x["method"]:x for x in table(run/"analysis"/"timing_summary.csv") if x.get("coverage")=="pooled"}
    missions=table(run/"missions.csv")
    valid=[x for x in missions if x.get("status")=="ok"]
    smoke_steps=sum(int(read(p).get("steps",0)) for p in run.glob("smoke_training/*/progress.json"))
    summary=[]
    for method in METHODS:
        mean=means.get(method,{}) if confirmatory else {}
        pair=pairs.get(method,{}) if confirmatory else {}
        timing=timings.get(method,{}) if confirmatory else {}
        actual=[x for x in valid if x["method"]==method]
        energy=float(np.mean([float(x["energy_j"]) for x in actual])) if actual else None
        row=dict(method=method,label=LABELS[method],evaluation_missions=len(actual),mean_gbit=number(mean.get("mean_gbit")),
                 v1_minus_method_gbit=number(pair.get("delta_gbit")),difference_ci_lo=number(pair.get("ci_lo")),
                 difference_ci_hi=number(pair.get("ci_hi")),energy_j=energy,p99_ms=number(timing.get("p99_ms")),
                 miss_1000ms=number(timing.get("miss_rate_1000ms")),training_steps=counts[method]["steps"],
                 active_training_s=counts[method]["elapsed_s"],complete_fits=counts[method]["complete_fits"],
                 status="LOCKED_EVALUATION" if confirmatory else "EVALUATION_NOT_RUN_OR_INCOMPLETE")
        for field in ("mean_ms","median_ms","p95_ms","max_ms","miss_rate_10ms","miss_rate_50ms","miss_rate_100ms","miss_rate_500ms"):
            row[field]=number(timing.get(field))
        row["offline_cost_scope"]="Actual new-study active training only; historical frozen-V1 teacher/fit cost unavailable"
        summary.append(row)
    csv_write(run/"report_method_summary.csv",summary)
    total=sum(x["steps"] for x in counts.values())
    failures=list((run/"failures").glob("*.json"))
    text=["# Báo cáo benchmark extended", "", f"Trạng thái: {'đủ panel đánh giá đã khóa' if confirmatory else 'đang phát triển; chưa có kết luận đánh giá độc lập'}. Use case: PE-limited finite-size key estimates; không phải chứng minh an toàn composable.", "",
          f"Ngân sách dự kiến: 17.000.000 bước RL, 2.160 mission đánh giá. Đã ghi {total:,} bước pilot/final; {smoke_steps:,} bước smoke riêng. Có {len(valid)} mission đánh giá thành công và {len(failures)} receipt lỗi/tạm dừng trong ledger.","",
          "Smoke dùng horizon chẩn đoán64, tách hoàn toàn khỏi mission đầy đủ và số liệu khoa học. Các fit hết ngân sách không tự chứng minh hội tụ. Không diễn giải fit chưa đủ ngân sách thành thuật toán có chất lượng kém.","",
          "| Method | Gbit/mission | V1 trừ method | 95% CI cho hiệu | Energy (J) | P99 (ms) | Miss1s | Train steps | Active train (s) |",
          "|---|---:|---:|---|---:|---:|---:|---:|---:|"]
    for x in summary:
        ci="NA" if x["difference_ci_lo"] is None else f"[{fmt(x['difference_ci_lo'])}, {fmt(x['difference_ci_hi'])}]"
        text.append(f"|{x['label']}|{fmt(x['mean_gbit'])}|{fmt(x['v1_minus_method_gbit'])}|{ci}|{fmt(x['energy_j'])}|{fmt(x['p99_ms'])}|{fmt(x['miss_1000ms'])}|{x['training_steps']}|{fmt(x['active_training_s'])}|")
    if confirmatory:
        available=[x for x in summary if x["mean_gbit"] is not None]
        best=max(available,key=lambda x:x["mean_gbit"])
        speed=min([x for x in available if x["p99_ms"] is not None],key=lambda x:x["p99_ms"])
        efficient=max([x for x in available if x["energy_j"] and x["energy_j"]>0],key=lambda x:x["mean_gbit"]*1e9/x["energy_j"])
        text.extend(["",f"Trong panel đã đo: mean yield cao nhất {best['label']}; P99 thấp nhất {speed['label']}; tỷ số mean key/mean energy cao nhất {efficient['label']}. Đây là mô tả mẫu, có điều kiện trên các checkpoint đã khóa."])
        losses=[x["label"] for x in summary if x["v1_minus_method_gbit"] is not None and x["v1_minus_method_gbit"]<0]
        text.append("Các mean yield mà V1 thấp hơn: "+(", ".join(losses) or "không có trong panel này")+". Kiểm định và CI theo root nằm trong analysis/paired.csv; không suy ra tương đương từ p lớn.")
    else:
        text.extend(["","Chưa đủ cơ sở để chọn thuật toán mạnh nhất, nhanh nhất, Pareto tốt nhất hoặc khẳng định V1 thắng/thua. Không đưa số liệu regression công khai vào bảng đánh giá mới."])
    text.extend(["", "R-DQN: NOT_RUN_PAPER_SPECIFIC_MECHANISMS_UNVERIFIED. Không thay DQN/D3QN rồi đổi nhãn.","",
                 "Frozen V1 giữ nguyên checkpoint21e57d37...f0467,32features,26 active prediction rounds và gate gốc. Kết quả nhỏ/lớn, số0 và lỗi được giữ riêng; không bỏ đối thủ vì thắng V1.","",
                 "Giới hạn: mô hình mây/forecast lý tưởng hóa, thiếu chứng nhận nguồnC,w và confidence coverage/composable security, số symbol kỳ vọng phân số, một checkpoint V1, ba initialization mỗi learner, compute địa phương không phải hard real-time/onboard. Static reference validation trong native adapters nằm trong thời gian policy đã đo.","",
                 "Offline cost trong bảng chỉ tính các fit thực sự chạy ở nghiên cứu mới; chi phí lịch sử sinh teacher labels/huấn luyện frozen V1 chưa có số đo đầy đủ, được ghi unavailable.","",
                 "Stage4 và held-out lịch sử: NOT_RUN. Stage2 nghiên cứu khoa học chờ benchmark này hoàn tất; không thay thế Proposed tự động.","",
                 "Resume: `.\\.venv\\Scripts\\python.exe -B -m hap_benchmark.cli resume --run runs/"+run.name+"`."])
    (run/"technical_report_vi.md").write_text("\n".join(text)+"\n",encoding="utf-8")
    tex=["% Generated exclusively from verified local artifacts.",r"\paragraph{Experimental scope.}",
         "We evaluate PE-limited finite-size key estimates, without claiming composable security. The extended design contains 17 million RL interactions and 2,160 paired evaluation missions."]
    if confirmatory:
        tex.extend([r"\begin{tabular}{lrr}",r"Method & Gbit/mission & P99 (ms) \\",r"\hline"])
        for x in summary:tex.append(x["label"]+" & "+fmt(x["mean_gbit"])+" & "+fmt(x["p99_ms"])+r" \\")
        tex.append(r"\end{tabular}")
        tex.append("Inference is conditional on the frozen checkpoint panel; uncertainty is resampled by weather root, retaining all four coverage conditions.")
    else:
        tex.append("The study is incomplete. No independent evaluation superiority, significance, or Pareto claim is available yet.")
    (run/"numerical_results.tex").write_text("\n".join(tex)+"\n",encoding="utf-8")
    (run/"reproducibility_report.md").write_text("# Reproducibility\n\nFrozen source is installed from the hash-verified vendored wheel. The original and release repositories remain read-only. Native92 tests, rank/PE fixtures and two complete representative missions are recorded under audit/. Native calibration reproduces all3001 frames at four coverages. New smoke/train/dev/evaluation roots are separated; new evaluation is denied before protocol lock.\n\nCheckpoints retain optimizer, replay, unfinished returns/rollouts, environments and RNG. Last-budget checkpoints and every initialization are retained. Failure receipts and raw traces must accompany partial results. Current interaction counts are in report_method_summary.csv; planned counts are not measured results.\n",encoding="utf-8")
    checklist=["# Publication checklist","",f"- [{'x' if confirmatory else ' '}] Complete hash-verified2160-mission evaluation.",
               f"- [{'x' if confirmatory else ' '}] Root-paired analysis and raw pooled latency verified.",
               "- [x] Frozen V1 and original Stage4/held-out scope preserved.","- [ ] Author review of scientific claims, model limitations and figures.",
               "- [ ] Separate Stage2 validation completed.","- [ ] Rights, citation and license decision by authors; no public distribution authorized."]
    (run/"publication_checklist.md").write_text("\n".join(checklist)+"\n",encoding="utf-8")
    result=dict(status="CURRENTLY_VERIFIED_PASS" if confirmatory else "PARTIAL",main_rl_steps=total,planned_rl_steps=17000000,
                smoke_steps=smoke_steps,evaluation_missions=len(valid),planned_evaluation_missions=2160,confirmatory=confirmatory,
                generated_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()))
    atomic_json(run/"report_status.json",result)
    if finalize:
        excluded={"artifact_manifest.json","progress.json","worker.lock","stage2_ready.json"}
        files={p.relative_to(run).as_posix():sha(p) for p in sorted(run.rglob("*")) if p.is_file()
               and p.name not in excluded and not p.name.endswith((".tmp",".partial",".lock"))
               and "controller" not in p.relative_to(run).parts and "__pycache__" not in p.parts}
        atomic_json(seal,dict(status="CURRENTLY_VERIFIED_PASS",files=files,count=len(files)),immutable=True)
    return result
