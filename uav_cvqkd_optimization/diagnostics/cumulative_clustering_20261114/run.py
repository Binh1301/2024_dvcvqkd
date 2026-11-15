"""Independent illustrative cloud clustering; preserved homodyne/DM numeric kernels."""
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import time
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PAPER=ROOT/'paper_uav_hap_cvqkd'
SPATIAL=HERE.parent/'spatial_channel_20261114'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,data):Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


spatial=module(SPATIAL/'run.py','preserved_spatial_binning')
assign_bins=spatial.assign_bins


def load_config():return read(HERE/'config.json')


def load_inputs():
    c=load_config();source=SPATIAL/'output';manifest=read(source/'output_manifest.json')
    for name,h in manifest.items():
        if sha(source/name)!=h:raise ValueError('Previous spatial diagnostic input changed: '+name)
    meta=read(source/'source_archive/target_effective_protocol.json')
    if (meta['physical']['Dr_m'],meta['xi_ch'],meta['xi_det'])!=(.3,c['channel_noise_SNU'],c['detector_noise_SNU']):raise ValueError('Receiver/noise lineage mismatch')
    with (source/'grid_positions.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    grids={name:np.array([float(r[name]) for r in rows]).reshape(51,51) for name in
           ('mean_eta','mean_sqrt_eta','M0','R_asy_catalog')}
    groups=read(source/'source_archive/geometry_contexts_and_winners.json')
    cloud=PAPER/'results/ibrahim_continuous_attenuation_20261112';binary=PAPER/'results/ibrahim_binary_qkd_20261112'
    binary_meta=read(binary/'metadata.json');cloud_meta=read(cloud/'metadata.json')
    paths=[source/'output_manifest.json',source/'grid_positions.csv',source/'source_archive/geometry_contexts_and_winners.json',
           source/'source_archive/target_effective_protocol.json',cloud/'metadata.json',binary/'metadata.json']
    for name,h in binary_meta['inputs'].items():
        path=PAPER/name
        if sha(path)!=h:raise ValueError('Saved cloud input seal mismatch')
        paths.append(path)
    def array(path,key):
        with np.load(path,allow_pickle=False) as z:return z[key].copy()
    A=array(cloud/'cloud_attenuation_db.npz','attenuation_db');tau=array(cloud/'cloud_transmittance.npz','transmittance')
    clwc=array(cloud/'cloud_clwc.npz','clwc_g_m3');b=array(binary/'diagnostic_binary_blockage.npz','binary_blockage')
    with np.load(cloud/'cloud_attenuation_db.npz',allow_pickle=False) as z:
        times=z['time_s'].copy();x=z['x_m'].copy();y=z['y_m'].copy()
    if A.shape!=(1000,50,50) or not np.array_equal(times,np.arange(1000.)) or not np.array_equal(x,20+40*np.arange(50)) or not np.array_equal(x,y):raise ValueError('Saved cloud axes/time geometry mismatch')
    np.testing.assert_array_equal(tau,10**(-A/10));np.testing.assert_array_equal(b,A>=c['base_cutoff_db'])
    if not np.all(tau>0) or not np.isfinite([A,tau,clwc]).all():raise ValueError('Physical cloud data invalid')
    if cloud_meta['source_parameters']['seed']!=c['source_seed'] or cloud_meta['wavelength_nm']!=meta['physical']['wavelength_m']*1e9:raise ValueError('Cloud realization/wavelength mismatch')
    return dict(config=c,clear_meta=meta,grids=grids,groups=groups,A=A,tau=tau,clwc=clwc,binary=b,
                times=times,cloud_meta=cloud_meta,binary_meta=binary_meta,paths=list(dict.fromkeys(paths)))


