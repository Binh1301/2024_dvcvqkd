"""Four synchronized scientific GIFs using LCE slot energy and saved CLWC data."""
from pathlib import Path
import argparse
import csv
import gc
import hashlib
import json
import sys
from dataclasses import asdict,replace
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.uav_algorithm_animation import DemoConfig,NAMES,power
from src.uav_lce_comparison import simulate_lce,evaluate_lce_communication,channel_inputs

COLORS=['black','#1256c0','#d52323','#208c3b']
SHORT=['Stationary','Distance-Greedy','Energy-Greedy','EAD']
GIF_NAMES=dict(trajectory='UAV_Trajectory_Comparison.gif',energy='Remaining_Energy_Comparison.gif',
               distance='Distance_to_Center_Comparison.gif',communication='Communication_Time_Comparison.gif')
FPS=10
DEFAULT_CLOUD=ROOT/'results/cloud_panorama_16km_20261115_v2/panorama.npz'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,obj):path.write_bytes((json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())


def load_cloud(path):
    with np.load(path,allow_pickle=False) as data:
        fields={k:data[k] for k in ['clwc_g_m3','attenuation_db','physical_transmittance','x_m','y_m']}
    a=fields['attenuation_db']
    assert a.ndim==2 and a.shape[0]==50 and a.shape[1]>=50
    for k in ['clwc_g_m3','attenuation_db','physical_transmittance']:
        assert fields[k].shape==a.shape and np.isfinite(fields[k]).all(),k
    assert np.all(a>=0) and np.all(fields['clwc_g_m3']>=0)
    np.testing.assert_array_equal(fields['x_m'],(np.arange(a.shape[1])+.5)*40)
    np.testing.assert_array_equal(fields['y_m'],(np.arange(50)+.5)*40)
    np.testing.assert_allclose(fields['physical_transmittance'],10**(-a/10),rtol=1e-15,atol=0)
    assert np.all(fields['physical_transmittance']>0)
    fields['binary']=(a>=.1).astype(np.uint8)
    return fields


def build(out,cloud_path,config,stride):
    if (out/'simulation.npz').exists():raise FileExistsError('Use a new output directory or --render-only')
    out.mkdir(parents=True,exist_ok=True)
    source_digest=sha(cloud_path);fields=load_cloud(cloud_path)
    source_seed=None
    if cloud_path.resolve()==DEFAULT_CLOUD.resolve():
        expected=json.loads((cloud_path.parent/'artifact_hashes.json').read_text())[cloud_path.name]
        if source_digest!=expected:raise ValueError('Saved source cloud checksum changed')
        source_seed=json.loads((cloud_path.parent/'metadata.json').read_text())['config']['seed']
    missions,lce,v_me=simulate_lce(config)
    evaluate_lce_communication(missions,fields['binary'],config,lce)
    T=max(len(m['states'])-1 for m in missions);C=len(missions[0]['records'][0]['q'])
    # All plots use exactly the same frame indices and hold completed states explicitly.
    frame_slots=np.unique(np.r_[np.arange(0,T+1,stride),T]).astype(int)
    arrays=dict(K=np.array([len(m['states'])-1 for m in missions]),frame_slots=frame_slots,
        q=np.empty((4,T+1,2)),remaining=np.empty((4,T+1)),energy=np.zeros((4,T+1)),
        travel=np.empty((4,T+1)),distance=np.empty((4,T+1)),clear_total=np.empty((4,T+1)),
        clear_slot=np.zeros((4,T+1)),hover_s=np.zeros((4,T+1)),flight_s=np.zeros((4,T+1)),
        flight_speed=np.zeros((4,T+1)),active=np.zeros((4,T+1),bool),
        candidate_q=np.full((4,T+1,C,2),np.nan),feasible=np.zeros((4,T+1,C),bool),
        selected=np.full((4,T+1),-1,int))
    for key in ['d','D','E','D_norm','E_norm','S']:arrays['candidate_'+key]=np.full((4,T+1,C),np.nan)
    for alg,m in enumerate(missions):
        K=len(m['states'])-1
        for k in range(T+1):
            state=m['states'][min(k,K)]
            for key in ['q','remaining','travel','distance','clear_total']:arrays[key][alg,k]=state[key]
            arrays['active'][alg,k]=k<K
            if k<=K:
                arrays['energy'][alg,k]=state['energy'];arrays['clear_slot'][alg,k]=state.get('clear_slot',0)
            if 0<k<=K:
                d=float(np.linalg.norm(m['states'][k]['q']-m['states'][k-1]['q']))
                hover,flight,speed=lce.profile(d,config.dt_s)
                arrays['hover_s'][alg,k]=hover;arrays['flight_s'][alg,k]=flight;arrays['flight_speed'][alg,k]=speed
        for k,r in enumerate(m['records']):
            arrays['candidate_q'][alg,k]=r['q'];arrays['feasible'][alg,k]=r['feasible']
            arrays['selected'][alg,k]=-1 if r['selected'] is None else r['selected']
            for key in ['d','D','E','D_norm','E_norm','S']:arrays['candidate_'+key][alg,k]=r[key]
    np.savez_compressed(out/'simulation.npz',**arrays)
    # Save cloud values in this package for exact, portable redraws; never alter input.
    np.savez_compressed(out/'cloud_reference.npz',**fields)
    config_record=dict(simulation=asdict(config),fps=FPS,frame_stride=stride,cloud_source=str(cloud_path),
        cloud_source_sha256=source_digest,cloud_cell_m=40,cloud_units='clwc_g_m3 converted to mg/m3 for display',
        energy_method='Continuous lower convex envelope of inherited P(v) on [0,vmax]',
        profile='Nonnegative collinear speeds; hover first then fly at tangent speed below tangent; constant speed above',
        omitted_physics='Acceleration, turn, takeoff/landing and communication energy; no 2D loitering optimization',
        candidate_rule='Same inherited deterministic 82 proposals for every independent policy',
        tie_rule='Minimum objective within1e-10; smallest heading change then generation index',
        source_power_model='https://arxiv.org/pdf/1804.02238',
        finite_size_evaluation='NOT_RUN_UNDER_DEVELOPMENT',selection_uses_cloud=False,
        cloud_source_seed=source_seed)
    save(out/'configuration.json',config_record)
    save(out/'energy_model.json',dict(tangent_speed_m_s=lce.tangent,tangent_power_w=float(power(lce.tangent)),
        hover_power_w=lce.hover,chord_slope=lce.slope,minimum_power_speed_m_s=v_me,
        envelope_validation=lce.checks,
        interpretation='E_min(d,dt)=dt*LCE(P)(d/dt), attained by saved hover/flight durations within the stated collinear model'))
    summary=dict(missions=[m['summary'] for m in missions],maximum_slots=T,frames=len(frame_slots),
        frame_slots=frame_slots.tolist(),FPS=FPS,playback_seconds=len(frame_slots)/FPS,
        frame_resolution=dict(trajectory=[1200,1200],metrics=[1200,800]),
        finite_size_key_results=None,algorithm_ranking=None,cloud_regenerated=False,
        comparison_scope='Four independent policies, not four interacting UAVs',
        previous_constant_speed_MP4_results_reused=False)
    save(out/'summary.json',summary)
    export_csv(out,arrays,missions,fields,config,lce)
    v=np.linspace(0,config.vmax_m_s,1001)
    np.savetxt(out/'power_lower_convex_envelope.csv',np.c_[v,power(v),lce.average_power(v)],delimiter=',',
        header='speed_m_s,power_w,lower_convex_envelope_w',comments='')
    assert sha(cloud_path)==source_digest
    print(json.dumps(dict(energy_model=json.loads((out/'energy_model.json').read_text()),
                         missions=summary['missions'],frames=len(frame_slots),fps=FPS),indent=2))


def export_csv(out,d,missions,fields,c,lce):
    with (out/'trajectory_metrics.csv').open('w',encoding='utf-8',newline='') as file:
        writer=csv.writer(file);writer.writerow(['algorithm','completed_slot','time_s','x_m','y_m','active_next_slot',
            'remaining_j','completed_slot_energy_j','total_used_j','travel_m','distance_to_center_m',
            'completed_slot_clear_s','accumulated_clear_s','hover_s','flight_s','flight_speed_m_s'])
        for alg,m in enumerate(missions):
            for k in range(d['q'].shape[1]):
                writer.writerow([m['name'],k,k*c.dt_s,*d['q'][alg,k],bool(d['active'][alg,k]),d['remaining'][alg,k],
                    d['energy'][alg,k],c.energy_j-d['remaining'][alg,k],d['travel'][alg,k],d['distance'][alg,k],
                    d['clear_slot'][alg,k],d['clear_total'][alg,k],d['hover_s'][alg,k],d['flight_s'][alg,k],d['flight_speed'][alg,k]])
    with (out/'channel_inputs.csv').open('w',encoding='utf-8',newline='') as file:
        writer=None
        for alg,m in enumerate(missions):
            for k,s in enumerate(m['states']):
                row=dict(algorithm=m['name'],slot=k,time_s=k*c.dt_s,x_m=float(s['q'][0]),y_m=float(s['q'][1]),
                    active_next_slot=k<len(m['states'])-1,**channel_inputs(s['q'],k,fields,c))
                if writer is None:writer=csv.DictWriter(file,fieldnames=list(row));writer.writeheader()
                writer.writerow(row)
    with (out/'candidate_evaluations.csv').open('w',encoding='utf-8',newline='') as file:
        writer=csv.writer(file);writer.writerow(['algorithm','slot','candidate','x_m','y_m','move_m','center_m',
            'E_min_LCE_j','constant_speed_j','feasible','D_norm','E_norm','score','selected'])
        for m in missions:
            for k,r in enumerate(m['records']):
                for j,q in enumerate(r['q']):
                    norms=[float(r[key][j]) if np.isfinite(r[key][j]) else '' for key in ['D_norm','E_norm','S']]
                    writer.writerow([m['name'],k,j,*q,r['d'][j],r['D'][j],r['E'][j],
                        c.dt_s*float(power(r['d'][j]/c.dt_s)),bool(r['feasible'][j]),*norms,j==r['selected']])
    with (out/'final_summary.csv').open('w',encoding='utf-8',newline='') as file:
        rows=[m['summary'] for m in missions];writer=csv.DictWriter(file,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def load_saved(out):
    cfg=json.loads((out/'configuration.json').read_text());c=DemoConfig(**cfg['simulation'])
    with np.load(out/'simulation.npz',allow_pickle=False) as source:d={k:source[k] for k in source.files}
    with np.load(out/'cloud_reference.npz',allow_pickle=False) as source:cloud={k:source[k] for k in source.files}
    return c,d,cloud


def plot_trajectory(out,c,d,cloud):
    fig=plt.figure(figsize=(10,10),dpi=120,facecolor='white')
    ax=fig.add_axes([.10,.24,.69,.69]);cax=fig.add_axes([.82,.24,.025,.69])
    clwc=cloud['clwc_g_m3']*1000;extent_width=clwc.shape[1]*40
    maximum=float(np.ceil(clwc.max()/25)*25)
    im=ax.imshow(clwc,origin='lower',extent=(0,extent_width,0,2000),cmap='Greys',
        vmin=0,vmax=maximum,interpolation='nearest',aspect='equal')
    fig.colorbar(im,cax=cax,label='CLWC (mg/m$^3$)')
    ax.set(xlim=(0,2000),ylim=(0,2000),xticks=[0,500,1000,1500,2000],yticks=[0,500,1000,1500,2000],
           xlabel='x (m)',ylabel='y (m)',aspect='equal')
    ax.tick_params(labelsize=12);ax.xaxis.label.set_size(15);ax.yaxis.label.set_size(15)
    fig.suptitle('UAV Trajectory Comparison',fontsize=17,y=.985)
    ax.plot(*c.initial_xy,marker='s',markersize=13,color='#ffdc00',markeredgecolor='black',linestyle='None',zorder=5)
    ax.plot(*c.center_xy,marker='*',markersize=20,color='red',markeredgecolor='#a52e2e',linestyle='None',zorder=6)
    lines=[ax.plot([],[],color=col,linestyle='--',linewidth=1.9,zorder=4)[0] for col in COLORS]
    points=[ax.plot([],[],marker='o',markersize=7,color=col,markeredgecolor='white',linestyle='None',zorder=7)[0] for col in COLORS]
    handles=[Line2D([],[],marker='s',color='#ffdc00',markeredgecolor='black',linestyle='None',markersize=9,label='Starting Position'),
             Line2D([],[],marker='*',color='red',linestyle='None',markersize=13,label='Center')]
    handles.extend(Line2D([],[],color=col,linestyle='--',marker='o',markersize=5,label=name)
                   for col,name in zip(COLORS,['Stationary','Distance-Greedy','Energy-Greedy','Energy-Aware Distance Greedy']))
    fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.48,.19),ncol=2,fontsize=11,frameon=True)
    status=[fig.text(x,y,'',fontsize=10,color=COLORS[i]) for i,(x,y) in enumerate([(.10,.065),(.52,.065),(.10,.035),(.52,.035)])]
    def update(k):
        t=k*c.dt_s
        im.set_extent((c.wind_x_m_s*t,extent_width+c.wind_x_m_s*t,0,2000))
        ax.set_title(f't = {t:g} s',fontsize=14,pad=10)
        for a in range(4):
            path=d['q'][a,:k+1];lines[a].set_data(path[:,0],path[:,1])
            points[a].set_data([d['q'][a,k,0]],[d['q'][a,k,1]])
            state='Active' if d['active'][a,k] else 'Mission Completed'
            status[a].set_text(f'{SHORT[a]}: {state}')
        return [im,*lines,*points,*status]
    return fig,update


