"""Phase1 only: immutable coarse-proxy ranges, distributions and bin design.

No measurements are synthesized and no QKD, key, noise or optimizer is evaluated.
"""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PAPER=ROOT/'paper_uav_hap_cvqkd'
CUM=HERE.parent/'cumulative_clustering_20261114'
SPATIAL=HERE.parent/'spatial_channel_20261114'
PRIMARY='T_eff_slot_proxy'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,data):Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
def load_config():return read(HERE/'config.json')
def read_csv(path):
    with Path(path).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def save_csv(path,rows):
    with Path(path).open('x',encoding='utf-8',newline='') as f:
        keys=list(dict.fromkeys(k for r in rows for k in r));w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)


def import_geometry():
    path=PAPER/'src/channel/geometry.py';spec=importlib.util.spec_from_file_location('phase1_geometry',path)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m.LinkGeometry


LinkGeometry=import_geometry()


def load_inputs():
    previous=CUM/'output/complete';manifest=read(previous/'output_manifest.json')
    actual={str(p.relative_to(previous)).replace('\\','/') for p in previous.rglob('*') if p.is_file() and p.name!='output_manifest.json'}
    if actual!=set(manifest):raise ValueError('Previous diagnostic output coverage mismatch')
    for name,h in manifest.items():
        if sha(previous/name)!=h:raise ValueError('Previous diagnostic data seal mismatch: '+name)
    source=SPATIAL/'output';source_manifest=read(source/'output_manifest.json')
    for name,h in source_manifest.items():
        if sha(source/name)!=h:raise ValueError('Historical spatial artifact mismatch: '+name)
    meta=read(source/'source_archive/target_effective_protocol.json');old_config=read(CUM/'config.json')
    if (meta['physical']['Dr_m'],meta['xi_ch'],meta['xi_det'])!=(.3,.0136,.005):raise ValueError('Receiver/noise lineage mismatch')
    raw=read_csv(previous/'per_slot_channels.csv')
    rows=[r for r in raw if r['scenario']=='A' or (r['scenario'] in ('B','C') and r['cutoff_db']=='0.1')]
    if len(rows)!=9000 or any(r['eta_instantaneous']!='' for r in rows):raise ValueError('Unexpected matched data availability/schema')
    cloud=read(PAPER/'results/ibrahim_stationary_cloud_20261111/metadata.json')
    continuous=read(PAPER/'results/ibrahim_continuous_attenuation_20261112/metadata.json')
    binary=read(PAPER/'results/ibrahim_binary_qkd_20261112/metadata.json')
    source_row=read(CUM/'output/input_archive/fixed_source_row.json')
    with np.load(CUM/'output/input_archive/authenticated_source_vectors.npz',allow_pickle=False) as z:
        p,alpha=z['p'].copy(),z['alpha'].copy()
    dig=json.loads(source_row['input_digests_json'])
    if hashlib.sha256(p.tobytes()).hexdigest()!=dig['pmf_sha256'] or hashlib.sha256(alpha.tobytes()).hexdigest()!=dig['amplitude_sha256']:raise ValueError('Transmitter vector identity mismatch')
    X=2*alpha.real;mean_X=float(p@X);var_X=float(p@(X-mean_X)**2)
    if abs(var_X-source_row['VA'])>2e-12:raise ValueError('Modulation normalization mismatch')
    grid=read_csv(source/'grid_positions.csv');contexts=read(source/'source_archive/geometry_contexts_and_winners.json')
    p0={int(v['point']['radius2_m2']):v['context']['moments']['P0'] for v in contexts.values()}
    paths=[previous/'output_manifest.json',previous/'per_slot_channels.csv',previous/'per_slot_channels.npz',
        CUM/'config.json',source/'output_manifest.json',source/'grid_positions.csv',
        source/'source_archive/geometry_contexts_and_winners.json',source/'source_archive/target_effective_protocol.json',
        PAPER/'src/channel/geometry.py',PAPER/'results/ibrahim_stationary_cloud_20261111/metadata.json',
        PAPER/'results/ibrahim_continuous_attenuation_20261112/metadata.json',PAPER/'results/ibrahim_binary_qkd_20261112/metadata.json',
        CUM/'output/input_archive/fixed_source_row.json',CUM/'output/input_archive/authenticated_source_vectors.npz']
    return dict(rows=rows,grid=grid,meta=meta,old_config=old_config,cloud=cloud,continuous=continuous,binary=binary,p0=p0,
        paths=paths,source_npz=previous/'per_slot_channels.npz',normalization=dict(mean_X_A=mean_X,variance_X_A=var_X,
        V_A=source_row['VA'],covariance_total_V=1+source_row['VA'],paired_Bob_samples=False))