def path_positions(name,times,c):
    phase=2*np.pi*np.asarray(times)/c['path_period_s'];initial=np.asarray(c['path_initial_m'])
    if name=='illustrative_stationary':return np.tile(initial,(len(times),1))
    if name=='illustrative_horizontal':return np.c_[initial[0]+c['horizontal_amplitude_m']*np.sin(phase),np.full(len(times),initial[1])]
    if name=='illustrative_circle':
        r=c['circle_radius_m'];return np.c_[initial[0]+r*np.sin(phase),initial[1]+r-r*np.cos(phase)]
    raise ValueError('Unknown illustrative path')


def sample_indices(q):
    q=np.asarray(q,float)
    if q.ndim!=2 or q.shape[1]!=2 or not np.isfinite(q).all() or np.any((q<0)|(q>2000)):raise ValueError('Path outside operating area')
    clear=np.floor(q/40+.5).astype(int);cloud=np.minimum(np.floor(q/40).astype(int),49)
    return clear,cloud


def slot_moments(m1,mh,M0,tau,xi_ch,xi_det):
    a=np.asarray(tau)*np.asarray(m1);h=np.sqrt(tau)*np.asarray(mh)
    return a,h,xi_ch*a+xi_det*np.asarray(M0)


def retained_mask(scenario,A,cutoff):
    if scenario=='A':return np.ones(np.shape(A),bool)
    if scenario not in ('B','C'):raise ValueError('Unknown scenario')
    return np.ones(np.shape(A),bool) if cutoff is None else np.asarray(A)<cutoff


def signal_counts(z,fs,dt,PE):
    if not np.isfinite([fs,dt,PE]).all() or fs<=0 or dt<=0 or not 0<PE<1:raise ValueError('Invalid illustrative signal settings')
    emitted=np.full(len(z),fs*dt);retained=emitted*np.asarray(z)
    return dict(emitted=emitted,rejected=emitted-retained,retained_before_PE=retained,
                PE_disclosed=retained*PE,eligible_key=retained*(1-PE))


def aggregate_moments(m1,mh,M0,weights,VA,xi_ch,xi_det):
    weights=np.asarray(weights,float)
    if np.any(weights<0) or not np.isfinite(weights).all():raise ValueError('Invalid eligible signal weights')
    if weights.sum()==0:return None
    a,h,m=np.asarray(m1,float),np.asarray(mh,float),np.asarray(M0,float)
    if any(x.shape!=weights.shape for x in (a,h,m)) or not np.isfinite([a,h,m]).all():raise ValueError('Invalid stored moments')
    w=weights/weights.sum();avg=lambda x:float(np.sum(w*x))
    mean_a,mean_h,mean_M0=avg(a),avg(h),avg(m);T=mean_h**2
    variance=mean_a-T;within=avg(a-h*h);between=avg((h-mean_h)**2)
    if not 0<T<=mean_a<=1 or variance<0:raise ValueError('Invalid group moment ordering; no repair')
    noise=variance*VA+xi_ch*mean_a+xi_det*mean_M0
    if not np.isclose(variance,within+between,rtol=1e-12,atol=2e-16):raise ValueError('Variance decomposition failed')
    return dict(mean_eta=mean_a,mean_sqrt_eta=mean_h,mean_M0=mean_M0,T_f=T,fading_variance=variance,
        within_slot_variance=within,between_slot_variance=between,N_out=noise,xi_f=noise/T,
        mean_eta_xi_eta=xi_ch*mean_a+xi_det*mean_M0)


def allocate_epsilon(counts,total,policy):
    counts=np.asarray(counts,float);active=counts>0
    if np.any(counts<0) or not 0<total<1:raise ValueError('Invalid proxy budget')
    out=np.zeros_like(counts)
    if active.any():
        if policy=='proportional':out=total*counts/counts.sum()
        elif policy=='equal_nonempty':out[active]=total/active.sum()
        else:raise ValueError('Unknown epsilon allocation')
    return out