def plot_metric(out,c,d,key):
    specs=dict(energy=('remaining','Remaining Energy (J)','Remaining Energy Comparison'),
        distance=('distance','Distance to Center (m)','Distance to Center Comparison'),
        communication=('clear_total','Accumulated Unblocked Communication Time (s)','Communication Time Comparison'))
    field,ylabel,title=specs[key]
    fig,ax=plt.subplots(figsize=(10,20/3),dpi=120,facecolor='white')
    fig.subplots_adjust(left=.13,right=.97,bottom=.24,top=.90)
    values=d[field];times=np.arange(values.shape[1])*c.dt_s
    ymax=max(1.,float(values.max()))
    ax.set(xlim=(0,times[-1]),ylim=(0,ymax*1.07),xlabel='Time (s)',ylabel=ylabel,title=title)
    ax.grid(color='#d5d5d5',linewidth=.65);ax.ticklabel_format(style='plain',axis='y',useOffset=False)
    lines=[ax.plot([],[],color=col,linewidth=1.8,label=name)[0]
           for col,name in zip(COLORS,['Stationary','Distance-Greedy','Energy-Greedy','Energy-Aware Distance Greedy'])]
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2,fontsize=10,framealpha=.95)
    clock=fig.text(.97,.96,'',ha='right',va='center',fontsize=12)
    def update(k):
        for a,line in enumerate(lines):line.set_data(times[:k+1],values[a,:k+1])
        clock.set_text(f't = {k*c.dt_s:g} s')
        return [*lines,clock]
    return fig,update