def packages(inputs):
    output=[];meta=inputs['meta'];hap=np.array(meta['lookup_hap_projection_m']);physical=meta['physical']
    with np.load(inputs['source_npz'],allow_pickle=False) as arrays:
        for source in inputs['rows']:
            path=source['trajectory'];case=source['scenario'];k=int(source['k']);index=k-1
            prefix=path+'__'+case+('_none' if case=='A' else '_0.1')
            q=np.array([float(source['x_m']),float(source['y_m'])]);radius=float(np.linalg.norm(q-hap))
            angle=float(np.arctan2(radius,19000));geom=LinkGeometry(physical['h_hap_km']*1000,physical['h_uav_km']*1000,angle)
            m1=float(source['eta_slot_conditional_mean']);mh=float(source['sqrt_eta_conditional_mean'])
            M0=float(arrays[prefix+'__M0'][index]);T=float(source['T_eff_conditional']);tau=float(source['cloud_tau_physical'])
            if not np.isclose(T,mh*mh,rtol=0,atol=1e-16):raise ValueError('Stored effective proxy identity mismatch')
            if m1!=arrays[prefix+'__eta_conditional_mean'][index] or mh!=arrays[prefix+'__sqrt_eta_conditional_mean'][index]:raise ValueError('Saved CSV/NPZ mismatch')
            start=float(source['frame_time_s']);end=float(source['interval_end_s'])
            if (start,end)!=(index,k):raise ValueError('Coarse package time convention mismatch')
            lookup=np.array([float(source['lookup_x_m']),float(source['lookup_y_m'])]);r2=int(np.sum((lookup-hap)**2))
            rec=dict(package_id=f'coarse_{path}_{case}_{k:04d}',trajectory=path,case=case,k=k,
                record_type='COARSE_1S_STORED_MOMENT_PROXY_NOT_MEASURED_PACKAGE',package_start_s=start,package_end_s=end,
                x_m=q[0],y_m=q[1],lookup_x_m=lookup[0],lookup_y_m=lookup[1],radial_m=radius,
                link_distance_m=geom.link_length_m,zenith_deg=np.degrees(angle),
                eta_instantaneous=None,T_hat=None,estimation_sd=None,T_eff_slot_proxy=T,mean_eta_slot_proxy=m1,
                mean_sqrt_eta_slot=mh,M0=M0,mean_eta_xi_eta_inherited=meta['xi_ch']*m1+meta['xi_det']*M0,
                clear_statistical_zero_atom_probability=inputs['p0'][r2],cloud_transmission_factor=tau,
                cloud_attenuation_db=float(source['cloud_attenuation_db']),cloud_factor_applied=float(source['cloud_tau_applied']),
                accepted=source['retained']=='True',operationally_rejected=source['retained']!='True',
                explicit_zero_proxy=T==0,physical_instantaneous_zero_observed=None,
                emitted_signals=float(source['emitted']),PE_signals=float(source['PE_disclosed']),
                retained_signals_before_PE=float(source['retained_before_PE']),eligible_key_signals=float(source['eligible_key']),
                rejected_signals=float(source['rejected']),signal_count_authority='INHERITED_ILLUSTRATIVE_RATE_ALLOCATION',
                uncertainty_status='MISSING_MATCHED_MEASUREMENTS')
            if rec['emitted_signals']!=rec['PE_signals']+rec['eligible_key_signals']+rec['rejected_signals']:raise ValueError('Signal accounting mismatch')
            output.append(rec)
    return output


