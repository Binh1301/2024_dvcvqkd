"""Offline spatial/channel clustering diagnostic from exact historical Git objects.

No channel, quantum, cloud, trajectory or finite-size model is executed/changed.
"""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
REF='965d93f94207895c1ce85d02576ef9388108bc19'
BASE='uav_cvqkd_optimization/results/phase5d_full_target_radial_2proc_PHASE5E_20261108/'
J_VALUES=(1,2,3,5,10,20,30,50)
PARAMETERS=('radial_m','distance_m','zenith_deg','T_eff','xi_ch','xi_det','xi_eff_selectedVA',
            'N_out_selectedVA','M0','mean_eta','mean_sqrt_eta','beam_wL_m','beam_weff_m','beam_weq_m',
            'VA_catalog','nu_raw_catalog','R_asy_catalog','W_Bob_variance','omega_noise')


def digest(b):return hashlib.sha256(b).hexdigest()
def write(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')


class Git:
    def __enter__(self):
        self.p=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        return self
    def blob(self,path):
        self.p.stdin.write((REF+':'+path+'\n').encode());self.p.stdin.flush()
        header=self.p.stdout.readline().decode().strip().split()
        if len(header)!=3 or header[1]!='blob':raise ValueError('Missing historical Git blob: '+path)
        data=self.p.stdout.read(int(header[2]));assert self.p.stdout.read(1)==b'\n'
        return data,header[0]
    def __exit__(self,*args):
        self.p.stdin.close();self.p.stdout.close();self.p.wait()


def exact_bytes(raw,expected):
    lf=raw.replace(b'\r\n',b'\n')
    for mode,payload in [('RAW_GIT_BLOB',raw),('LF_TO_CRLF_EXACT_HASH',lf.replace(b'\n',b'\r\n')),
                         ('CRLF_TO_LF_EXACT_HASH',lf)]:
        if digest(payload)==expected:return payload,mode
    raise ValueError('No exact historical byte reconstruction matches SHA256')


def load_source(archive=None):
    trace=[];contexts={};payloads={}
    with Git() as git:
        receipt_raw,oid=git.blob('uav_cvqkd_optimization/docs/phase5e_validation/package_receipt.json')
        expected=json.loads(receipt_raw)['package_sha256']
        raw,oid=git.blob(BASE+'phase5e_package_manifest.json');manifest_bytes,mode=exact_bytes(raw,expected)
        manifest=json.loads(manifest_bytes)
        trace.append(dict(path=BASE+'phase5e_package_manifest.json',git_blob_oid=oid,git_blob_sha256=digest(raw),
                          restored_sha256=expected,recovery=mode))
        payloads['phase5e_package_manifest.json']=manifest_bytes
        def fetch(name):
            raw,oid=git.blob(BASE+name);data,mode=exact_bytes(raw,manifest['files'][name])
            trace.append(dict(path=BASE+name,git_blob_oid=oid,git_blob_sha256=digest(raw),restored_sha256=digest(data),recovery=mode))
            return data
        csv_bytes=fetch('skr_map.csv');npz_bytes=fetch('skr_map.npz')
        meta_bytes=fetch('phase5e_validation/target_effective_protocol.json');meta=json.loads(meta_bytes)
        records=list(csv.DictReader(io.StringIO(csv_bytes.decode('utf-8'))))
        expected_points=[(float(x),float(y)) for y in range(0,2001,40) for x in range(0,2001,40)]
        if [(float(r['x_m']),float(r['y_m'])) for r in records]!=expected_points:raise ValueError('Native51x51node grid/order mismatch')
        with np.load(io.BytesIO(npz_bytes),allow_pickle=False) as saved:
            np.testing.assert_array_equal(saved['points'],expected_points)
            np.testing.assert_array_equal(saved['rates'],[float(r['MB_K_raw']) for r in records])
            if (saved['xi_ch'].item(),saved['xi_det'].item())!=(.0136,.005):raise ValueError('Wrong lookup noise lineage')
        for group in sorted({r['group_id'] for r in records}):
            record=json.loads(fetch('full/'+group+'.json'))
            if len(record['candidates'])!=212 or record['paper_admissible'] is not False:raise ValueError('Catalog/status mismatch')
            for family,n in [('MB',179),('Uniform',33)]:
                candidates=[c for c in record['candidates'] if c['family']==family]
                if len(candidates)!=n or max(candidates,key=lambda c:c['K_raw'])!=record['winners'][family]:raise ValueError('Saved catalog argmax mismatch')
            contexts[group]=dict(point=record['point'],context=record['context'],active_effective_protocol=record['active_effective_protocol'],winners=record['winners'])
        # Preserve source code for inspection only; it is never imported/executed.
        source_paths=['paper_uav_hap_cvqkd/results/skr_vs_zenith_eq14_v43_phaseB_exact_reuse_20261024/diagnostic_model.py',
            'paper_uav_hap_cvqkd/results/skr_zenith_heatmap_20261106/run.py',
            'uav_cvqkd_optimization/src/uav_qkd/skr_pilot.py',
            'uav_cvqkd_optimization/src/uav_qkd/finite_size.py']
        for path in source_paths:
            raw,oid=git.blob(path);name='producer_'+Path(path).name;payloads[name]=raw
            trace.append(dict(path=path,git_blob_oid=oid,git_blob_sha256=digest(raw),restored_sha256=digest(raw),recovery='GIT_SNAPSHOT_SOURCE_NOT_EXECUTED'))
    if (meta['xi_ch'],meta['xi_det'],meta['lookup_hap_projection_m'],meta['physical']['Dr_m'])!=(.0136,.005,[1000.,1000.],.3):
        raise ValueError('Unexpected archived physical setup; no current0.55m substitution')
    rows=[];delta_h=(meta['physical']['h_hap_km']-meta['physical']['h_uav_km'])*1000
    for r in records:
        x,y=float(r['x_m']),float(r['y_m']);r2=int((x-1000)**2+(y-1000)**2)
        ctx=contexts[r['group_id']];mom=ctx['context']['moments'];win=ctx['winners']['MB'];channel=ctx['context']['channel']
        protocol=ctx['active_effective_protocol'];t=mom['mh']**2
        n=(mom['m1']-t)*win['VA']+protocol['xi_ch']*mom['m1']+protocol['xi_det']*mom['M0']
        checks=[(float(r['MB_eta_f']),t),(float(r['MB_xi_f']),n/t),(win['N_effective'],n),
            (float(r['MB_K_raw']),win['K_raw']),(float(r['MB_VA']),win['VA']),(float(r['MB_nu_raw']),win['nu_raw']),
            (float(r['distance_m']),np.hypot(delta_h,np.sqrt(r2))),
            (float(r['zenith_deg']),np.degrees(np.arctan2(np.sqrt(r2),delta_h))),
            (win['W'],1+t*win['VA']+n)]
        if not np.allclose(*np.array(checks).T,rtol=1e-13,atol=1e-14):raise ValueError('Stored scalar/geometry identity mismatch')
        if r2!=ctx['point']['radius2_m2'] or protocol['xi_ch']!=meta['xi_ch'] or protocol['xi_det']!=meta['xi_det']:raise ValueError('Geometry/noise assignment mismatch')
        rows.append(dict(x_m=x,y_m=y,radius2_m2=r2,radial_m=float(np.sqrt(r2)),radial_band10m=int(np.sqrt(r2)//10)*10,
            distance_m=float(r['distance_m']),zenith_deg=float(r['zenith_deg']),group_id=r['group_id'],T_eff=float(r['MB_eta_f']),
            xi_ch=protocol['xi_ch'],xi_det=protocol['xi_det'],xi_eff_selectedVA=float(r['MB_xi_f']),N_out_selectedVA=win['N_effective'],
            M0=mom['M0'],mean_eta=mom['m1'],mean_sqrt_eta=mom['mh'],beam_wL_m=channel['wL_m'],
            beam_weff_m=channel['w_eff_m'],beam_weq_m=channel['w_eq_m'],VA_catalog=win['VA'],nu_raw_catalog=win['nu_raw'],
            nu_repo_catalog=42.5*win['nu_raw'],R_asy_catalog=win['K_raw'],W_Bob_variance=win['W'],
            Uniform_xi_eff_selectedVA=ctx['winners']['Uniform']['xi_f'],Uniform_VA_catalog=ctx['winners']['Uniform']['VA'],
            omega_noise=None,omega_noise_status='UNDEFINED_IN_SELECTED_IMPLEMENTATION',source_evidence_class=win['source_evidence_class'],paper_admissible=False))
    if archive is not None:
        archive=Path(archive);archive.mkdir()
        payloads.update({'skr_map.csv':csv_bytes,'skr_map.npz':npz_bytes,'target_effective_protocol.json':meta_bytes,
                         'package_receipt_git_snapshot.json':receipt_raw})
        for name,data in payloads.items():(archive/name).write_bytes(data)
        write(archive/'geometry_contexts_and_winners.json',contexts)
        write(archive/'git_source_manifest.json',dict(commit=REF,source_package_sha256=expected,files=trace,
            extracted_geometry_records='Derived subset of sealed full JSON records;212candidate argmax rechecked without model evaluations'))
    return rows,meta,trace


def statistics(values,center):
    a=np.asarray(values,float)
    if len(a)==0 or not np.isfinite(a).all():raise ValueError('Finite nonempty parameter samples required')
    lo,hi,mean=float(a.min()),float(a.max()),float(a.mean());spread=hi-lo
    ratio=lambda n,d:float(100*n/abs(d)) if d!=0 else None
    return dict(minimum=lo,maximum=hi,mean=mean,population_sd=float(a.std()),absolute_range=spread,center_value=center,
        min_departure_percent_center=ratio(lo-center,center),max_departure_percent_center=ratio(hi-center,center),
        max_abs_departure_percent_center=ratio(max(abs(lo-center),abs(hi-center)),center),
        range_percent_mean=ratio(spread,mean),range_percent_min=ratio(spread,lo))


def assign_bins(values,J,method):
    a=np.asarray(values,float)
    if type(J)is not int or J<1 or not np.isfinite(a).all() or len(a)==0:raise ValueError('Invalid clustering inputs')
    if method not in ('equal_width','equal_frequency'):raise ValueError('Unknown binning method')
    if a.min()==a.max():return np.zeros(len(a),int),np.array([a[0],a[0]])
    edges=np.linspace(a.min(),a.max(),J+1) if method=='equal_width' else np.unique(np.quantile(a,np.linspace(0,1,J+1),method='linear'))
    labels=np.searchsorted(edges[1:-1],a,side='right')
    return labels,edges


def radial_summary(rows,key):
    groups={}
    for r in rows:groups.setdefault(r[key],[]).append(r)
    output=[]
    for value,group in sorted(groups.items()):
        row=dict(group_key=key,group_value=value,grid_points=len(group),radius_min_m=min(r['radial_m'] for r in group),radius_max_m=max(r['radial_m'] for r in group))
        row['distinct_unordered_pairs']=len(group)*(len(group)-1)//2
        for name in ('T_eff','xi_eff_selectedVA','N_out_selectedVA','R_asy_catalog','beam_wL_m'):
            values=[r[name] for r in group];row[name+'_range']=float(np.ptp(values))
            differences=np.abs(np.subtract.outer(values,values))[np.triu_indices(len(values),1)]
            row[name+'_mean']=float(np.mean(values));row[name+'_mean_abs_pairwise_difference']=float(differences.mean()) if len(differences) else None
        output.append(row)
    return output


def cluster_tables(rows,method):
    t=np.array([r['T_eff'] for r in rows]);xi=np.array([r['xi_eff_selectedVA'] for r in rows]);noise=np.array([r['N_out_selectedVA'] for r in rows])
    configs=[];clusters=[];assignments={}
    for J in J_VALUES:
        labels,edges=assign_bins(t,J,method);assignments[J]=labels
        current=[]
        for k in range(len(edges)-1):
            mask=labels==k;n=int(mask.sum())
            ts=statistics(t[mask],float(t[mask].mean())) if n else None
            xs=statistics(xi[mask],float(xi[mask].mean())) if n else None
            ns=statistics(noise[mask],float(noise[mask].mean())) if n else None
            record=dict(method=method,requested_J=J,effective_bins=len(edges)-1,cluster=k,lower_T=edges[k],upper_T=edges[k+1],
                right_endpoint_included=k==len(edges)-2,grid_points=n,T_min=ts['minimum'] if n else None,T_max=ts['maximum'] if n else None,
                T_range_percent_min=ts['range_percent_min'] if n else None,xi_min=xs['minimum'] if n else None,xi_max=xs['maximum'] if n else None,
                xi_absolute_range=xs['absolute_range'] if n else None,xi_range_percent_min=xs['range_percent_min'] if n else None,
                N_out_absolute_range=ns['absolute_range'] if n else None,omega_noise_variation=None,omega_noise_status='UNAVAILABLE',
                empty=n==0,sparse_1_to_9_points=0<n<10)
            clusters.append(record);current.append(record)
        counts=[r['grid_points'] for r in current]
        reconstruction=np.empty_like(t)
        for k in range(len(edges)-1):
            mask=labels==k
            if mask.any():reconstruction[mask]=t[mask].mean()
        mse=float(np.mean((t-reconstruction)**2));variance=float(np.var(t))
        configs.append(dict(method=method,requested_J=J,effective_bins=len(edges)-1,nonempty_bins=sum(n>0 for n in counts),
            empty_bins=sum(n==0 for n in counts),sparse_bins_1_to_9_points=sum(0<n<10 for n in counts),
            min_grid_points=min(counts),median_grid_points=float(np.median(counts)),max_grid_points=max(counts),
            total_grid_points=sum(counts),max_T_range_percent_min=max(r['T_range_percent_min'] for r in current if r['grid_points']),
            max_xi_range_percent_min=max(r['xi_range_percent_min'] for r in current if r['grid_points']),
            max_xi_absolute_range=max(r['xi_absolute_range'] for r in current if r['grid_points']),
            T_spatial_rmse=float(np.sqrt(mse)),T_spatial_variance_explained_percent=100*(1-mse/variance) if variance else None,
            representative_role='Within-bin node mean for spatial quantization diagnostic only; not fed to QKD/finite-size model',
            omega_noise_status='UNAVAILABLE',signal_counts_status='NOT_ESTIMATED_FROM_GRID_POINTS'))
    return configs,clusters,assignments


def csv_file(path,rows):
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)


def plots(output,rows,configurations,assignments):
    plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','DejaVu Serif'],'mathtext.fontset':'stix',
        'font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7,'axes.linewidth':.6,'pdf.fonttype':42})
    output.mkdir(exist_ok=True);x=np.array([r['x_m'] for r in rows]).reshape(51,51)/1000;y=np.array([r['y_m'] for r in rows]).reshape(51,51)/1000
    keys=('T_eff','xi_eff_selectedVA','N_out_selectedVA','R_asy_catalog')
    labels=(r'$T_{\mathrm{eff}}$',r'$\xi_{\mathrm{eff}}$ at selected $V_A$ (SNU)',r'$N_{\mathrm{out}}$ at selected $V_A$ (SNU)',r'$R_{\mathrm{asy}}$ (bits/use; catalog)')
    def save(fig,name):
        for ext in ('pdf','png'):fig.savefig(output/(name+'.'+ext),dpi=600)
        plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(7.16,5.1),layout='constrained')
    for ax,key,label,letter in zip(axes.ravel(),keys,labels,'abcd'):
        image=ax.pcolormesh(x,y,np.array([r[key] for r in rows]).reshape(51,51),shading='nearest',cmap='viridis',rasterized=True)
        cb=fig.colorbar(image,ax=ax,fraction=.045,pad=.03);cb.ax.tick_params(labelsize=6)
        ax.set(xlabel='$x$ (km)',ylabel='$y$ (km)',xlim=(0,2),ylim=(0,2),xticks=[0,1,2],yticks=[0,1,2],aspect='equal')
        ax.set_title('('+letter+') '+label,fontsize=8)
    save(fig,'fig01_spatial_channel_maps')
    radial=radial_summary(rows,'radius2_m2');representatives=sorted({r['radius2_m2']:r for r in rows}.values(),key=lambda r:r['radial_m'])
    fig,axes=plt.subplots(2,2,figsize=(7.16,4.7),layout='constrained')
    for ax,key,label,letter in zip(axes.ravel(),keys,labels,'abcd'):
        ax.plot([r['radial_m']/1000 for r in representatives],[r[key] for r in representatives],color='#0072b2',lw=1.2)
        ax.set(xlabel='Radial distance from HAP projection (km)',ylabel=label);ax.set_title('('+letter+')',fontsize=8)
        ax.grid(alpha=.18,lw=.5);ax.ticklabel_format(axis='y',style='plain',useOffset=False)
    save(fig,'fig02_radial_channel_variation')
    fig,axes=plt.subplots(2,4,figsize=(7.16,4.4),layout='constrained')
    for row,method in enumerate(('equal_width','equal_frequency')):
        for col,J in enumerate((5,10,20,30)):
            lab=assignments[method][J];image=axes[row,col].pcolormesh(x,y,lab.reshape(51,51)/max(1,int(lab.max())),
                shading='nearest',cmap='viridis',vmin=0,vmax=1,rasterized=True)
            ax=axes[row,col];ax.set(xlim=(0,2),ylim=(0,2),aspect='equal',xticks=[0,1,2],yticks=[0,1,2],xlabel='$x$ (km)')
            ax.set_title(f'$J={J}$',fontsize=8)
            if col==0:ax.set_ylabel(('Equal-width' if row==0 else 'Equal-frequency')+'\n$y$ (km)')
    fig.colorbar(image,ax=axes.ravel().tolist(),orientation='horizontal',fraction=.035,pad=.03,
        label=r'Within-panel bin rank (low to high $T_{\mathrm{eff}}$)',ticks=[0,.5,1])
    save(fig,'fig03_channel_clusters')
    fig,axes=plt.subplots(2,2,figsize=(7.16,4.7),layout='constrained')
    for method,color,marker in [('equal_width','#0072b2','o'),('equal_frequency','#d55e00','s')]:
        c=[r for r in configurations if r['method']==method];J=[r['requested_J'] for r in c];name=method.replace('_',' ').title()
        for ax,key in zip(axes.ravel()[:2],('max_T_range_percent_min','max_xi_range_percent_min')):
            ax.plot(J,[r[key] for r in c],color=color,marker=marker,ms=3,label=name)
        axes[1,0].plot(J,[r['median_grid_points'] for r in c],color=color,marker=marker,ms=3,label=name)
        axes[1,0].fill_between(J,[r['min_grid_points'] for r in c],[r['max_grid_points'] for r in c],color=color,alpha=.15)
        axes[1,1].plot(J,[r['empty_bins'] for r in c],color=color,marker=marker,ms=3,label=name+': empty')
        axes[1,1].plot(J,[r['sparse_bins_1_to_9_points'] for r in c],color=color,ls='--',label=name+': 1–9 points')
    for ax,label,letter in zip(axes.ravel(),('Max. within-bin $T$ range / min. (%)',r'Max. within-bin $\xi$ range / min. (%)',
        'Grid points / bin (median; min–max band)','Number of bins'),'abcd'):
        ax.set(xlabel='Requested number of bins $J$',ylabel=label,xticks=[1,5,10,20,30,50]);ax.set_title('('+letter+')',fontsize=8)
        ax.grid(alpha=.18,lw=.5);ax.legend(frameon=False,fontsize=6)
    axes[1,1].yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    save(fig,'fig04_intra_cluster_variation')


