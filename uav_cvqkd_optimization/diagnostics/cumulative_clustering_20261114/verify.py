"""Independent saved-data accounting checks; no QKD kernels or experiments run."""
from pathlib import Path
import csv
import hashlib
import json
import math
from collections import defaultdict
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
OUT=HERE/'output/complete'


def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def records(name):
    with (OUT/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))


def main():
    manifest=read(OUT/'output_manifest.json')
    assert set(manifest)=={str(p.relative_to(OUT)).replace('\\','/') for p in OUT.rglob('*') if p.is_file() and p.name!='output_manifest.json'}
    for name,h in manifest.items():assert sha(OUT/name)==h,name
    inputs=read(OUT/'input_manifest.json');resolved={}
    for name,h in inputs['files'].items():
        p=Path(name)
        if sha(p)!=h and p.name=='plots.py':p=HERE/'execution_history/plots_before_zero_axis_fix.py'
        assert sha(p)==h,name;resolved[name]=str(p)
    render=read(OUT/'render_revision_manifest.json')
    assert sha(HERE/'plots.py')==render['current_plot_source_sha256']
    for name,h in render['numerical_inputs'].items():assert sha(OUT/name)==h
    old=HERE/'output'
    for name in ('finite_size_comparison.csv','best_cluster_counts.csv','per_slot_channels.csv','cluster_statistics_base.csv'):
        assert (old/name).read_bytes()==(OUT/name).read_bytes(),name
    protected=read(HERE/'protected_before.json')
    assert all(Path(name).is_file() and sha(name)==h for name,h in protected.items())
    source=read(old/'input_archive/fixed_source_row.json');payload=old/'input_archive/fixed_source_payload.json'
    assert sha(payload)==source['source_sha256']
    digests=json.loads(source['input_digests_json'])
    with np.load(old/'input_archive/authenticated_source_vectors.npz',allow_pickle=False) as data:
        assert hashlib.sha256(data['p'].tobytes()).hexdigest()==digests['pmf_sha256']
        assert hashlib.sha256(data['alpha'].tobytes()).hexdigest()==digests['amplitude_sha256']
    config=read(HERE/'config.json');VA=source['VA'];eps_total=config['epsilon_proxy_total']
    slots=records('per_slot_channels.csv');slotmap={}
    for r in slots:
        case=(r['trajectory'],r['scenario'],r['cutoff_db']);k=int(r['k'])
        assert (case,k) not in slotmap;slotmap[case,k]=r
        A=float(r['cloud_attenuation_db']);tau=float(r['cloud_tau_physical'])
        assert np.isclose(tau,10**(-A/10),rtol=1e-15,atol=0) and tau>0
        assert float(r['frame_time_s'])==k-1 and float(r['interval_end_s'])==k
        emitted,retained,rejected,pe,n=(float(r[x]) for x in ('emitted','retained_before_PE','rejected','PE_disclosed','eligible_key'))
        assert emitted==retained+rejected and retained==pe+n
        expected=r['scenario']=='A' or r['cutoff_db']=='' or A<float(r['cutoff_db'])
        assert (r['retained']=='True')==expected
        assert r['eta_instantaneous']==''
    members=defaultdict(list);seen=set()
    physical_keys=('trajectory','scenario','cutoff_db','method','requested_J','K')
    assignments=records('cluster_assignments.csv')
    for a in assignments:
        key=tuple(a[k] for k in physical_keys);slot=int(a['k']);cluster=int(a['cluster'])
        assert (key,slot) not in seen;seen.add((key,slot));assert slot<=int(a['K'])
        case=(a['trajectory'],a['scenario'],a['cutoff_db']);assert slotmap[case,slot]['retained']=='True'
        members[key,cluster].append(slot)
    strategy_keys=physical_keys+('setting',)
    statistics=records('cluster_statistics.csv');grouped=defaultdict(list);moment_checked=set()
    rates={(float(r['T_f']).hex(),float(r['N_out']).hex()):r for r in read(old/'native_rate_cache.json')}
    for r in statistics:
        key=tuple(r[k] for k in strategy_keys);grouped[key].append(r)
        physical=key[:len(physical_keys)];j=int(r['cluster']);indices=members[physical,j]
        assert len(indices)==int(r['retained_slots'])
        n=float(r['valid_signals']);epsilon=float(r['epsilon_proxy']);keybits=float(r['key_bits'])
        n0=float(r['fs'])*(1-float(r['PE_fraction']))
        assert n==len(indices)*n0
        if n==0:
            assert keybits==0 and epsilon==0 and r['R_raw']=='';continue
        rate=float(r['R_raw']);penalty=7*math.sqrt(n*math.log2(2/epsilon))
        assert np.isclose(float(r['penalty_bits']),penalty,rtol=1e-12,atol=1e-6)
        assert np.isclose(keybits,max(0,n*rate-penalty),rtol=1e-12,atol=1e-6)
        T,N=float(r['T_f']),float(r['N_out']);cache=rates[T.hex(),N.hex()]
        assert cache['R_raw']==rate
        assert np.isclose(rate,.95*cache['I_AB']-cache['chi_BE'],rtol=0,atol=1e-15)
        assert cache['MI_refinement']<=2e-10 and cache['Holevo_precision']<=2e-11
        if (physical,j) not in moment_checked:
            moment_checked.add((physical,j));case=(r['trajectory'],r['scenario'],r['cutoff_db'])
            values=[slotmap[case,k] for k in indices]
            m1=float(np.mean([float(v['eta_slot_conditional_mean']) for v in values]))
            mh=float(np.mean([float(v['sqrt_eta_conditional_mean']) for v in values]))
            assert np.isclose(T,mh*mh,rtol=1e-12,atol=1e-15)
            assert np.isclose(float(r['fading_variance']),m1-mh*mh,rtol=1e-12,atol=1e-15)
            assert np.isclose(float(r['fading_variance']),float(r['within_slot_variance'])+float(r['between_slot_variance']),rtol=1e-12,atol=1e-15)
        expected_N=float(r['fading_variance'])*VA+.0136*float(r['mean_eta'])+.005*float(r['mean_M0'])
        assert np.isclose(N,expected_N,rtol=1e-13,atol=1e-15)
    summary=records('finite_size_comparison.csv');invariant={}
    for row in summary:
        key=tuple(row[k] for k in strategy_keys);rs=grouped[key]
        for name,column in [('valid_signals','valid_signals'),('key_bits','key_bits'),('sum_penalty_bits','penalty_bits')]:
            assert np.isclose(float(row[name]),sum(float(r[column]) for r in rs),rtol=1e-12,atol=1e-6)
        n_total=float(row['valid_signals']);active=sum(float(r['valid_signals'])>0 for r in rs)
        for r in rs:
            n=float(r['valid_signals']);expected=0 if n==0 else (eps_total*n/n_total if row['epsilon_allocation']=='proportional' else eps_total/active)
            assert np.isclose(float(r['epsilon_proxy']),expected,rtol=1e-13,atol=1e-25)
        assert np.isclose(sum(float(r['epsilon_proxy']) for r in rs),eps_total if n_total else 0,rtol=1e-13,atol=1e-25)
        assert float(row['duration_s'])==float(row['K']) and np.isclose(float(row['key_rate_bits_s']),float(row['key_bits'])/float(row['duration_s']))
        fixed=(row['trajectory'],row['scenario'],row['cutoff_db'],row['setting'])
        if fixed in invariant:assert invariant[fixed]==n_total
        invariant[fixed]=n_total
    assert len(grouped)==len(summary)==2304
    figures={}
    for p in (OUT/'figures').glob('*.png'):
        im=Image.open(p);assert all(abs(v-600)<.01 for v in im.info['dpi']);assert p.with_suffix('.pdf').read_bytes().startswith(b'%PDF-')
        figures[p.stem]=dict(pixels=list(im.size),dpi=list(im.info['dpi']))
    assert len(figures)==6
    result=dict(status='CURRENTLY_VERIFIED_PASS',scope='Illustrative numerical surrogate only',summary_configurations=len(summary),
        all_setting_cluster_records=len(statistics),K_specific_assignments=len(assignments),per_slot_records=len(slots),
        native_rates_checked=len(rates),independently_checked_physical_clusters=len(moment_checked),
        exact_original_numerical_CSVs_preserved=4,protected_existing_files=len(protected),changed_existing_files=[],
        output_hashes=len(manifest),input_hashes=len(inputs['files']),input_source_resolution=resolved,figures=figures,
        signal_epsilon_accounting='PASS',native_group_noise_variance='PASS',total_n_invariant_across_J=True,
        paper_admissible=False,security_valid=False,original_models_or_optimizers_modified=False)
    (HERE/'artifact_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('figures','input_source_resolution')},indent=2))


if __name__=='__main__':main()