def weighted_quantiles(values,weights,probabilities):
    a=np.asarray(values,float);w=np.asarray(weights,float);q=np.asarray(probabilities,float)
    if a.shape!=w.shape or a.ndim!=1 or np.any(w<0) or not np.isfinite([a,w]).all() or np.any((q<0)|(q>1)):raise ValueError('Invalid weighted quantile inputs')
    keep=w>0
    if not keep.any():return np.full(q.shape,np.nan)
    a,w=a[keep],w[keep];order=np.argsort(a,kind='stable');a,w=a[order],w[order]
    unique,inverse=np.unique(a,return_inverse=True);mass=np.bincount(inverse,weights=w);cdf=np.cumsum(mass)/mass.sum()
    return unique[np.minimum(np.searchsorted(cdf,q,side='left'),len(unique)-1)]


def describe(values,weights):
    a=np.asarray(values,float);w=np.asarray(weights,float)
    if a.shape!=w.shape or a.ndim!=1 or np.any(w<0) or not np.isfinite([a,w]).all():raise ValueError('Invalid statistics inputs')
    names=['Tmin','Tmax','mean','median','standard_deviation','coefficient_of_variation','range_absolute','relative_range_percent_Tmax']+[f'P{x}' for x in (1,5,25,50,75,95,99)]
    result=dict(record_count=len(a),positive_weight_records=int(np.count_nonzero(w)),weight_sum=float(w.sum()),exact_zero_records=int(np.count_nonzero(a==0)),quantile_method='INVERSE_EMPIRICAL_CDF_TIES_PRESERVED')
    if w.sum()==0:return dict(result,status='NO_POSITIVE_WEIGHT_DATA',**dict.fromkeys(names))
    selected=a[w>0];p=w[w>0]/w.sum();mean=float(np.sum(selected*p));sd=float(np.sqrt(np.sum(p*(selected-mean)**2)))
    lo,hi=float(selected.min()),float(selected.max())
    if lo==hi:mean,sd=lo,0.
    qs=weighted_quantiles(a,w,np.array([1,5,25,50,75,95,99])/100)
    result.update(status='COMPUTED_PROXY_STATISTICS',Tmin=lo,Tmax=hi,mean=mean,median=float(qs[3]),standard_deviation=sd,
        coefficient_of_variation=sd/abs(mean) if mean else None,range_absolute=hi-lo,relative_range_percent_Tmax=100*(hi-lo)/hi if hi else None)
    result.update({f'P{x}':float(v) for x,v in zip((1,5,25,50,75,95,99),qs)})
    return result


def design_bins(values,weights,J,method):
    a=np.asarray(values,float);w=np.asarray(weights,float)
    if type(J)is not int or J<1 or a.shape!=w.shape or len(a)==0 or not np.isfinite([a,w]).all() or np.any(w<0):raise ValueError('Invalid cluster design inputs')
    if a.min()==a.max():return np.zeros(len(a),int),np.array([a[0],a[0]])
    if method=='equal_width':edges=np.linspace(a.min(),a.max(),J+1)
    elif method=='equal_frequency':
        if w.sum()==0:raise ValueError('No eligible weights for frequency design')
        quantiles=weighted_quantiles(a,w,np.linspace(0,1,J+1))
        edges=np.unique(np.r_[a.min(),quantiles,a.max()])
        # A terminal point bin preserves a quantile cut at the maximum atom.
        if np.any(quantiles[1:-1]==a.max()):edges=np.r_[edges,a.max()]
    else:raise ValueError('Unknown transmittance policy')
    return np.searchsorted(edges[1:-1],a,side='right'),edges


def radial_bins(radius,J=3):
    a=np.asarray(radius,float);edges=np.linspace(0,np.sqrt(2)*1000,J+1)
    if np.any(a<0) or np.any(a>edges[-1]):raise ValueError('Outside global radial domain')
    return np.searchsorted(edges[1:-1],a,side='right'),edges


def moment_quality(m1,mh,weights):
    a,h,w=np.asarray(m1,float),np.asarray(mh,float),np.asarray(weights,float)
    if w.sum()==0:return dict(implied_variance_sqrt_eta=None,intrinsic_variance_floor=None,between_record_variance=None)
    w=w/w.sum();mean_h=float(w@h);full=float(w@a-mean_h**2);inside=float(w@(a-h*h));between=float(w@((h-mean_h)**2))
    if not np.isclose(full,inside+between,rtol=1e-12,atol=5e-16):raise ValueError('Moment variance accounting failed')
    return dict(implied_variance_sqrt_eta=full,intrinsic_variance_floor=inside,between_record_variance=between)


