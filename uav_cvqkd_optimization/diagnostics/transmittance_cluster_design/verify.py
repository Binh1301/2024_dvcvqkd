"""Independent Phase1 saved-data audit; no native/QKD/model simulation calls."""
from pathlib import Path
import csv
import hashlib
import json
import math
from collections import defaultdict
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent


def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def records(name):
    with (HERE/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))


def main():
    inputs=read('input_manifest.json')
    for name,h in inputs['files'].items():assert sha(name)==h,name
    protected=read('protected_before.json');assert all(sha(name)==h for name,h in protected.items())
    p=records('package_transmittance.csv');by_id={r['package_id']:r for r in p};assert len(by_id)==len(p)==9000
    for r in p:
        assert r['eta_instantaneous']==r['T_hat']==r['estimation_sd']==''
        assert float(r['package_end_s'])-float(r['package_start_s'])==1
        assert float(r['T_eff_slot_proxy'])>0
        assert np.isclose(float(r['T_eff_slot_proxy']),float(r['mean_sqrt_eta_slot'])**2,rtol=0,atol=1e-16)
        e,pe,n,rej=(float(r[k]) for k in ('emitted_signals','PE_signals','eligible_key_signals','rejected_signals'))
        assert e==pe+n+rej and min(e,pe,n,rej)>=0
        assert (n>0)==(r['accepted']=='True')
    def selected(path,case,subset):
        a=[r for r in p if r['trajectory']==path and r['case']==case]
        if subset=='accepted':a=[r for r in a if r['accepted']=='True']
        if subset=='rejected':a=[r for r in a if r['accepted']!='True']
        return a
    stats=records('transmittance_statistics.csv')
    for r in stats:
        if r['trajectory']=='STATIC_GRID_INVENTORY':
            assert r['package_count']==r['eligible_key_signals']=='' and r['native_grid_nodes']=='2601';continue
        data=selected(r['trajectory'],r['case'],r['subset']);a=np.array([float(v[r['quantity']]) for v in data])
        w=np.ones(len(data)) if r['weight_basis']=='package_uniform' else np.array([float(v[r['weight_basis']]) for v in data])
        assert len(data)==int(r['record_count']) and np.isclose(float(r['weight_sum']),w.sum())
        if w.sum()==0:assert r['Tmin']==r['Tmax']==r['mean']=='';continue
        positive=w>0;x=a[positive];wp=w[positive]/w.sum();mean=float(wp@x)
        assert float(r['Tmin'])==x.min() and float(r['Tmax'])==x.max()
        assert np.isclose(float(r['mean']),mean,rtol=1e-13,atol=1e-16)
        assert np.isclose(float(r['standard_deviation']),math.sqrt(float(wp@((x-mean)**2))),rtol=1e-10,atol=1e-15)
        assert np.isclose(float(r['relative_range_percent_Tmax']),100*(x.max()-x.min())/x.max())
        order=np.argsort(x);xs=x[order];cdf=np.cumsum(w[positive][order])/w.sum()
        for percentile in (1,5,25,50,75,95,99):
            expected=xs[min(np.searchsorted(cdf,percentile/100,side='left'),len(xs)-1)]
            assert float(r['P'+str(percentile)])==expected,(r['trajectory'],r['case'],r['subset'],percentile)
    keys=('trajectory','case','subset','method','requested_J')
    boundaries=records('cluster_boundaries.csv');bins={(tuple(r[k] for k in keys),int(r['cluster_id'])):r for r in boundaries}
    members=defaultdict(list);seen=set();assignments=records('cluster_assignments.csv')
    for a in assignments:
        key=tuple(a[k] for k in keys);identifier=a['package_id'];j=int(a['cluster_id'])
        assert (key,identifier) not in seen;seen.add((key,identifier));members[key,j].append(by_id[identifier])
        b=bins[key,j];value=float(a['radial_m'] if b['boundary_axis']=='radial_m' else a['tag_proxy'])
        lo,hi=float(b['boundary_lower']),float(b['boundary_upper'])
        assert lo<=value and (value<=hi if b['right_endpoint_included']=='True' else value<hi)
    for (key,j),b in bins.items():
        data=members[key,j];assert len(data)==int(b['package_count'])
        assert sum(float(r['eligible_key_signals']) for r in data)==float(b['valid_signals'])
        if not data:assert b['Tmin']==b['implied_variance_sqrt_eta']=='';continue
        w=np.array([float(r[b['quality_weight_basis']]) for r in data]);w=w/w.sum()
        m1=np.array([float(r['mean_eta_slot_proxy']) for r in data]);mh=np.array([float(r['mean_sqrt_eta_slot']) for r in data])
        variance=float(w@m1-(w@mh)**2)
        assert np.isclose(float(b['implied_variance_sqrt_eta']),variance,rtol=1e-12,atol=1e-15)
    comparison=records('cluster_comparison.csv');assert len(comparison)==156
    for r in comparison:
        key=tuple(r[k] for k in keys);bs=[b for (k,j),b in bins.items() if k==key]
        assert len(bs)==int(r['effective_bins'])<=int(r['requested_J'])
        assert sum(int(b['package_count']) for b in bs)==int(r['package_count'])
        assert sum(float(b['valid_signals']) for b in bs)==float(r['valid_signals'])
    hist=records('transmittance_histogram.csv');hist_groups=defaultdict(list)
    for r in hist:
        key=(r['trajectory'],r['case'],r['subset']);hist_groups[key].append(r)
        assert float(r['emitted_signals'])==sum(float(r[k]) for k in ('PE_signals','eligible_key_signals','rejected_signals'))
    for (path,case,subset),rows in hist_groups.items():assert sum(int(r['packages']) for r in rows)==len(selected(path,case,subset))
    static=records('static_grid_J3_boundaries.csv');assert len(static)==3
    assert sum(int(r['native_grid_nodes']) for r in static)==2601 and all(r['package_count']==r['valid_signals']=='' for r in static)
    figures={}
    for path in (HERE/'figures').glob('*.png'):
        image=Image.open(path);assert all(abs(v-600)<.01 for v in image.info['dpi'])
        assert path.with_suffix('.pdf').read_bytes().startswith(b'%PDF-')
        figures[path.stem]=dict(pixels=list(image.size),dpi=list(image.info['dpi']))
    assert len(figures)==5
    forbidden={'R_raw','key_bits','T_f_cluster','xi_f','ell_j'}
    assert not forbidden.intersection(boundaries[0])
    result=dict(status='CURRENTLY_VERIFIED_PASS',phase='PHASE1_ONLY',coarse_records=len(p),statistics_rows=len(stats),
        cluster_configurations=len(comparison),cluster_boundary_rows=len(boundaries),unique_interval_assignments=len(assignments),
        input_hashes=len(inputs['files']),protected_old_files=len(protected),changed_old_files=[],static_grid_nodes=2601,
        no_measured_T_hat_or_instantaneous_eta=True,all_signal_counts_conserved=True,all_bin_memberships_valid=True,
        figures=figures,native_QKD_SKR_Holevo_calls=0,new_cloud_frames=0,finite_size_or_key_calculations=0,
        paper_ready=False,validated_optical_package_coherence=False)
    (HERE/'artifact_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='figures'},indent=2))


if __name__=='__main__':main()