def render(out,which='all'):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.labelsize':14,
                         'axes.titlesize':15,'axes.spines.top':True,'axes.spines.right':True})
    c,d,cloud=load_saved(out);slots=d['frame_slots'].astype(int)
    keys=list(GIF_NAMES) if which=='all' else [which]
    receipts=json.loads((out/'render_receipt.json').read_text()) if (out/'render_receipt.json').exists() else {}
    for key in keys:
        fig,update=plot_trajectory(out,c,d,cloud) if key=='trajectory' else plot_metric(out,c,d,key)
        for tag,k in [('first',int(slots[0])),('middle',int(slots[len(slots)//2])),('last',int(slots[-1]))]:
            update(k);fig.savefig(out/f'{key}_{tag}.png',dpi=120,facecolor='white')
        animation=FuncAnimation(fig,update,frames=slots,interval=100,blit=False,repeat=True,cache_frame_data=False)
        target=out/GIF_NAMES[key]
        def progress(i,n):
            if i%50==0:print(f'{key}: {i}/{n} frames',flush=True)
        animation.save(target,writer=PillowWriter(fps=FPS),dpi=120,progress_callback=progress)
        receipts[key]=dict(file=target.name,sha256=sha(target),fps=FPS,frames=len(slots),frame_slots=slots.tolist(),
                           resolution=[1200,1200] if key=='trajectory' else [1200,800])
        save(out/'render_receipt.json',receipts)
        plt.close(fig);del animation;gc.collect()
        print(f'Saved {target.name}',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'results/uav_lce_gif_comparison_20261126')
    parser.add_argument('--cloud-data',type=Path,default=DEFAULT_CLOUD)
    parser.add_argument('--lambda',dest='lambda_energy',type=float,default=1.)
    parser.add_argument('--energy',type=float,default=240000.)
    parser.add_argument('--v-max',type=float,default=35.)
    parser.add_argument('--dt',type=float,default=1.)
    parser.add_argument('--start-x',type=float,default=300.)
    parser.add_argument('--start-y',type=float,default=400.)
    parser.add_argument('--frame-stride',type=int,default=1)
    parser.add_argument('--render-only',action='store_true')
    parser.add_argument('--simulate-only',action='store_true')
    parser.add_argument('--gif',choices=['all',*GIF_NAMES],default='all')
    args=parser.parse_args();out=args.output.resolve()
    if args.frame_stride<1:parser.error('--frame-stride must be positive')
    if not args.render_only:
        config=replace(DemoConfig(),energy_j=args.energy,vmax_m_s=args.v_max,dt_s=args.dt,
            lambda_energy=args.lambda_energy,initial_xy=(args.start_x,args.start_y))
        build(out,args.cloud_data.resolve(),config,args.frame_stride)
    if not args.simulate_only:render(out,args.gif)