def views(records):
    result=[]
    for path in dict.fromkeys(r['trajectory'] for r in records):
        for case in ('A','B','C'):
            source=[r for r in records if r['trajectory']==path and r['case']==case]
            for subset,selected in [('all_modeled',source),('accepted',[r for r in source if r['accepted']]),('rejected',[r for r in source if not r['accepted']])]:
                result.append(dict(trajectory=path,case=case,subset=subset,records=selected))
    return result


def statistics_table(inputs,records):
    output=[]
    for quantity,source_field in [(PRIMARY,'T_eff'),('mean_eta_slot_proxy','mean_eta')]:
        values=[float(r[source_field]) for r in inputs['grid']]
        output.append(dict(trajectory='STATIC_GRID_INVENTORY',case='A',subset='static_nodes',quantity=quantity,weight_basis='node_inventory_NOT_signals',
            package_count=None,native_grid_nodes=2601,eligible_key_signals=None,**describe(values,np.ones(len(values)))))
    for view in views(records):
        data=view['records'];common={k:view[k] for k in ('trajectory','case','subset')}
        for quantity in (PRIMARY,'mean_eta_slot_proxy')+ (('cloud_transmission_factor',) if view['case']=='C' else ()):
            for weight in ('package_uniform','emitted_signals','eligible_key_signals'):
                w=np.ones(len(data)) if weight=='package_uniform' else np.array([r[weight] for r in data])
                output.append(dict(common,quantity=quantity,weight_basis=weight,package_count=len(data),native_grid_nodes=None,
                    eligible_key_signals=sum(r['eligible_key_signals'] for r in data),
                    emitted_signals=sum(r['emitted_signals'] for r in data),PE_signals=sum(r['PE_signals'] for r in data),
                    weighting_note='Eligible weighting conditions on key eligibility; original tails remain in all-modeled/uniform/emitted rows' if weight=='eligible_key_signals' else 'No transmittance trimming',
                    **describe([r[quantity] for r in data],w)))
    return output


def cluster_tables(records,c):
    boundaries=[];comparisons=[];assignments=[]
    for view in views(records):
        if (view['case'],view['subset']) not in (('A','all_modeled'),('B','accepted'),('C','all_modeled'),('C','accepted')):continue
        data=view['records'];common={k:view[k] for k in ('trajectory','case','subset')}
        tag=np.array([r[PRIMARY] for r in data]);wkey=np.array([r['eligible_key_signals'] for r in data])
        basis='emitted_signals' if view['subset']=='all_modeled' else 'eligible_key_signals';weights=np.array([r[basis] for r in data])
        policies=[(method,J) for method in ('equal_width','equal_frequency') for J in c['J_values']]+[('radial',3)]
        for method,J in policies:
            labels,edges=radial_bins([r['radial_m'] for r in data],J) if method=='radial' else design_bins(tag,weights,J,method)
            common_policy=dict(common,quantity=PRIMARY,method=method,requested_J=J,effective_bins=len(edges)-1,quality_weight_basis=basis)
            bins=[];totalkey=float(wkey.sum());totalweight=float(weights.sum())
            for j in range(len(edges)-1):
                mask=labels==j;selected=[r for r,k in zip(data,mask) if k];summary=describe(tag[mask],weights[mask]);n=float(wkey[mask].sum())
                quality=moment_quality([r['mean_eta_slot_proxy'] for r in selected],[r['mean_sqrt_eta_slot'] for r in selected],weights[mask])
                b=dict(common_policy,cluster_id=j,boundary_axis='radial_m' if method=='radial' else PRIMARY,
                    boundary_lower=float(edges[j]),boundary_upper=float(edges[j+1]),right_endpoint_included=j==len(edges)-2,
                    interval_type='POINT_AT_MAXIMUM' if edges[j]==edges[j+1] else 'HALF_OPEN_LAST_CLOSED',
                    package_count=int(mask.sum()),valid_signals=n,PE_signals=sum(r['PE_signals'] for r in selected),
                    retained_signal_fraction=n/totalkey if totalkey else None,empty=not mask.any(),
                    sparse_packages_1_to_9=0<int(mask.sum())<c['sparse_package_count_lt'],zero_valid_signals=n==0,
                    T_hat_uncertainty=None,true_eta_interval_coverage=None,distinguishability='UNASSESSED_NO_MEASUREMENT_UNCERTAINTY',
                    **{k:v for k,v in summary.items() if k not in ('record_count','exact_zero_records')},**quality)
                boundaries.append(b);bins.append(b)
            comparisons.append(dict(common_policy,Tmin=float(tag.min()),Tmax=float(tag.max()),package_count=len(data),valid_signals=totalkey,
                nonempty_clusters=sum(not b['empty'] for b in bins),empty_clusters=sum(b['empty'] for b in bins),
                sparse_clusters=sum(b['sparse_packages_1_to_9'] for b in bins),zero_valid_signal_clusters=sum(b['zero_valid_signals'] for b in bins),
                minimum_signals_per_cluster=min(b['valid_signals'] for b in bins),maximum_signals_per_cluster=max(b['valid_signals'] for b in bins),
                minimum_packages_per_cluster=min(b['package_count'] for b in bins),maximum_packages_per_cluster=max(b['package_count'] for b in bins),
                maximum_within_range=max(b['range_absolute'] for b in bins if b['range_absolute'] is not None),
                maximum_within_range_percent_Tmax=max(b['relative_range_percent_Tmax'] for b in bins if b['relative_range_percent_Tmax'] is not None),
                weighted_implied_variance_sqrt_eta=sum(b['weight_sum']*b['implied_variance_sqrt_eta'] for b in bins if b['weight_sum'])/totalweight,
                weighted_between_record_variance=sum(b['weight_sum']*b['between_record_variance'] for b in bins if b['weight_sum'])/totalweight,
                assessment='PROVISIONAL_PROXY_DESIGN;uncertainty/coherence_not_validated;no_finite_size_analysis'))
            for r,label in zip(data,labels):assignments.append(dict(common_policy,package_id=r['package_id'],cluster_id=int(label),
                tag_proxy=r[PRIMARY],radial_m=r['radial_m'],valid_signals=r['eligible_key_signals']))
            if sum(b['package_count'] for b in bins)!=len(data) or sum(b['valid_signals'] for b in bins)!=totalkey:raise ValueError('Cluster population/signal accounting failed')
    return boundaries,comparisons,assignments