class Native:
    """Call only the unchanged existing pure Eq14/homodyne primitives."""
    def __init__(self,inputs):
        self.wiring=module(PAPER/'src/eq14_cloud_diagnostic.py','preserved_eq14_wiring')
        _,self.h,self.model=self.wiring.primitives();c=inputs['config'];ref=c['source_git_commit']
        pool_path='paper_uav_hap_cvqkd/results/skr_vs_zenith_eq14_v43_phaseB_61angle_diagnostic_20261024/source_pool.csv'
        pool=subprocess.check_output(['git','show',ref+':'+pool_path],cwd=ROOT)
        row=next(r for r in csv.DictReader(pool.decode('utf-8-sig').splitlines()) if r['ensemble_hash']==c['fixed_ensemble_hash'])
        payload_path='paper_uav_hap_cvqkd/'+row['source_path']
        raw=subprocess.check_output(['git','show',ref+':'+payload_path],cwd=ROOT)
        self.payload,self.recovery=spatial.exact_bytes(raw,row['source_sha256']);payload=json.loads(self.payload)
        VA=float.fromhex(row['VA_hex']);C=float.fromhex(row['C_hex']);w=float.fromhex(row['w_hex'])
        if (payload['C'],payload['w'],payload['V_A_hex'],payload['ensemble_hash'])!=(C,w,row['VA_hex'],row['ensemble_hash']):raise ValueError('Authenticated source scalar mismatch')
        dig=json.loads(row['input_digests_json']);path=PAPER/'results/skr_vs_zenith_angle_20261019/verified_ensembles.npz'
        with np.load(path,allow_pickle=False) as data:
            p=next(data[k].copy() for k in data.files if k.endswith('_p') and hashlib.sha256(data[k].tobytes()).hexdigest()==dig['pmf_sha256'])
            alpha=data[row['ensemble_hash']+'_alpha'].copy() if row['ensemble_hash']+'_alpha' in data.files else self.wiring.recover_exact_amplitudes(p,VA,dig['amplitude_sha256'])
        if alpha is None or hashlib.sha256(alpha.tobytes()).hexdigest()!=dig['amplitude_sha256']:raise ValueError('Exact amplitude payload unavailable')
        if abs(2*np.dot(p,abs(alpha)**2)-VA)>2e-12:raise ValueError('Source normalization mismatch')
        self.source=dict(row,VA=VA,C=C,w=w,p=p,alpha=alpha);self.pool_bytes=pool
        self.source_paths=[path,PAPER/'src/eq14_cloud_diagnostic.py']
        self.cache={};self.calls=0;self.hits=0;self.config=c
        self.cache_only=False
        # Execute the preserved proxy definition, never a new finite-size expression.
        proxy=SPATIAL/'output/source_archive/producer_finite_size.py'
        original=read(SPATIAL/'output/source_archive/git_source_manifest.json')
        expected=next(f['restored_sha256'] for f in original['files'] if f['path'].endswith('/finite_size.py'))
        if sha(proxy)!=expected:raise ValueError('Finite proxy source changed')
        self.finite_key=module(proxy,'preserved_finite_size_proxy').finite_key
        self.source_paths.append(proxy)

    def evaluate(self,moments):
        T,N=float(moments['T_f']),float(moments['N_out']);key=(T.hex(),N.hex())
        if key in self.cache:self.hits+=1;return self.cache[key]
        if self.cache_only:raise RuntimeError('Required native state missing from sealed computation cache')
        s=self.source
        high=self.model['components'](s['VA'],T,N/T,s['C'],s['w'],digits=110)
        low=self.model['components'](s['VA'],T,N/T,s['C'],s['w'],digits=80)
        error=abs(high['chi_BE']-low['chi_BE'])
        if error>2e-11:raise ValueError('Native Holevo80/110 precision mismatch')
        mi64,mi=[self.h['homodyne_mi'](s['p'],s['alpha'],T,1+N,order=o) for o in (64,128)]
        if abs(mi-mi64)>2e-10:raise ValueError('Native GH64/128 mutual information mismatch')
        result=dict(T_f=T,N_out=N,xi_f=N/T,I_AB=mi,chi_BE=high['chi_BE'],
            R_raw=self.config['beta']*mi-high['chi_BE'],MI_refinement=abs(mi-mi64),Holevo_precision=error)
        if not np.isfinite(list(result.values())).all():raise ValueError('Nonfinite native result')
        self.cache[key]=result;self.calls+=1;return result

    def clear_preflight(self,inputs):
        output=[]
        for radius2 in (0,1000000,2000000):
            g=next(g for g in inputs['groups'].values() if g['point']['radius2_m2']==radius2);w=g['winners']['MB']
            if w['ensemble_hash']!=self.source['ensemble_hash'] or w['VA']!=self.source['VA']:raise ValueError('Fixed-source consistency mismatch')
            r=self.evaluate(dict(T_f=w['eta_f'],N_out=w['N_effective']))
            residual=r['R_raw']-w['K_raw']
            if max(abs(residual),abs(r['I_AB']-w['I_AB']),abs(r['chi_BE']-w['chi_BE']))>2e-10:raise ValueError('Clear-sky reproduction failed')
            output.append(dict(radius2_m2=radius2,K_residual=residual,I_AB_residual=r['I_AB']-w['I_AB'],chi_residual=r['chi_BE']-w['chi_BE'],**r))
        return output