def main():
    output=HERE/'output'
    if output.exists():raise FileExistsError('Preserve previous diagnostic output')
    output.mkdir();rows,meta,trace=load_source(output/'source_archive')
    csv_file(output/'grid_positions.csv',rows)
    center=next(r for r in rows if (r['x_m'],r['y_m'])==(1000,1000));stats=[]
    for key in PARAMETERS:
        if key=='omega_noise':stats.append(dict(parameter=key,status='UNAVAILABLE_UNDEFINED_NOISE_OMEGA'));continue
        stats.append(dict(parameter=key,status='AVAILABLE',**statistics([r[key] for r in rows],center[key])))
    csv_file(output/'parameter_statistics.csv',stats)
    selected=[r for r in rows if (r['x_m'],r['y_m']) in [(1000,1000),(0,1000),(2000,1000),(1000,0),(1000,2000),(0,0),(0,2000),(2000,0),(2000,2000)]]
    csv_file(output/'center_edges_corners.csv',selected)
    csv_file(output/'radial_exact_groups.csv',radial_summary(rows,'radius2_m2'))
    csv_file(output/'radial_approximate_10m_bands.csv',radial_summary(rows,'radial_band10m'))
    configurations=[];clusters=[];all_assignments={};grid_clusters=[dict(x_m=r['x_m'],y_m=r['y_m']) for r in rows]
    for method in ('equal_width','equal_frequency'):
        c,cl,assignments=cluster_tables(rows,method);configurations+=c;clusters+=cl;all_assignments[method]=assignments
        for J,lab in assignments.items():
            for record,label in zip(grid_clusters,lab):record[method+'_J'+str(J)]=int(label)
    csv_file(output/'clustering_comparison.csv',configurations);csv_file(output/'cluster_intervals.csv',clusters)
    csv_file(output/'grid_cluster_assignments.csv',grid_clusters)
    t=np.array([r['T_eff'] for r in rows]);hist,edges=np.histogram(t,bins=50)
    csv_file(output/'transmission_histogram.csv',[dict(lower_T=edges[i],upper_T=edges[i+1],grid_points=int(n)) for i,n in enumerate(hist)])
    csv_file(output/'transmission_percentiles.csv',[dict(percentile=p,T_eff=float(np.percentile(t,p))) for p in (0,1,5,10,25,50,75,90,95,99,100)])
    plots(output/'figures',rows,configurations,all_assignments)
    status=dict(status='NUMERICAL_DIAGNOSTIC_COMPLETE',source_commit=REF,native_grid_shape=[51,51],positions=len(rows),exact_radial_groups=294,
        fresh_channel_evaluations=0,fresh_SKR_evaluations=0,clustering_policy='Postprocessing bins only; no security model modification',
        source_setup=meta,omega_noise='UNAVAILABLE: no scalar noise omega defined; not symplecticOmega/sourcew/beamradius',
        finite_size_trajectory_analysis='NOT_RUN: matched Phase6A trajectories missing from this worktree and historical Git path',
        current_055_target='NOT_ANALYZED; this diagnostic is historical receiver0.30m',paper_admissible=False,security_labels_promoted=False,
        formulas=dict(T_eff='mh**2',N_out='(m1-T_eff)*VA+xi_ch*m1+xi_det*M0',xi_eff='N_out/T_eff'),
        sampling='Equal-weight native nodes, not area-integral/signal weights',sparse_definition='1–9 native grid points; not a finite-size criterion',
        source_records=len(trace),software=dict(numpy=np.__version__,matplotlib=matplotlib.__version__))
    write(output/'analysis_status.json',status)
    write(output/'output_manifest.json',{str(p.relative_to(output)).replace('\\','/'):digest(p.read_bytes()) for p in output.rglob('*') if p.is_file() and p.name!='output_manifest.json'})
    print(json.dumps(dict(positions=len(rows),radial_groups=294,configurations=len(configurations),T=statistics(t,center['T_eff'])),indent=2))


if __name__=='__main__':main()