def distributions(records,c):
    hist=[];cdf=[];distance=[];states=[]
    for view in views(records):
        data=view['records'];common={k:view[k] for k in ('trajectory','case','subset')}
        if not data:continue
        a=np.array([r[PRIMARY] for r in data])
        all_case=[r[PRIMARY] for r in records if r['trajectory']==view['trajectory'] and r['case']==view['case']]
        lo,hi=float(min(all_case)),float(max(all_case))
        edges=np.linspace(lo,hi,c['histogram_bins']+1) if lo!=hi else np.array([lo,hi])
        # Constant datasets have one explicit degenerate-value bin, not fake support.
        labels=np.searchsorted(edges[1:-1],a,side='right')
        for j in range(len(edges)-1):
            selected=[r for r,label in zip(data,labels) if label==j]
            hist.append(dict(common,quantity=PRIMARY,bin=j,lower=edges[j],upper=edges[j+1],right_endpoint_included=j==len(edges)-2,
                bin_origin='COMMON_CASE_ALL_MODELED_RANGE',
                packages=len(selected),emitted_signals=sum(r['emitted_signals'] for r in selected),
                PE_signals=sum(r['PE_signals'] for r in selected),eligible_key_signals=sum(r['eligible_key_signals'] for r in selected),
                rejected_signals=sum(r['rejected_signals'] for r in selected)))
        for basis in ('package_uniform','emitted_signals','eligible_key_signals'):
            w=np.ones(len(data)) if basis=='package_uniform' else np.array([r[basis] for r in data]);total=float(w.sum())
            if total==0:continue
            unique,inverse=np.unique(a,return_inverse=True);mass=np.bincount(inverse,weights=w);prob=np.cumsum(mass)/total
            for value,p in zip(unique,prob):cdf.append(dict(common,quantity=PRIMARY,weight_basis=basis,T=value,cdf=p,total_weight=total))
    for path in dict.fromkeys(r['trajectory'] for r in records):
        a=sorted([r for r in records if r['trajectory']==path and r['case']=='A'],key=lambda r:r['k'])
        cc=sorted([r for r in records if r['trajectory']==path and r['case']=='C'],key=lambda r:r['k'])
        clear_loss=-10*np.log10([r[PRIMARY] for r in a]);cloud_loss=np.array([r['cloud_attenuation_db'] for r in cc]);full_loss=-10*np.log10([r[PRIMARY] for r in cc])
        if not np.allclose(full_loss,clear_loss+cloud_loss,rtol=0,atol=1e-13):raise ValueError('Cloud double-counting or proxy identity mismatch')
        L=np.array([r['link_distance_m'] for r in a]);corr=lambda x:float(np.corrcoef(L,x)[0,1]) if np.ptp(L)>0 and np.ptp(x)>0 else None
        distance.append(dict(trajectory=path,link_distance_min_m=float(L.min()),link_distance_max_m=float(L.max()),
            clear_effective_loss_range_db=float(np.ptp(clear_loss)),cloud_loss_range_db=float(np.ptp(cloud_loss)),
            total_effective_loss_range_db=float(np.ptp(full_loss)),pearson_clear_T_vs_distance=corr([r[PRIMARY] for r in a]),
            pearson_cloud_T_vs_distance=corr([r[PRIMARY] for r in cc]),interpretation='Exact passive-loss proxy decomposition;correlation_not_causation'))
        for case in ('A','B','C'):
            source=[r for r in records if r['trajectory']==path and r['case']==case]
            states.append(dict(trajectory=path,case=case,coarse_records=len(source),accepted=sum(r['accepted'] for r in source),
                operationally_rejected=sum(r['operationally_rejected'] for r in source),explicit_zero_proxy_records=sum(r['explicit_zero_proxy'] for r in source),
                instantaneous_zero_realizations=None,statistical_zero_atom_present=True,
                note='Positive proxy is not evidence of absence of instantaneouszeroatoms;erasures_notphysicalzero_samples'))
    return hist,cdf,distance,states