def slot_data(inputs,path):
    c=inputs['config'];t=inputs['times'];q=path_positions(path,t,c);clear,cloud=sample_indices(q)
    take=lambda a:a[clear[:,1],clear[:,0]]
    ci=(np.arange(len(t)),cloud[:,1],cloud[:,0])
    return dict(path=path,t=t,q=q,clear_indices=clear,cloud_indices=cloud,m1=take(inputs['grids']['mean_eta']),
        mh=take(inputs['grids']['mean_sqrt_eta']),M0=take(inputs['grids']['M0']),A=inputs['A'][ci],
        tau=inputs['tau'][ci],clwc=inputs['clwc'][ci],saved_binary=inputs['binary'][ci])


def settings(c):
    base=dict(setting='base',fs=c['base_symbol_rate_uses_s'],PE=c['base_PE_fraction'],K=c['slots'],allocation=c['base_epsilon_allocation'])
    out=[base]
    for fs in c['fs_sensitivity']:
        if fs!=base['fs']:out.append(dict(base,setting='fs_'+str(int(fs)),fs=fs))
    for pe in c['PE_fraction_sensitivity']:
        if pe!=base['PE']:out.append(dict(base,setting='PE_'+str(pe),PE=pe))
    for k in c['duration_slots_sensitivity']:
        if k!=base['K']:out.append(dict(base,setting='K_'+str(k),K=k))
    for policy in c['epsilon_allocation_sensitivity']:
        if policy!=base['allocation']:out.append(dict(base,setting='epsilon_'+policy,allocation=policy))
    return out


def cases(c):return [('A',None),('B',c['base_cutoff_db'])]+[('C',x) for x in c['continuous_cutoffs_db']]


def write_csv(path,rows):
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open('x',encoding='utf-8',newline='') as stream:
        w=csv.DictWriter(stream,keys);w.writeheader();w.writerows(rows)


