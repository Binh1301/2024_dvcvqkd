"""Complete exports after the first renderer failure, using native cache ONLY."""
from pathlib import Path
import time
import numpy as np
import run as d
from plots import make_figures


def main():
    start=time.perf_counter();root=d.HERE/'output';out=root/'complete'
    if out.exists():raise FileExistsError('Never overwrite completed diagnostic exports')
    inputs=d.load_inputs();native=d.Native(inputs);cache=d.read(root/'native_rate_cache.json')
    native.cache={(float(r['T_f']).hex(),float(r['N_out']).hex()):r for r in cache};native.cache_only=True
    checks=native.clear_preflight(inputs)
    # Bind the actual first executed source even though the current producer fixes exports.
    initial=d.read(root/'input_manifest.json')
    if d.sha(d.HERE/'execution_history/initial_run.py')!=initial['files'][str((d.HERE/'run.py').resolve())]:
        raise ValueError('Initial executed source snapshot mismatch')
    out.mkdir();summary,clusters,slots=d.compute(inputs,native,out)
    for name in ('finite_size_comparison.csv','best_cluster_counts.csv','per_slot_channels.csv','cluster_statistics_base.csv'):
        if (root/name).read_bytes()!=(out/name).read_bytes():raise ValueError('Export repair changed a prior numerical result: '+name)
    if native.calls!=0:raise ValueError('Cache-only completion unexpectedly ran a native kernel')
    paths=inputs['paths']+native.source_paths+[d.HERE/'run.py',d.HERE/'plots.py',Path(__file__),d.HERE/'config.json',
        root/'native_rate_cache.json',root/'input_manifest.json',d.HERE/'execution_history/initial_run.py',d.HERE/'execution_history/initial_plots.py']
    d.write(out/'input_manifest.json',dict(files={str(p.resolve()):d.sha(p) for p in dict.fromkeys(paths)},
        config=inputs['config'],native_definitions=native.wiring.EXECUTED,cached_rates_reused=len(cache),fresh_native_calls_on_resume=0,
        exact_initial_numerical_CSVs_preserved=True,clear_preflight_from_cached_native_values=checks))
    make_figures(out,summary,clusters,slots)
    status=dict(status='ILLUSTRATIVE_NUMERICAL_DIAGNOSTIC_COMPLETE' if all(r['key_bits'] is not None for r in summary) else 'PARTIAL_NATIVE_FAILURE',
        authoritative_results='output/complete',summary_rows=len(summary),all_settings_cluster_rows=len(clusters),slot_rows=len(slots),
        original_unique_native_evaluations=len(cache),native_failures=sum(r['key_bits'] is None for r in summary),
        fresh_native_evaluations_on_resume=0,native_cache_hits_on_resume=native.hits,resume_wall_s=time.perf_counter()-start,
        initial_compute_wall_s=None,initial_compute_wall_status='NOT_RECORDED_BEFORE_RENDER_FAILURE',
        paper_admissible=False,security_valid=False,source_evidence_promoted=False,cloud_regenerated=False,
        original_optimizer_outputs_used=False,current_055_target='NOT_ANALYZED',
        instantaneous_eta='UNAVAILABLE; tag is oracle conditional slot mean, not package-estimated CSI',
        literature_composable_bound='NOT_COMPUTED; existing7sqrt(nlog)performance proxy only')
    d.write(out/'status.json',status)
    d.write(out/'output_manifest.json',{str(p.relative_to(out)).replace('\\','/'):d.sha(p) for p in out.rglob('*') if p.is_file() and p.name!='output_manifest.json'})
    d.write(root/'status.json',status)
    d.write(d.HERE/'execution_history/render_error.json',dict(first_execution='Numerical stage completed, renderer failed before status/seal',
        failure='Matplotlib mathtext expected braced sqrt argument: \\sqrt\\eta',native_results_preserved=True,
        repaired='Math labels fixed with regression test; all-setting cluster/assignment audit gap repaired',
        authoritative_results='output/complete',initial_source_archive='execution_history/initial_run.py'))
    print(status)


if __name__=='__main__':main()