def static_J3(inputs):
    values=np.array([float(r['T_eff']) for r in inputs['grid']]);labels,edges=design_bins(values,np.ones(len(values)),3,'equal_width')
    return [dict(record_type='STATIC_GRID_NODE_INVENTORY_NOT_PACKAGES',quantity='T_eff_position_proxy',cluster_id=j,
        boundary_lower=float(edges[j]),boundary_upper=float(edges[j+1]),right_endpoint_included=j==2,
        native_grid_nodes=int(np.count_nonzero(labels==j)),package_count=None,valid_signals=None) for j in range(3)]


def recommendation(boundaries,c,static_bins):
    def select(subset,method,J):return [r for r in boundaries if r['trajectory']==c['primary_trajectory'] and r['case']=='C' and r['subset']==subset and r['method']==method and r['requested_J']==J]
    def concise(rows):return [{k:r[k] for k in ('cluster_id','boundary_lower','boundary_upper','right_endpoint_included','interval_type','package_count','valid_signals','empty','sparse_packages_1_to_9')} for r in rows]
    return dict(status='PROVISIONAL_COARSE_PROXY_BOUNDARY_DESIGN_ONLY',primary_trajectory=c['primary_trajectory'],quantity=PRIMARY,
        preferred_initial_scheme=dict(method='no_clustering',J=1,boundaries=concise(select('accepted','equal_width',1)),
            purpose='Simplest reference until channel-package stability and estimator uncertainty established;not finite-optimal'),
        baseline=dict(method='no_clustering',J=1),validated_multicluster_J=None,
        candidate_J3_retained_equal_width=concise(select('accepted','equal_width',3)),
        candidate_J3_retained_equal_frequency=concise(select('accepted','equal_frequency',3)),
        candidate_J3_all_modeled_range=concise(select('all_modeled','equal_width',3)),
        finer_sensitivity_J5_retained=concise(select('accepted','equal_width',5)),
        finer_sensitivity_J5_equal_frequency=concise(select('accepted','equal_frequency',5)),
        static_grid_J3_reference=static_bins,
        package_duration_physical_validation='UNAVAILABLE;1secondisUAV/cloudframegranularityonly',
        three_cluster_sufficiency='NOT_ESTABLISHED_FOR_MEASUREMENT_PROCESSING',
        rationale='No matchedA/B samples or uncertainty/coherencetime;do not chooseJ by spatialvarianceexplained or reuseearlierkeyyield',
        not_computed=['group_effective_transmittance','group_effective_excess_noise','SKR','Holevo','cluster_key_yield','finite_size_optimization'])