def compute(inputs,native,output):
    c=inputs['config'];summaries=[];cluster_rows=[];slot_rows=[];saved_arrays={};assignments=[]
    for path in c['trajectories']:
        data=slot_data(inputs,path)
        for scenario,cutoff in cases(c):
            tag=scenario+('_none' if cutoff is None else '_'+str(cutoff));z=retained_mask(scenario,data['A'],cutoff)
            tau=data['tau'] if scenario=='C' else np.ones(c['slots'])
            m1,mh,noise=slot_moments(data['m1'],data['mh'],data['M0'],tau,c['channel_noise_SNU'],c['detector_noise_SNU'])
            if scenario=='B':np.testing.assert_array_equal(z,~data['saved_binary'].astype(bool))
            base_counts=signal_counts(z,c['base_symbol_rate_uses_s'],c['dt_s'],c['base_PE_fraction'])
            prefix=path+'__'+tag
            for key,value in dict(q_m=data['q'],time_s=data['t'],cloud_A_db=data['A'],cloud_tau=data['tau'],
                eta_conditional_mean=m1,sqrt_eta_conditional_mean=mh,M0=data['M0'],retained=z,eligible_key_signals=base_counts['eligible_key']).items():saved_arrays[prefix+'__'+key]=value
            for k in range(c['slots']):
                slot_rows.append(dict(trajectory=path,scenario=scenario,cutoff_db=cutoff,k=k+1,frame_time_s=data['t'][k],
                    interval_end_s=data['t'][k]+c['dt_s'],x_m=data['q'][k,0],y_m=data['q'][k,1],
                    lookup_x_m=data['clear_indices'][k,0]*40,lookup_y_m=data['clear_indices'][k,1]*40,
                    cloud_x_index=int(data['cloud_indices'][k,0]),cloud_y_index=int(data['cloud_indices'][k,1]),
                    CLWC_g_m3=data['clwc'][k],cloud_attenuation_db=data['A'][k],cloud_tau_physical=data['tau'][k],
                    cloud_tau_applied=tau[k],eta_instantaneous=None,eta_slot_conditional_mean=m1[k],
                    sqrt_eta_conditional_mean=mh[k],T_eff_conditional=mh[k]**2,
                    N_out_conditional=(m1[k]-mh[k]**2)*native.source['VA']+noise[k],
                    retained=bool(z[k]),physical_cloud_tau_positive=bool(data['tau'][k]>0),
                    **{key:values[k] for key,values in base_counts.items()}))
            for K in sorted(set(s['K'] for s in settings(c))):
                retained=np.flatnonzero(z[:K])
                for method in c['binning_methods']:
                    for J in c['J_values']:
                        labels,edges=assign_bins(m1[retained],J,method) if len(retained) else (np.array([],int),np.array([0.,0.]))
                        bins=[]
                        for j in range(len(edges)-1):
                            indices=retained[labels==j];count=len(indices)
                            moment=aggregate_moments(m1[indices],mh[indices],data['M0'][indices],
                                np.ones(count)*c['base_symbol_rate_uses_s']*c['dt_s']*(1-c['base_PE_fraction']),
                                native.source['VA'],c['channel_noise_SNU'],c['detector_noise_SNU'])
                            try:
                                rate=native.evaluate(moment) if moment is not None else None;error=None
                            except (ValueError,ArithmeticError) as exc:rate=None;error=repr(exc)
                            bins.append(dict(cluster=j,slots=count,lower_tag=edges[j],upper_tag=edges[j+1],
                                moments=moment,rate=rate,error=error))
                        for s in (s for s in settings(c) if s['K']==K):
                            common=dict(trajectory=path,scenario=scenario,cutoff_db=cutoff,method=method,requested_J=J,
                                effective_bins=len(bins),setting=s['setting'],fs=s['fs'],PE_fraction=s['PE'],K=K,duration_s=K*c['dt_s'],epsilon_allocation=s['allocation'])
                            n0=s['fs']*c['dt_s']*(1-s['PE']);counts=np.array([b['slots']*n0 for b in bins])
                            epsilon=allocate_epsilon(counts,c['epsilon_proxy_total'],s['allocation']);keys=[];penalties=[];usable=[];raw=[];failed=False
                            for b,n,eps in zip(bins,counts,epsilon):
                                if b['slots']==0:
                                    finite=dict(key_bits=0.,penalty_bits=0.,asymptotic_bits=0.);raw_rate=None;state='EMPTY'
                                elif b['rate'] is None:
                                    finite=dict(key_bits=None,penalty_bits=None,asymptotic_bits=None);failed=True;raw_rate=None;state='NATIVE_NUMERICAL_FAILURE'
                                else:
                                    raw_rate=b['rate']['R_raw'];finite=native.finite_key(b['slots']*raw_rate,b['slots'],n0,float(eps));state='NUMERICALLY_EVALUATED'
                                if finite['key_bits'] is not None:
                                    keys.append(finite['key_bits']);penalties.append(finite['penalty_bits']);raw.append(finite['asymptotic_bits']);usable.append(max(0.,finite['asymptotic_bits']))
                                cluster_rows.append(dict(common,cluster=b['cluster'],tag_lower=b['lower_tag'],tag_upper=b['upper_tag'],
                                        tag_upper_included=b['cluster']==len(bins)-1,retained_slots=b['slots'],valid_signals=n,
                                        epsilon_proxy=eps,status=state,native_error=b['error'],R_raw=raw_rate,
                                        **(b['moments'] or {}),key_bits=finite['key_bits'],penalty_bits=finite['penalty_bits'],raw_bits=finite['asymptotic_bits']))
                            if not np.isclose(counts.sum(),z[:K].sum()*n0,rtol=0,atol=1e-6):raise ValueError('Cluster double-count or signal loss')
                            summary=dict(common,status='FAILED_NATIVE_GROUP' if failed else 'COMPUTED_PROXY_ONLY',
                                retained_slots=int(z[:K].sum()),rejected_slots=K-int(z[:K].sum()),emitted_signals=s['fs']*K*c['dt_s'],
                                PE_disclosed=s['fs']*c['dt_s']*s['PE']*int(z[:K].sum()),valid_signals=float(counts.sum()),
                                epsilon_sum=float(epsilon.sum()),nonempty_clusters=int(np.count_nonzero(counts)),
                                key_bits=None if failed else float(sum(keys)),key_rate_bits_s=None if failed else float(sum(keys)/(K*c['dt_s'])),
                                sum_penalty_bits=None if failed else float(sum(penalties)),asymptotic_raw_bits=None if failed else float(sum(raw)),
                                asymptotic_usable_bits=None if failed else float(sum(usable)),
                                weighted_fading_variance=float(sum(b['slots']*b['moments']['fading_variance'] for b in bins if b['moments'])/max(1,len(retained))),
                                weighted_between_slot_variance=float(sum(b['slots']*b['moments']['between_slot_variance'] for b in bins if b['moments'])/max(1,len(retained))))
                            summaries.append(summary)
                        for index,label in zip(retained,labels):assignments.append(dict(trajectory=path,scenario=scenario,cutoff_db=cutoff,method=method,requested_J=J,K=K,k=int(index)+1,cluster=int(label)))
            print('DONE '+path+' '+tag,flush=True)
    write_csv(output/'per_slot_channels.csv',slot_rows);np.savez_compressed(output/'per_slot_channels.npz',**saved_arrays)
    write_csv(output/'cluster_assignments.csv',assignments);write_csv(output/'cluster_statistics.csv',cluster_rows)
    write_csv(output/'cluster_statistics_base.csv',[r for r in cluster_rows if r['setting']=='base'])
    write_csv(output/'finite_size_comparison.csv',summaries)
    best=[]
    groupkeys=('trajectory','scenario','cutoff_db','method','setting')
    grouped={}
    for r in summaries:grouped.setdefault(tuple(r[k] for k in groupkeys),[]).append(r)
    for key,rs in grouped.items():
        valid=[r for r in rs if r['key_bits'] is not None]
        if len(valid)!=len(rs):best.append(dict(zip(groupkeys,key),status='UNRESOLVED_NATIVE_FAILURE'));continue
        maximum=max(r['key_bits'] for r in rs);ties=[r['requested_J'] for r in rs if abs(r['key_bits']-maximum)<=1e-8]
        baseline=next(r['key_bits'] for r in rs if r['requested_J']==1)
        best.append(dict(zip(groupkeys,key),status='COMPUTED_PROXY_ONLY',best_key_bits=maximum,best_J_smallest=min(ties),
            best_J_all_ties=';'.join(map(str,ties)),J1_key_bits=baseline,gain_bits=maximum-baseline))
    write_csv(output/'best_cluster_counts.csv',best)
    return summaries,cluster_rows,slot_rows