def main():
    outputs=['package_transmittance.csv','transmittance_statistics.csv','cluster_boundaries.csv','input_manifest.json','figures']
    if any((HERE/name).exists() for name in outputs):raise FileExistsError('Never overwrite completed Phase1 exports')
    c=load_config();inputs=load_inputs();p=packages(inputs)
    availability=dict(highest_matched_source='STORED_CONDITIONAL_MOMENTS_COARSE_PROXY',eta_instantaneous=None,T_hat=None,estimation_uncertainty=None,
        actual_matched_Alice_Bob_samples=False,matched_instantaneous_channel_realizations=False,measurement_estimator_implemented=False,
        other_optical_draws='hap_uav_fso_pdf_diagnostic/samples.npz excluded:otherhardware/opticalmoments',
        transmitter_vectors='verified_ensembles.npz contains sourcep/alpha,not Bobdata',
        no_model_resampling_reason='Historicalrawretainedlaw isnot same as normalizedactiveconditioned sampler;no validatedopticaltemporalprocess',
        cloud_correlation_s=inputs['cloud']['parameters']['tau_c_s'],cloud_cell_advection_s=40/5,
        optical_coherence_s=None,cloud_timescales_not_optical_coherence=True,physical_quasi_static_package_duration_s=None,
        normalization_check=inputs['normalization'],detector_measurement_gain_calibration=None,
        receiver_diameter_m=.3,current_055_target='NOT_ANALYZED',cloud_geometry='ILLUSTRATIVE_VERTICAL_REFERENCE_COLUMNS_NOT_HAP_UAV_RAYTRACE',
        signal_count_authority=inputs['old_config']['signal_settings_authority'],source_seed=inputs['old_config']['source_seed'],paper_ready=False)
    write(HERE/'data_availability.json',availability)
    save_csv(HERE/'package_transmittance.csv',p);stats=statistics_table(inputs,p);save_csv(HERE/'transmittance_statistics.csv',stats)
    boundaries,comparison,assignments=cluster_tables(p,c)
    save_csv(HERE/'cluster_boundaries.csv',boundaries);save_csv(HERE/'cluster_comparison.csv',comparison);save_csv(HERE/'cluster_assignments.csv',assignments)
    hist,cdf,distance,states=distributions(p,c)
    for name,data in [('transmittance_histogram.csv',hist),('transmittance_cdf.csv',cdf),('distance_diagnostic.csv',distance),('state_counts.csv',states)]:save_csv(HERE/name,data)
    static=static_J3(inputs);save_csv(HERE/'static_grid_J3_boundaries.csv',static)
    write(HERE/'recommendation.json',recommendation(boundaries,c,static))
    from plots import make_figures
    make_figures(HERE,p,hist,cdf)
    write(HERE/'input_manifest.json',dict(config=c,files={str(path.resolve()):sha(path) for path in inputs['paths']+[HERE/'run.py',HERE/'plots.py',HERE/'config.json']},
        source_data_scope='Inherited illustrative0.30m conditionalmoments;no packetmeasurements/opticalrealizationsgenerated',
        primary_quantity=PRIMARY,additional_quantities=c['additional_quantities'],new_cloud_frames=0,new_QKD_SKR_Holevo_evaluations=0,
        finite_size_calculations=0,group_effective_noise_calculations=0,optimizer_runs=0))
    write(HERE/'analysis_status.json',dict(status='PHASE1_COMPLETE_COARSE_PROXY_ANALYSIS',records=len(p),cluster_configurations=len(comparison),
        cluster_records=len(boundaries),assignments=len(assignments),measurement_based_Ruppert_estimation='NOT_IMPLEMENTED_MISSING_MATCHED_MEASUREMENTS_AND_COHERENCE',
        physical_instantaneous_Tmin_Tmax='UNAVAILABLE',proxy_Tmin_Tmax='AVAILABLE;seequantityandsubsetcolumns',paper_ready=False,
        stop_boundary='No cluster-effectivechannel/noise/SKR/key/finite-sizeoptimization computed'))
    print(json.dumps(read(HERE/'analysis_status.json'),indent=2))


if __name__=='__main__':main()