def main():
    output=HERE/'output'
    if output.exists():raise FileExistsError('Never overwrite historical/current completed diagnostic outputs')
    start=time.perf_counter();inputs=load_inputs();native=Native(inputs);checks=native.clear_preflight(inputs)
    output.mkdir();archive=output/'input_archive';archive.mkdir()
    (archive/'fixed_source_payload.json').write_bytes(native.payload)
    write(archive/'fixed_source_row.json',{k:v for k,v in native.source.items() if k not in ('p','alpha')})
    np.savez_compressed(archive/'authenticated_source_vectors.npz',p=native.source['p'],alpha=native.source['alpha'])
    write(output/'preflight.json',dict(status='PASS',clear_sky_reproduction=checks,source_sha256=sha(archive/'fixed_source_payload.json'),
        recovery=native.recovery,source_evidence_class=native.source['source_evidence_class'],physical_geometry_match=False,
        supported_scope='Illustrative historical0.30m/reference-column external-loss conditional-moment diagnostic only',
        instantaneous_transmittance_available=False,real_package_estimation=False,security_valid=False))
    paths=inputs['paths']+native.source_paths+[HERE/'config.json',HERE/'run.py',HERE/'plots.py',SPATIAL/'run.py']
    write(output/'input_manifest.json',dict(files={str(p.resolve()):sha(p) for p in dict.fromkeys(paths)},
        native_definitions=native.wiring.EXECUTED,fixed_source_ensemble=native.source['ensemble_hash'],
        source_payload_original_sha256=native.source['source_sha256'],source_recovery=native.recovery,
        conditional_independence='Analyst-stipulated external passive-loss benchmark, not calibrated atmospheric joint law',
        fixed_modulation=True,config=inputs['config']))
    summaries,clusters,slots=compute(inputs,native,output)
    write(output/'native_rate_cache.json',list(native.cache.values()))
    write(output/'computation_telemetry.json',dict(fresh_native_rate_evaluations=native.calls,native_cache_hits=native.hits,
        numerical_failed_configurations=sum(r['key_bits'] is None for r in summaries),compute_wall_s=time.perf_counter()-start))
    from plots import make_figures
    make_figures(output,summaries,clusters,slots)
    write(output/'status.json',dict(status='ILLUSTRATIVE_NUMERICAL_DIAGNOSTIC_COMPLETE' if all(r['key_bits'] is not None for r in summaries) else 'PARTIAL_NATIVE_FAILURE',summary_rows=len(summaries),
        all_settings_cluster_rows=len(clusters),slot_rows=len(slots),fresh_native_rate_evaluations=native.calls,
        native_cache_hits=native.hits,native_numerical_failed_configurations=sum(r['key_bits'] is None for r in summaries),
        wall_s=time.perf_counter()-start,paper_admissible=False,security_valid=False,source_evidence_promoted=False,
        model='Preserved historical fixed-source homodyne Eq14 Gaussian-effective DM performance approximation',
        literature_composable_bound='NOT_COMPUTED: GMheterodyne/trusted detector assumptions not transferred to MBhomodyne',
        original_optimizers_rerun=False,cloud_regenerated=False,current_055_target='NOT_ANALYZED'))
    write(output/'output_manifest.json',{str(p.relative_to(output)).replace('\\','/'):sha(p) for p in output.rglob('*') if p.is_file() and p.name!='output_manifest.json'})
    print(json.dumps(read(output/'status.json'),indent=2))


if __name__=='__main__':main()
