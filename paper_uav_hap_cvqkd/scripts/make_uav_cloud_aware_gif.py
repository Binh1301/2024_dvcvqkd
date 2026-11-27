"""Simulate causal cloud-aware UAV policies, export full CSV/NPZ and scientific GIFs."""
from pathlib import Path
import argparse
import csv
from dataclasses import asdict, replace
import gc
import json
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch
from PIL import Image,ImageColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.uav_algorithm_animation import DemoConfig, cloud_intersection
from src.uav_lce_comparison import channel_inputs
from src.uav_cloud_aware import SavedCloud, simulate_cloud_aware, finish_communication, NAMES
from scripts.make_uav_lce_gifs import load_cloud, sha, save, DEFAULT_CLOUD

COLORS = ['black', '#185ac5', '#c92e35', '#168649']
SHORT = ['Stationary', 'CA Distance Greedy', 'CA Energy Greedy', 'CA Energy-Distance Greedy']
FIVE_COLORS = COLORS + ['#8b3fc5']
FIVE_SHORT = ['Stationary', 'CA-DG', 'CA-EG', 'CA-EDG', 'AEG']
FPS = 10


def scientific_palette():
    """Reserve categorical colors before allocating continuous blue/gray shades."""
    fixed=FIVE_COLORS+['white','#70c88e','#ee929a','#e6a000','#e51b32','#bc2433','#137c40',
                 '#a85a00','#d69b00','#9db7d3','#f5f8fc','#154c79','#cccccc','#555555']
    colors=[ImageColor.getrgb(c) for c in fixed]
    colors.extend((int(v),)*3 for v in np.linspace(0,255,64))
    colors.extend(tuple((np.asarray(plt.get_cmap('Blues')(v)[:3])*255).astype(int)) for v in np.linspace(0,1,128))
    for color in [ImageColor.getrgb(c) for c in fixed[:10]]:
        for alpha in [.25,.5,.75]:colors.append(tuple(np.rint(alpha*np.array(color)+(1-alpha)*255).astype(int)))
    unique=list(dict.fromkeys(colors))[:256]
    unique.extend([(255,255,255)]*(256-len(unique)))
    palette=Image.new('P',(1,1));palette.putpalette([int(v) for color in unique for v in color])
    return palette


class ScientificPillowWriter(PillowWriter):
    """Use PillowWriter rendering with a shared palette that keeps algorithm colors."""
    def finish(self):
        palette=scientific_palette()
        self._frames=[frame.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE) for frame in self._frames]
        # Pillow's palette lookup bins pure white with near-white gray; keep the white canvas exact.
        colors=palette.getpalette()
        for i in range(0,len(colors),3):
            if colors[i:i+3]==[250,250,250]:colors[i:i+3]=[255,255,255]
        for frame in self._frames:frame.putpalette(colors)
        self._frames[0].save(self.outfile,save_all=True,append_images=self._frames[1:],
                             duration=int(1000/self.fps),loop=0,optimize=False)


def write_rows(path, rows):
    rows = iter(rows)
    first = next(rows)
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(first))
        writer.writeheader();writer.writerow(first);writer.writerows(rows)


def build(out, cloud_path, c):
    if (out/'simulation.npz').exists():
        raise FileExistsError('Choose a NEW output directory, or use --render-only')
    out.mkdir(parents=True, exist_ok=True)
    digest = sha(cloud_path)
    if cloud_path.resolve() == DEFAULT_CLOUD.resolve():
        expected = json.loads((cloud_path.parent/'artifact_hashes.json').read_text())[cloud_path.name]
        if digest != expected:raise ValueError('Saved cloud source hash mismatch')
    fields = load_cloud(cloud_path)
    provider = SavedCloud(fields['attenuation_db'], c)
    missions, lce, vme = simulate_cloud_aware(provider, c)
    causal_requests = provider.requested_times.copy()
    finish_communication(missions, fields['attenuation_db'], c, lce)
    T = max(len(m['states'])-1 for m in missions)
    C = len(missions[0]['records'][0]['q'])
    a = dict(K=np.array([len(m['states'])-1 for m in missions]),
             q=np.empty((4,T+1,2)), remaining=np.empty((4,T+1)), distance=np.empty((4,T+1)),
             clear_total=np.empty((4,T+1)), active=np.zeros((4,T+1),bool),
             selected=np.full((4,T+1),-1,int), unconstrained_selected=np.full((4,T+1),-1,int),
             candidate_q=np.full((4,T+1,C,2),np.nan), feasible=np.zeros((4,T+1,C),bool),
             eligible=np.zeros((4,T+1,C),bool), candidate_blockage=np.full((4,T+1,C),255,np.uint8),
             current_blockage=np.zeros((4,T+1),np.uint8), changed=np.zeros((4,T+1),bool))
    for key in ['d','D','E','D_norm','E_norm','S','candidate_attenuation_db']:
        a[key]=np.full((4,T+1,C),np.nan)
    a['mode']=np.full((4,T+1),'MISSION_COMPLETED',dtype='<U24')
    states_rows, candidate_rows, decisions, channels, events = [], [], [], [], []
    for alg,m in enumerate(missions):
        K=len(m['states'])-1
        for k in range(T+1):
            s=m['states'][min(k,K)]
            for key in ['q','remaining','distance','clear_total']:a[key][alg,k]=s[key]
            a['active'][alg,k]=k<K
            # Endpoint status is observed at t_k; selected candidate uses the t_k map too.
            status=SavedCloud(fields['attenuation_db'],c).snapshot(k*c.dt_s).sample(np.array([s['q']]))[0]
            a['current_blockage'][alg,k]=int(status>=.1)
            if k<=K:
                d=0. if k==0 else float(np.linalg.norm(s['q']-m['states'][k-1]['q']))
                hover,flight,speed=(0.,0.,0.) if k==0 else lce.profile(d,c.dt_s)
                ch=channel_inputs(s['q'],k,fields,c)
                row=dict(algorithm=NAMES[alg],slot=k,time_s=k*c.dt_s,x_m=float(s['q'][0]),y_m=float(s['q'][1]),
                    active_next_slot=k<K,remaining_j=s['remaining'],completed_slot_energy_j=s['energy'],
                    move_m=d,distance_to_center_m=s['distance'],travel_m=s['travel'],
                    completed_slot_clear_s=s.get('clear_slot',0.),accumulated_cloud_clear_s=s['clear_total'],
                    hover_s=hover,flight_s=flight,flight_speed_m_s=speed,cloud_blocked=bool(status>=.1))
                states_rows.append(row)
                channels.append(dict(algorithm=NAMES[alg],slot=k,time_s=k*c.dt_s,
                                     x_m=float(s['q'][0]),y_m=float(s['q'][1]),**ch))
        for k,r in enumerate(m['records']):
            for key in ['candidate_q','feasible','eligible','candidate_blockage','d','D','E','D_norm','E_norm','S','candidate_attenuation_db']:
                a[key][alg,k]=r['q' if key=='candidate_q' else key]
            j=r['selected'];u=r['unconstrained_selected']
            a['selected'][alg,k]=-1 if j is None else j
            a['unconstrained_selected'][alg,k]=-1 if u is None else u
            a['mode'][alg,k]=r['selection_mode'];a['changed'][alg,k]=r['cloud_changed_choice']
            dec=dict(algorithm=NAMES[alg],slot=k,decision_time_s=k*c.dt_s,
                feasible_count=int(r['feasible'].sum()),clear_feasible_count=int(r['clear_feasible'].sum()),
                eligible_count=int(r['eligible'].sum()),selection_mode=r['selection_mode'],
                selected_id='' if j is None else j,unfiltered_best_id='' if u is None else u,
                selected_blockage='' if j is None else int(r['candidate_blockage'][j]),
                unfiltered_best_blockage='' if u is None else int(r['candidate_blockage'][u]),
                cloud_changed_choice=r['cloud_changed_choice'],
                extra_distance_vs_unfiltered_m='' if j is None or u is None else float(r['D'][j]-r['D'][u]),
                extra_energy_vs_unfiltered_j='' if j is None or u is None else float(r['E'][j]-r['E'][u]))
            decisions.append(dec)
            if r['cloud_changed_choice']:events.append(dec)
            for i,q in enumerate(r['q']):
                row=dict(algorithm=NAMES[alg],slot=k,time_s=k*c.dt_s,candidate_id=i,x_m=float(q[0]),y_m=float(q[1]),
                    move_m=float(r['d'][i]),center_distance_m=float(r['D'][i]),energy_LCE_j=float(r['E'][i]),
                    physical_feasible=bool(r['feasible'][i]),cloud_blockage=int(r['candidate_blockage'][i]),
                    attenuation_db='' if not r['feasible'][i] else float(r['candidate_attenuation_db'][i]),
                    eligible=bool(r['eligible'][i]),selected=i==j,unfiltered_best=i==u,selection_mode=r['selection_mode'])
                for key in ['D_norm','E_norm','S']:row[key]='' if not np.isfinite(r[key][i]) else float(r[key][i])
                candidate_rows.append(row)
    np.savez_compressed(out/'simulation.npz',**a)
    np.savez_compressed(out/'cloud_reference.npz',**fields)
    for name,rows in [('trajectory_metrics.csv',states_rows),('candidate_evaluations.csv',candidate_rows),
                      ('decisions.csv',decisions),('channel_inputs.csv',channels),('final_summary.csv',[m['summary'] for m in missions])]:
        write_rows(out/name,rows)
    # Exact saved events only; no hand-created trajectories or cloud edits.
    write_rows(out/'avoidance_events.csv',events) if events else (out/'avoidance_events.csv').write_text('algorithm,slot\n')
    save(out/'configuration.json',dict(simulation=asdict(c),cloud_source=str(cloud_path),cloud_source_sha256=digest,
        selection_uses_cloud=True,lookahead=False,threshold_db=.1,selection_map_time='t_k, never t_(k+1)',
        candidate_count=C,candidate_domain='Inherited finite 82-proposal set; not the continuum of all positions',
        cloud_cell_m=40,physical_wind_x_m_s=c.wind_x_m_s,
        cloud_geometry='Same 2km screen and HAP-ray projection as previous LCE simulation',
        normalization='Min-max over eligible clear-first/fallback set; zero range0',
        tie_rule='Same objective tolerance1e-10, heading persistence then candidate index',
        energy_model='Unchanged rotary-wing LCE; nonnegative collinear hover-first/tangent-flight profile',
        finite_size_key_evaluation='NOT_RUN',qkd_clear_label='Diagnostic cloud gate only, not security validation'))
    save(out/'energy_model.json',dict(tangent_m_s=lce.tangent,v_me_m_s=vme,hover_power_w=lce.hover,checks=lce.checks))
    save(out/'causal_access.json',dict(requested_times_s=causal_requests,
        expected_times_s=[k*c.dt_s for m in missions for k in range(len(m['records']))],
        postprocessing_separate=True,lookahead=False))
    summary=dict(missions=[m['summary'] for m in missions],maximum_slot=T,avoidance_events=len(events),
        selection_violations=sum(int(alg>0 and r['selected'] is not None and r['clear_feasible'].any()
            and r['candidate_blockage'][r['selected']]!=0) for alg,m in enumerate(missions) for r in m['records']),
        fallback_slots=sum(r['selection_mode']=='FALLBACK_ALL' for m in missions[1:] for r in m['records']),
        illustrative_threshold_db=.1,finite_size_key_results=None,cloud_regenerated=False)
    save(out/'summary.json',summary)
    assert sha(cloud_path)==digest
    print(json.dumps(summary,indent=2),flush=True)


def load_saved(out):
    c=DemoConfig(**json.loads((out/'configuration.json').read_text())['simulation'])
    with np.load(out/'simulation.npz',allow_pickle=False) as d:a={k:d[k] for k in d.files}
    with np.load(out/'cloud_reference.npz',allow_pickle=False) as d:cloud={k:d[k] for k in d.files}
    return c,a,cloud


def cloud_extent(c,cloud,t):
    """Saved physical screen pixels projected onto UAV x,y; no interpolation."""
    alpha=(c.cloud_screen_altitude_m-c.uav_altitude_m)/(c.hap_altitude_m-c.uav_altitude_m)
    scale=1-alpha
    if cloud['clwc_g_m3'].ndim==3:
        # Temporal frames already contain physical advection and wrapping.
        return (-alpha*c.center_xy[0]/scale,(c.side_m-alpha*c.center_xy[0])/scale,
                -alpha*c.center_xy[1]/scale,(c.side_m-alpha*c.center_xy[1])/scale)
    return ((c.wind_x_m_s*t-alpha*c.center_xy[0])/scale,
            (cloud['attenuation_db'].shape[1]*40+c.wind_x_m_s*t-alpha*c.center_xy[0])/scale,
            -alpha*c.center_xy[1]/scale,(2000-alpha*c.center_xy[1])/scale)


def plot_comparison(c,a,cloud,names=SHORT,colors=COLORS):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
    five=len(names)==5
    prediction='candidate_predicted_blockage' in a
    fig=plt.figure(figsize=(16,16 if five else 11),dpi=100,facecolor='white')
    panels=[];images=[]
    bmap=ListedColormap(['#f5f8fc','#9db7d3'])
    norm=BoundaryNorm([-.5,.5,1.5],2)
    dynamic=cloud['clwc_g_m3'].ndim==3
    initial_clwc=cloud['clwc_g_m3'][0] if dynamic else cloud['clwc_g_m3']
    initial_binary=cloud['binary'][0] if dynamic else cloud['binary']
    maximum=float(np.ceil(cloud['clwc_g_m3'].max()*1000/25)*25) if dynamic else 300
    for alg in range(len(names)):
        col,row=alg%2,alg//2
        left=.043+col*.50;bottom=(.713-row*.31) if five else (.575-row*.445)
        main=fig.add_axes([left,bottom,.23 if five else .265,.215 if five else .32])
        zoom=fig.add_axes([left+.30,bottom+(.07 if five else .10),.145,.16 if five else .21])
        ext=cloud_extent(c,cloud,0)
        im=main.imshow(initial_clwc*1000,origin='lower',extent=ext,interpolation='nearest',
                       cmap='Blues' if dynamic else 'Greys',vmin=0,vmax=maximum,aspect='equal')
        bim=zoom.imshow(initial_binary,origin='lower',extent=ext,interpolation='nearest',cmap=bmap,norm=norm,aspect='equal')
        images.append(im)
        main.set(xlim=(0,2000),ylim=(0,2000),xlabel='x (m)',ylabel='y (m)',
                 xticks=[0,500,1000,1500,2000],yticks=[0,500,1000,1500,2000])
        main.tick_params(labelsize=9)
        main.set_title(names[alg],fontsize=12,color=colors[alg],pad=8)
        zoom.set_title('Arrival mask / candidates' if prediction else 'Binary map / candidates',fontsize=9,pad=6)
        if prediction and alg==0:
            main.annotate('',xy=(.58,.94),xytext=(.88,.94),xycoords='axes fraction',
                          arrowprops=dict(arrowstyle='->',color='black'))
            main.text(.73,.96,'5 m/s',transform=main.transAxes,ha='center',fontsize=8)
        zoom.tick_params(labelsize=7)
        main.plot(*c.initial_xy,marker='s',markersize=7,color='black' if dynamic else '#ffdc00',markeredgecolor='black',zorder=6)
        main.plot(*c.center_xy,marker='*',markersize=12,color='#e51b32',markeredgecolor='white',zorder=6)
        path,=main.plot([],[],'--',color=colors[alg],linewidth=1.5,zorder=4)
        point,=main.plot([],[],marker='o',color=colors[alg],markeredgecolor='white',markersize=6,zorder=7)
        motion=Circle((0,0),c.vmax_m_s*c.dt_s,fill=False,edgecolor='#8c6c00',linewidth=1.5,zorder=5)
        main.add_patch(motion)
        radius=Circle((0,0),c.vmax_m_s*c.dt_s,fill=False,edgecolor='#555555',linestyle='--',linewidth=1,zorder=5)
        zoom.add_patch(radius)
        clear=zoom.scatter([],[],s=15,color='#70c88e' if dynamic else '#16a34a',edgecolors='white',linewidths=.25,zorder=6)
        blocked=zoom.scatter([],[],s=15,color='#ee929a' if dynamic else '#e12d3d',edgecolors='white',linewidths=.25,zorder=6)
        current,=zoom.plot([],[],marker='+',color='black',markersize=11,markeredgewidth=1.5,linestyle='None',zorder=8)
        best,=zoom.plot([],[],marker='x',color='#4a4a4a',markersize=9,linestyle='None',zorder=8)
        ring,=zoom.plot([],[],marker='o',markerfacecolor='none',markeredgecolor='#e6a000',markeredgewidth=2.4,
                        markersize=13,linestyle='None',zorder=9)
        leg,=zoom.plot([],[],color='#d69b00',linewidth=1,zorder=5)
        info=fig.text(left,bottom-(.032 if five else .052),'',fontsize=10,va='top')
        qkd=fig.text(left+.30,bottom+(.045 if five else .068),'',fontsize=10,weight='bold')
        mode=fig.text(left+.30,bottom+(.016 if five else .027),'',fontsize=9)
        event=fig.text(left+.30,bottom-.014,'',fontsize=9,color='#a85a00',weight='bold')
        panels.append((main,zoom,im,bim,path,point,motion,radius,clear,blocked,current,best,ring,leg,info,qkd,mode,event))
    if five:
        adaptive_ax=fig.add_axes([.58,.15,.36,.17])
        adaptive_ax.set(xlim=(0,(a['q'].shape[1]-1)*c.dt_s),ylim=(0,10.5),
                        xlabel='Decision time (s)',ylabel=r'$\lambda_k$',title='AEG energy adaptation')
        adaptive_ax.grid(color='#dddddd',lw=.5)
        adaptive_line,=adaptive_ax.plot([],[],color=colors[4],lw=1.7)
        adaptive_text=fig.text(.58,.105,'',fontsize=10)
    cax=fig.add_axes([.34,.973 if five else .959,.32,.008 if five else .011])
    cb=fig.colorbar(images[0],cax=cax,orientation='horizontal',ticks=None if dynamic else [0,100,200,300])
    if five:fig.text(.68,.977,'CLWC (mg/m$^3$)',fontsize=9,va='center')
    else:cb.set_label('CLWC along HAP rays (mg/m$^3$)',fontsize=10,labelpad=2)
    clock=fig.text(.5,.997 if five else .990,'',ha='center',va='top',fontsize=13)
    handles=[Line2D([],[],marker='o',color='#70c88e' if dynamic else '#16a34a',linestyle='None',label='Predicted Clear' if prediction else 'Clear candidate'),
        Line2D([],[],marker='o',color='#ee929a' if dynamic else '#e12d3d',linestyle='None',label='Predicted Blocked' if prediction else 'Blocked candidate'),
        Line2D([],[],marker='o',markerfacecolor='none',color='#e6a000',linestyle='None',label='Selected'),
        Line2D([],[],marker='x',color='#4a4a4a',linestyle='None',label='Best without cloud filter'),
        Patch(facecolor='#9db7d3',label='Binary blocked'),
        Line2D([],[],marker='*',color='#e51b32',linestyle='None',label='Center')]
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.017 if five else .028),ncol=6,fontsize=9,frameon=False)
    footer=('One-step: 1 s, -5 m  |  Current/Pred: 0 clear, 1 blocked  |  Actual arrival rechecked; finite-size key pending'
            if prediction else 'Current mask only  |  Wind: left, 5 m/s  |  Endpoint clear-time proxy; finite-size key pending'
            if dynamic else 'Current map only  |  Physical wind: left, 5 m/s  |  0.1 dB cloud gate; finite-size QKD pending')
    fig.text(.5,.004 if five else .015,footer,
             ha='center',fontsize=9,color='#555555')
    def update(k):
        k=int(k);t=k*c.dt_s;ext=cloud_extent(c,cloud,t)
        clock.set_text(f'{cloud.get("scenario_label", "Cloud-aware UAV selection")}   |   t = {t:g} s')
        for alg,parts in enumerate(panels):
            main,zoom,im,bim,path,point,motion,radius,clear,blocked,current,best,ring,leg,info,qkd,mode,event=parts
            im.set_extent(ext);bim.set_extent(ext)
            if dynamic:
                im.set_data(cloud['clwc_g_m3'][k]*1000);bim.set_data(cloud['binary'][k])
            if prediction:
                # Tile the existing periodic mask, then translate its cell rectangles by exactly v*dt.
                alpha=(c.cloud_screen_altitude_m-c.uav_altitude_m)/(c.hap_altitude_m-c.uav_altitude_m)
                scale=1-alpha;shift=c.wind_x_m_s*c.dt_s
                bim.set_data(np.tile(cloud['binary'][k],(3,3)))
                bim.set_extent(((-c.side_m+shift-alpha*c.center_xy[0])/scale,
                    (2*c.side_m+shift-alpha*c.center_xy[0])/scale,
                    (-c.side_m-alpha*c.center_xy[1])/scale,(2*c.side_m-alpha*c.center_xy[1])/scale))
            q=a['q'][alg,k];history=a['q'][alg,:k+1]
            path.set_data(history[:,0],history[:,1]);point.set_data([q[0]],[q[1]])
            motion.center=tuple(q);radius.center=tuple(q)
            half=55.;zoom.set(xlim=(q[0]-half,q[0]+half),ylim=(q[1]-half,q[1]+half))
            current.set_data([q[0]],[q[1]])
            valid=a['feasible'][alg,k]
            r=a['candidate_q'][alg,k];b=a['candidate_predicted_blockage' if prediction else 'candidate_blockage'][alg,k]
            clear.set_offsets(r[valid&(b==0)].reshape(-1,2));blocked.set_offsets(r[valid&(b==1)].reshape(-1,2))
            j=int(a['selected'][alg,k]);u=int(a['unconstrained_selected'][alg,k])
            ring.set_data([r[j,0]],[r[j,1]]) if j>=0 else ring.set_data([],[])
            best.set_data([r[u,0]],[r[u,1]]) if u>=0 and alg else best.set_data([],[])
            leg.set_data([q[0],r[j,0]],[q[1],r[j,1]]) if j>=0 else leg.set_data([],[])
            active=bool(a['active'][alg,k]);count=int((valid&(b==0)).sum());total=int(valid.sum())
            info.set_text(f'E = {a["remaining"][alg,k]/1000:6.1f} kJ     D = {a["distance"][alg,k]:6.1f} m\n'
                          f'Accumulated cloud-clear time = {a["clear_total"][alg,k]:.1f} s')
            blocked_now=bool(a['current_blockage'][alg,k])
            qkd.set_text(('BLOCKED' if blocked_now else 'CLEAR') if dynamic else ('QKD Blocked*' if blocked_now else 'QKD Clear*'))
            qkd.set_color('#bc2433' if blocked_now else '#137c40')
            mode.set_text(('MISSION COMPLETED' if dynamic else 'Mission Completed') if not active else 'Hover baseline' if alg==0 else
                          f'Clear-only: {count}/{total}' if count else f'Fallback: {total} blocked')
            if active and a['changed'][alg,k]:
                if alg==1:label='Avoidance: farther from center'
                elif alg==2:label='Avoidance: blocked energy-best rejected'
                else:label='Avoidance: blocked best rejected'
                event.set_text(label)
            else:event.set_text('')
            if prediction:
                qkd.set_text('UAV now: '+('BLOCKED' if blocked_now else 'CLEAR'))
                mode.set_fontsize(8)
                if active and j>=0:
                    mode.set_text(f'Chosen current/pred: {a["candidate_blockage"][alg,k,j]}/{b[j]}\n'
                                  f'Pred-clear: {count}/{total}'+(' (hover only)' if alg==0 else ''))
                if active and a['changed'][alg,k]:event.set_text('Predicted blocked best rejected')
        if five:
            indices=np.arange(min(k+1,int(a['K'][4])))
            adaptive_line.set_data(indices*c.dt_s,a['lambda'][4,indices])
            index=min(k,int(a['K'][4]))
            adaptive_text.set_text(f'Remaining fraction: {a["remaining"][4,index]/c.energy_j:.3f}\n'
                                   'Weight computed before each action')
        return [clock]
    return fig,update


def render(out,preview_only=False,which='all'):
    c,a,cloud=load_saved(out)
    fig,update=plot_comparison(c,a,cloud)
    events=np.argwhere(a['changed'])
    priority=[(int(alg),int(k)) for alg,k in events if alg==1] or [(int(alg),int(k)) for alg,k in events]
    event_slot=priority[0][1] if priority else 0
    for name,k in [('first',0),('avoidance',event_slot),('last',a['q'].shape[1]-1)]:
        update(k);fig.savefig(out/f'preview_{name}.png',dpi=100)
    if preview_only:plt.close(fig);return
    receipts=json.loads((out/'render_receipt.json').read_text()) if (out/'render_receipt.json').exists() else {}
    full=np.arange(a['q'].shape[1],dtype=int)
    # Only playback slows down around a recorded event; selection itself has no lookahead.
    focus=np.repeat(np.arange(max(0,event_slot-8),min(len(full),event_slot+9)),3)
    for name,slots in [('UAV_Cloud_Aware_Comparison.gif',full),('Cloud_Avoidance_Decision_Closeup.gif',focus)]:
        if which=='comparison' and name!='UAV_Cloud_Aware_Comparison.gif':continue
        if which=='avoidance' and name!='Cloud_Avoidance_Decision_Closeup.gif':continue
        animation=FuncAnimation(fig,update,frames=slots,interval=100,blit=False,cache_frame_data=False)
        def progress(i,n):
            if i%40==0:print(f'{name}: {i}/{n}',flush=True)
        animation.save(out/name,writer=PillowWriter(fps=FPS),dpi=100,progress_callback=progress)
        receipts[name]=dict(sha256=sha(out/name),source_frame_slots=slots.tolist(),fps=FPS,
                            resolution=[1600,1100],focus_event_slot=event_slot)
        del animation;gc.collect()
        save(out/'render_receipt.json',receipts)
    plt.close(fig)


def build_binary_experiment(out,signals_per_slot=None):
    """Extend the existing simulator using Algorithm1 and raw-Gaussian masks."""
    from src.ibrahim_cloud import CloudConfig,gaussian_sequence,fixed_coverage_masks,motion_diagnostic
    from src.ibrahim_continuous_attenuation import gaussian_to_clwc,specific_attenuation_db_km,path_attenuation_db,transmittance_from_db
    from src.uav_cloud_aware import BinaryCloudSequence,finish_binary_communication
    if (out/'data/cloud_fields.npz').exists():raise FileExistsError('Use a NEW experiment output directory')
    for folder in ['cloud_field','trajectory','metrics','data','figures','config','logs']:(out/folder).mkdir(parents=True,exist_ok=True)
    settings=json.loads((ROOT/'configs/cloud_avoidance_experiment.json').read_text())
    base=json.loads((ROOT/settings['cloud_config']).read_text())
    cc=CloudConfig(**base['simulation'])
    c=replace(DemoConfig(),lambda_energy=settings['lambda_energy'])
    assert cc.dt_s==c.dt_s==1. and cc.width_m==cc.height_m==c.side_m==2000.
    assert cc.vx_m_s==c.wind_x_m_s==-5. and cc.vy_m_s==0.
    if signals_per_slot is None:signals_per_slot=settings['signals_per_slot']
    if signals_per_slot is not None and (type(signals_per_slot) is not int or signals_per_slot<=0):
        raise ValueError('signals_per_slot must be a positive integer or unspecified')
    fields=gaussian_sequence(cc)
    targets=[s['target_coverage'] for s in settings['scenarios']]
    thresholds,masks=fixed_coverage_masks(fields['raw_noise'],targets)
    physical=json.loads((ROOT/settings['continuous_config']).read_text())
    reference=next(s for s in physical['scenarios'] if s['name']==physical['primary_scenario'])
    # Algorithm1 supplies relative blurred thickness, not calibrated LWC; retain the existing L0 scale.
    gamma_clwc=0.
    clwc=gaussian_to_clwc(fields['intensity'],reference['l0_g_m3'],gamma_clwc)
    attenuation=path_attenuation_db(specific_attenuation_db_km(clwc,reference['droplet_cm3'],physical['wavelength_nm']),reference['thickness_km'],0.)
    transmittance=transmittance_from_db(attenuation)
    np.savez_compressed(out/'data/cloud_fields.npz',gaussian=fields['raw_noise'],blurred_noise=fields['blurred_noise'],
        relative_thickness=fields['intensity'],clwc_g_m3=clwc,attenuation_db=attenuation,
        physical_transmittance=transmittance,masks=masks,thresholds=thresholds,targets=np.array(targets),
        x_m=(np.arange(cc.nx)+.5)*cc.width_m/cc.nx,y_m=(np.arange(cc.ny)+.5)*cc.height_m/cc.ny,
        cloud_layer_thickness_km=np.array(reference['thickness_km']))
    statistics=[];trajectory_rows=[];candidate_rows=[];summaries=[];channel_rows=[];access={};decisions=[]
    for si,scenario in enumerate(settings['scenarios']):
        name=scenario['name'];provider=BinaryCloudSequence(masks[si],attenuation,c)
        missions,lce,vme=simulate_cloud_aware(provider,c)
        decision_access=provider.requested_times.copy()
        finish_binary_communication(missions,provider,c,signals_per_slot)
        access[name]=dict(decision_times_s=decision_access,
            expected_decision_times_s=[k*c.dt_s for m in missions for k in range(len(m['records']))])
        T=max(len(m['states'])-1 for m in missions);C=len(missions[0]['records'][0]['q'])
        a=dict(K=np.array([len(m['states'])-1 for m in missions]),q=np.empty((4,T+1,2)),
            remaining=np.empty((4,T+1)),distance=np.empty((4,T+1)),energy=np.zeros((4,T+1)),
            clear_slot=np.zeros((4,T+1)),clear_total=np.empty((4,T+1)),active=np.zeros((4,T+1),bool),
            current_blockage=np.zeros((4,T+1),np.uint8),changed=np.zeros((4,T+1),bool),
            selected=np.full((4,T+1),-1,int),unconstrained_selected=np.full((4,T+1),-1,int),
            candidate_q=np.full((4,T+1,C,2),np.nan),candidate_blockage=np.full((4,T+1,C),255,np.uint8),
            feasible=np.zeros((4,T+1,C),bool),eligible=np.zeros((4,T+1,C),bool),
            mode=np.full((4,T+1),'MISSION_COMPLETED',dtype='<U24'))
        for key in ['d','D','E','D_norm','E_norm','S','candidate_attenuation_db']:a[key]=np.full((4,T+1,C),np.nan)
        for alg,m in enumerate(missions):
            K=len(m['states'])-1
            for k in range(T+1):
                state=m['states'][min(k,K)]
                for key in ['q','remaining','distance','clear_total']:a[key][alg,k]=state[key]
                a['active'][alg,k]=k<K
                a['current_blockage'][alg,k]=provider.snapshot(k*c.dt_s).sample_blockage(np.array([state['q']]))[0]
                if k<=K:
                    a['energy'][alg,k]=state['energy'];a['clear_slot'][alg,k]=state['clear_slot']
                    prev=m['records'][k-1] if k else None
                    candidate_clear='' if not k else int(prev['candidate_blockage'][prev['selected']]==0)
                    move=0. if not k else float(np.linalg.norm(state['q']-m['states'][k-1]['q']))
                    hover,flight,speed=(0.,0.,0.) if not k else lce.profile(move,c.dt_s)
                    iy,ix=provider.snapshot(k*c.dt_s).indices(np.array([state['q']]))
                    liquid=float(clwc[k,iy[0],ix[0]]);A=float(attenuation[k,iy[0],ix[0]]);physical_T=float(transmittance[k,iy[0],ix[0]])
                    x,y=state['q'];screen=cloud_intersection(state['q'],c);h=float(np.linalg.norm(state['q']-c.center_xy));dz=c.hap_altitude_m-c.uav_altitude_m
                    row=dict(scenario=name,algorithm=NAMES[alg],time_slot=k,time_seconds=k*c.dt_s,x=float(x),y=float(y),
                        movement_distance=move,distance_to_center=state['distance'],propulsion_energy=state['energy'],
                        remaining_energy=state['remaining'],candidate_clear_at_decision=candidate_clear,
                        actual_link_blocked=state['actual_link_blocked'],qkd_available=state['qkd_available'],
                        valid_communication_time=state['clear_slot'],accumulated_clear_time=state['clear_total'],
                        valid_signals='' if state['valid_signals'] is None else state['valid_signals'],
                        pe_update_allowed=state['data_collection_allowed'],key_data_update_allowed=state['data_collection_allowed'],
                        active_next_slot=k<K,hover_s=hover,flight_s=flight,flight_speed_m_s=speed)
                    trajectory_rows.append(row)
                    channel_rows.append(dict(scenario=name,algorithm=NAMES[alg],time_slot=k,time_seconds=k*c.dt_s,
                        x=float(x),y=float(y),intersection_x=float(screen[0]),intersection_y=float(screen[1]),
                        grid_ix=int(ix[0]),grid_iy=int(iy[0]),CLWC_g_m3=liquid,relative_thickness=float(fields['intensity'][k,iy[0],ix[0]]),
                        cloud_thickness_km=reference['thickness_km'],cloud_attenuation_db=A,cloud_transmittance=physical_T,
                        binary_blocked=state['actual_link_blocked'],qkd_available=state['qkd_available'],
                        link_distance_m=float(np.hypot(h,dz)),zenith_deg=float(np.degrees(np.arctan2(h,dz))),
                        valid_signals=row['valid_signals'],clear_channel_pdf='',total_transmittance='',cluster_id='',finite_size_key_bits='',
                        channel_status='PENDING_VALIDATED_CLEAR_CHANNEL_AND_FINITE_SIZE_METHOD'))
            for k,r in enumerate(m['records']):
                for key in ['candidate_q','feasible','eligible','candidate_blockage','d','D','E','D_norm','E_norm','S','candidate_attenuation_db']:
                    a[key][alg,k]=r['q' if key=='candidate_q' else key]
                j,u=r['selected'],r['unconstrained_selected']
                a['selected'][alg,k]=-1 if j is None else j;a['unconstrained_selected'][alg,k]=-1 if u is None else u
                a['mode'][alg,k]=r['selection_mode'];a['changed'][alg,k]=r['cloud_changed_choice']
                decisions.append(dict(scenario=name,algorithm=NAMES[alg],time_slot=k,feasible_count=int(r['feasible'].sum()),
                    clear_count=int(r['clear_feasible'].sum()),eligible_count=int(r['eligible'].sum()),
                    selection_mode=r['selection_mode'],selected_id='' if j is None else j,
                    cloud_changed_choice=r['cloud_changed_choice']))
                for i,q in enumerate(r['q']):
                    candidate_rows.append(dict(scenario=name,algorithm=NAMES[alg],time_slot=k,candidate_id=i,
                        candidate_x=float(q[0]),candidate_y=float(q[1]),movement_distance=float(r['d'][i]),
                        distance_to_center=float(r['D'][i]),propulsion_energy=float(r['E'][i]),
                        normalized_distance='' if not np.isfinite(r['D_norm'][i]) else float(r['D_norm'][i]),
                        normalized_energy='' if not np.isfinite(r['E_norm'][i]) else float(r['E_norm'][i]),
                        score='' if not np.isfinite(r['S'][i]) else float(r['S'][i]),
                        candidate_blocked='' if not r['feasible'][i] else int(r['candidate_blockage'][i]),
                        candidate_selected=i==j,physical_feasible=bool(r['feasible'][i]),eligible=bool(r['eligible'][i]),
                        attenuation_db='' if not r['feasible'][i] else float(r['candidate_attenuation_db'][i]),
                        selection_mode=r['selection_mode']))
            s=m['summary']
            summaries.append(dict(scenario=name,algorithm=NAMES[alg],mission_duration=s['operational_time_s'],total_slots=K,
                total_energy=s['energy_used_j'],remaining_energy=s['remaining_j'],total_travel_distance=s['travel_m'],
                average_distance_to_center=s['mean_center_distance_m'],blocked_slots=s['blocked_slots'],clear_slots=s['clear_slots'],
                blockage_ratio=s['blockage_ratio'],accumulated_clear_time=s['unblocked_time_s'],
                valid_signals='' if s['valid_signals'] is None else s['valid_signals']))
        np.savez_compressed(out/f'data/{name}_simulation.npz',**a)
        for k in range(len(clwc)):
            coverage=float(masks[si,k].mean())
            statistics.append(dict(scenario=name,time_slot=k,time_seconds=k*c.dt_s,target_cloud_coverage=scenario['target_coverage'],
                actual_cloud_coverage=coverage,mean_CLWC=float(clwc[k].mean()),max_CLWC=float(clwc[k].max()),
                blocked_area_fraction=coverage,gaussian_threshold=float(thresholds[si])))
    for filename,rows in [('cloud_statistics.csv',statistics),('uav_trajectory.csv',trajectory_rows),
                          ('algorithm_summary.csv',summaries),('candidate_decisions.csv',candidate_rows),
                          ('channel_inputs.csv',channel_rows),('decisions.csv',decisions)]:write_rows(out/'data'/filename,rows)
    source_paths=[settings['cloud_config'],settings['continuous_config'],'configs/cloud_avoidance_experiment.json']
    save(out/'config/simulation_config.json',dict(experiment=settings,cloud=asdict(cc),uav=asdict(c),
        gaussian_thresholds=dict(zip([s['name'] for s in settings['scenarios']],thresholds.tolist())),
        clwc_gamma_fixed=gamma_clwc,physical_reference=reference,wavelength_nm=physical['wavelength_nm'],
        signals_per_slot=signals_per_slot,signal_rate_status='PENDING_NOT_CONFIGURED' if signals_per_slot is None else 'USER_CONFIGURED',
        input_hashes={p:sha(ROOT/p) for p in source_paths},finite_size_key_evaluation='NOT_RUN'))
    save(out/'config/random_seed.json',dict(seed=cc.seed,bit_generator='PCG64',shared_Gaussian_realization=True,
                                         only_scenario_difference='Fixed raw-Gaussian quantile threshold'))
    save(out/'logs/causal_access.json',access)
    save(out/'logs/motion_diagnostic.json',motion_diagnostic(cc))
    coverage_summary={s['name']:dict(target=s['target_coverage'],threshold=float(thresholds[i]),
        initial=float(masks[i,0].mean()),at_300=float(masks[i,300].mean()),at_1000=float(masks[i,1000].mean()),
        mean=float(masks[i].mean()),minimum=float(masks[i].mean(axis=(1,2)).min()),maximum=float(masks[i].mean(axis=(1,2)).max()))
        for i,s in enumerate(settings['scenarios'])}
    save(out/'logs/summary.json',dict(coverage=coverage_summary,algorithms=summaries,
        candidate_rows=len(candidate_rows),finite_size_key_results=None,cloud_regenerated_with_existing_Algorithm1=True))
    text=json.dumps(dict(coverage=coverage_summary,algorithms=summaries),indent=2)
    (out/'logs/simulation.log').write_text(text+'\n',encoding='utf-8');print(text,flush=True)


def load_binary_experiment(out):
    cfg=json.loads((out/'config/simulation_config.json').read_text())
    c=DemoConfig(**cfg['uav'])
    cloud_path=ROOT/cfg['cloud_source'] if 'cloud_source' in cfg else out/'data/cloud_fields.npz'
    if 'cloud_sha256' in cfg and sha(cloud_path)!=cfg['cloud_sha256']:raise ValueError('Saved cloud identity changed')
    with np.load(cloud_path,allow_pickle=False) as f:fields={key:f[key] for key in f.files}
    arrays=[]
    for s in cfg['experiment']['scenarios']:
        with np.load(out/f'data/{s["name"]}_simulation.npz',allow_pickle=False) as f:arrays.append({key:f[key] for key in f.files})
    T=max(a['q'].shape[1]-1 for a in arrays)
    for si,a in enumerate(arrays):
        original=a['q'].shape[1]
        if original<T+1:
            for key,v in list(a.items()):
                if key=='K':continue
                tail=np.repeat(v[:,-1:],T+1-original,axis=1)
                if key in ['energy','clear_slot','active','changed','feasible','eligible']:tail[:]=0
                elif key in ['selected','unconstrained_selected']:tail[:]=-1
                elif key=='mode':tail[:]='MISSION_COMPLETED'
                elif key=='candidate_blockage':tail[:]=255
                elif key in ['candidate_q','d','D','E','D_norm','E_norm','S','candidate_attenuation_db']:tail[:]=np.nan
                a[key]=np.concatenate([v,tail],axis=1)
            from src.uav_cloud_aware import BinaryCloudSequence
            provider=BinaryCloudSequence(fields['masks'][si],fields['attenuation_db'],c)
            for k in range(original,T+1):a['current_blockage'][:,k]=provider.snapshot(k*c.dt_s).sample_blockage(a['q'][:,k])
    slots=np.unique(np.r_[np.arange(0,T+1,cfg['experiment']['trajectory_animation_stride']),
                          [int(k) for a in arrays for k in a['K']],T]).astype(int)
    return cfg,c,fields,arrays,slots


def plot_binary_cloud(fields,mask,label):
    fig,axes=plt.subplots(2,1,figsize=(6.8,11.5),dpi=100,facecolor='white')
    fig.subplots_adjust(left=.13,right=.83,bottom=.09,top=.94,hspace=.22)
    vmax=float(np.ceil(fields['clwc_g_m3'].max()*1000/25)*25)
    im=axes[0].imshow(fields['clwc_g_m3'][0]*1000,origin='lower',extent=(0,2000,0,2000),
        cmap='Blues',vmin=0,vmax=vmax,interpolation='nearest',aspect='equal')
    bim=axes[1].imshow(mask[0],origin='lower',extent=(0,2000,0,2000),
        cmap=ListedColormap(['white','#154c79']),vmin=0,vmax=1,interpolation='nearest',aspect='equal')
    axes[0].set_title('(a) CLWC',fontsize=12);axes[1].set_title('(b) Binary cloud mask',fontsize=12)
    for ax in axes:ax.set(xlabel='x (m)',ylabel='y (m)',xticks=[0,500,1000,1500,2000],yticks=[0,500,1000,1500,2000])
    cax=fig.add_axes([.86,.55,.022,.32]);fig.colorbar(im,cax=cax,label='CLWC (mg/m$^3$)')
    axes[0].annotate('',xy=(.60,.93),xytext=(.88,.93),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',color='black'))
    axes[0].text(.74,.95,'5 m/s',transform=axes[0].transAxes,ha='center',fontsize=9)
    fig.legend(handles=[Patch(facecolor='white',edgecolor='#555555',label='0: No cloud'),
                        Patch(facecolor='#154c79',label='1: Cloud / blocked')],loc='lower center',ncol=2,fontsize=10)
    clock=fig.suptitle('',fontsize=13,y=.985)
    def update(k):
        k=int(k);im.set_data(fields['clwc_g_m3'][k]*1000);bim.set_data(mask[k])
        clock.set_text(f'{label}  |  t = {k} s')
        return [im,bim,clock]
    return fig,update


def plot_binary_metric(c,arrays,scenarios,key,names=SHORT,colors=COLORS):
    specs=dict(remaining_energy=('remaining','Remaining Energy (J)'),distance_to_center=('distance','Distance to Center (m)'),
               accumulated_clear_time=('clear_total','Endpoint Clear-time Proxy (s)'),
               adaptive_lambda=('lambda',r'Energy weight $\lambda_k$'))
    fig,axes=plt.subplots(3,1,figsize=(10,10.5),dpi=100,facecolor='white')
    fig.subplots_adjust(left=.14,right=.97,bottom=.13,top=.93,hspace=.37)
    times=np.arange(arrays[0]['q'].shape[1])*c.dt_s;artists=[]
    if key=='cloud_blockage_status':
        for ax,a,s in zip(axes,arrays,scenarios):
            values=a['current_blockage'].astype(float).copy()
            for i,K in enumerate(a['K']):values[i,int(K)+1:]=2
            blank=np.full_like(values,np.nan)
            im=ax.imshow(blank,origin='upper',extent=(-.5,times[-1]+.5,len(names)-.5,-.5),aspect='auto',interpolation='nearest',
                cmap=ListedColormap(['white','#154c79','#cccccc']),vmin=0,vmax=2)
            ax.set(yticks=np.arange(len(names)),yticklabels=names,
                   xlim=(0,times[-1]),xlabel='Time (s)',title=s['label'])
            artists.append((im,values,blank))
        handles=[Patch(facecolor='white',edgecolor='gray',label='0: Clear'),Patch(facecolor='#154c79',label='1: Blocked'),
                 Patch(facecolor='#cccccc',label='Mission completed')]
    else:
        field,ylabel=specs[key];ymax=max(float(np.nanmax(a[field])) for a in arrays)*1.05
        for ax,a,s in zip(axes,arrays,scenarios):
            ax.set(xlim=(0,times[-1]),ylim=(0,max(ymax,1)),xlabel='Time (s)',ylabel=ylabel,title=s['label'])
            ax.grid(color='#dddddd',linewidth=.6)
            for i,color in enumerate(colors):
                if key=='adaptive_lambda' and i!=4:continue
                values=a[field][i].copy()
                values[int(a['K'][i])+1:]=np.nan
                artists.append((ax.plot([],[],color=color,lw=1.5)[0],values))
        handles=[Line2D([],[],color=color,label=name) for i,(color,name) in enumerate(zip(colors,names))
                 if key!='adaptive_lambda' or i==4]
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.02),ncol=2,fontsize=10)
    clock=fig.suptitle('',fontsize=13)
    def update(k):
        k=int(k);clock.set_text(f'{key.replace("_"," ").title()}  |  t = {k*c.dt_s:g} s')
        if key=='cloud_blockage_status':
            for im,values,blank in artists:
                blank[:]=np.nan;blank[:,:k+1]=values[:,:k+1];im.set_data(blank)
        else:
            for line,values in artists:line.set_data(times[:k+1],values[:k+1])
        return [clock]
    return fig,update


def render_binary_experiment(out,preview_only=False,section='all',five=False):
    import shutil
    cfg,c,fields,arrays,slots=load_binary_experiment(out)
    if five and ('protocol' not in cfg or any(len(a['K'])!=5 for a in arrays)):
        raise ValueError('Five-policy renderer requires a five-policy output directory')
    scenarios=cfg['experiment']['scenarios'];settings=cfg['experiment']
    colors=FIVE_COLORS if five else COLORS;names=FIVE_SHORT if five else SHORT
    save(out/'config/render_frames.json',dict(trajectory_and_metric_slots=slots.tolist(),fps=settings['gif_fps'],
        cloud_slots=list(range(0,len(fields['gaussian']),settings['cloud_animation_stride']))))
    receipt_path=out/'logs/render_receipt.json'
    receipts=json.loads(receipt_path.read_text()) if receipt_path.exists() else {}
    qa=out/'figures/qa';qa.mkdir(exist_ok=True)
    def export(fig,update,indices,target,dpi,fps=None):
        fps=settings['gif_fps'] if fps is None else fps
        for tag,k in [('first',int(indices[0])),('middle',int(indices[len(indices)//2])),('last',int(indices[-1]))]:
            update(k);fig.savefig(qa/f'{target.stem}_{tag}.png',dpi=dpi,facecolor='white')
        if not preview_only:
            animation=FuncAnimation(fig,update,frames=indices,interval=100,cache_frame_data=False,blit=False)
            def progress(i,n):
                if i%40==0:print(f'{target.name}: {i}/{n}',flush=True)
            writer=ScientificPillowWriter if five or target.parent.name=='trajectory' else PillowWriter
            animation.save(target,writer=writer(fps=fps),dpi=dpi,progress_callback=progress)
            receipts[target.relative_to(out).as_posix()]=dict(sha256=sha(target),source_slots=[int(k) for k in indices],
                fps=fps,resolution=[int(fig.get_figwidth()*dpi),int(fig.get_figheight()*dpi)])
            save(receipt_path,receipts);del animation
        plt.close(fig);gc.collect()
    if section in ['all','cloud']:
        cloud_slots=np.unique(np.r_[np.arange(0,len(fields['gaussian']),settings['cloud_animation_stride']),300,1000]).astype(int)
        for si,s in enumerate(scenarios):
            fig,update=plot_binary_cloud(fields,fields['masks'][si],s['label'])
            update(0);fig.savefig(out/'figures'/f'{s["name"]}.png',dpi=150)
            for k in [300,1000]:
                update(k);fig.savefig(out/'figures'/f'{s["name"]}_t{k}.png',dpi=100)
            export(fig,update,cloud_slots,out/'cloud_field'/f'cloud_field_{s["name"].split("_")[-1]}.gif',100)
        if not preview_only:
            shutil.copyfile(out/'cloud_field/cloud_field_medium.gif',out/'cloud_field_comparison.gif')
            save(out/'logs/cloud_field_comparison_alias.json',dict(file='cloud_field_comparison.gif',
                source='cloud_field/cloud_field_medium.gif',meaning='Default medium-coverage two-panel cloud animation',
                sha256=sha(out/'cloud_field_comparison.gif')))
    if section in ['all','trajectory']:
        for si,(s,a) in enumerate(zip(scenarios,arrays)):
            cloud=dict(clwc_g_m3=fields['clwc_g_m3'],binary=fields['masks'][si],scenario_label=s['label'])
            fig,update=plot_comparison(c,a,cloud,names,colors)
            export(fig,update,slots,out/'trajectory'/f'uav_trajectory_{s["name"]}.gif',settings['trajectory_dpi'])
        if cfg.get('one_step_prediction'):
            events=[]
            for si,a in enumerate(arrays):
                for alg,k in np.argwhere(a['changed']):
                    f=a['feasible'][alg,k]
                    u=int(a['unconstrained_selected'][alg,k])
                    if u>=0 and a['candidate_blockage'][alg,k,u]==0:
                        events.append((not np.all(a['candidate_blockage'][alg,k,f]==0),si,int(alg),int(k)))
            if events:
                partial,si,alg,k=min(events);a=arrays[si]
                indices=np.arange(max(0,k-6),min(a['q'].shape[1],k+8))
                cloud=dict(clwc_g_m3=fields['clwc_g_m3'],binary=fields['masks'][si],
                           scenario_label=scenarios[si]['label']+' | one-step anticipatory avoidance')
                fig,update=plot_comparison(c,a,cloud,names,colors)
                export(fig,update,indices,out/'trajectory/one_step_anticipatory_closeup.gif',settings['trajectory_dpi'],fps=2)
                save(out/'logs/anticipatory_closeup.json',dict(scenario=scenarios[si]['name'],algorithm_id=alg,
                    decision_slot=k,source_slots=indices.tolist(),all_current_candidates_clear=not partial))
        fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
        for si,(ax,s,a) in enumerate(zip(axes,scenarios,arrays)):
            ext=cloud_extent(c,dict(clwc_g_m3=fields['clwc_g_m3']),0)
            ax.imshow(fields['masks'][si,int(slots[-1])],origin='lower',extent=ext,interpolation='nearest',
                      cmap=ListedColormap(['white','#c3d6e8']),vmin=0,vmax=1)
            for i,color in enumerate(colors):ax.plot(a['q'][i,:,0],a['q'][i,:,1],'--',color=color,lw=1.3)
            ax.plot(*c.center_xy,'r*',markersize=10);ax.plot(*c.initial_xy,'ks',markersize=5)
            ax.set(xlim=(0,2000),ylim=(0,2000),aspect='equal',xlabel='x (m)',ylabel='y (m)',title=s['label'])
        fig.legend(handles=[Line2D([],[],color=col,label=name) for col,name in zip(colors,names)],
                   loc='outside lower center',ncol=4,fontsize=10)
        fig.savefig(out/'figures/trajectory_comparison.png',dpi=150);plt.close(fig)
    if section in ['all','metrics']:
        keys=['remaining_energy','distance_to_center','accumulated_clear_time','cloud_blockage_status']
        if five:keys.append('adaptive_lambda')
        for key in keys:
            fig,update=plot_binary_metric(c,arrays,scenarios,key,names,colors)
            export(fig,update,slots,out/'metrics'/f'{key}.gif',100)
        fig,axes=plt.subplots(3,3,figsize=(13,10),layout='constrained')
        for row,(a,s) in enumerate(zip(arrays,scenarios)):
            times=np.arange(a['q'].shape[1])*c.dt_s
            for col,(key,ylabel) in enumerate([('remaining','Energy (J)'),('distance','Center distance (m)'),('clear_total','Clear time (s)')]):
                ax=axes[row,col]
                for i,color in enumerate(colors):
                    K=int(a['K'][i]);ax.plot(times[:K+1],a[key][i,:K+1],color=color,lw=1.2)
                ax.set(xlabel='Time (s)',ylabel=ylabel,title=s['label']);ax.grid(color='#dddddd',lw=.5)
        fig.legend(handles=[Line2D([],[],color=col,label=name) for col,name in zip(colors,names)],loc='outside lower center',ncol=4)
        fig.savefig(out/'figures/algorithm_performance.png',dpi=150);plt.close(fig)


def pack_five_missions(missions, provider, c, T):
    """Use the existing renderer's schema; terminal padding never adds service/energy."""
    C=len(missions[0]['records'][0]['q']);shape=(5,T+1)
    a=dict(K=np.array([len(m['states'])-1 for m in missions]),q=np.empty((*shape,2)),
        active=np.zeros(shape,bool),current_blockage=np.zeros(shape,np.uint8),
        changed=np.zeros(shape,bool),selected=np.full(shape,-1),unconstrained_selected=np.full(shape,-1),
        candidate_q=np.full((*shape,C,2),np.nan),candidate_blockage=np.full((*shape,C),255,np.uint8),
        feasible=np.zeros((*shape,C),bool),eligible=np.zeros((*shape,C),bool),
        mode=np.full(shape,'MISSION_COMPLETED',dtype='<U24'),**{key:np.zeros(shape) for key in
            ['remaining','distance','energy','clear_slot','clear_total']},
        **{key:np.full(shape,np.nan) for key in ['lambda','rho']})
    for key in ['d','D','E','D_norm','E_norm','S','candidate_attenuation_db']:
        a[key]=np.full((*shape,C),np.nan)
    prediction='candidate_predicted_blockage' in missions[0]['records'][0]
    if prediction:a['candidate_predicted_blockage']=np.full((*shape,C),255,np.uint8)
    for alg,m in enumerate(missions):
        K=int(a['K'][alg])
        for k in range(T+1):
            s=m['states'][min(k,K)]
            for key in ['q','remaining','distance','clear_total']:a[key][alg,k]=s[key]
            a['active'][alg,k]=k<K
            a['current_blockage'][alg,k]=provider.snapshot(k*c.dt_s).sample_blockage(np.array([s['q']]))[0]
            if k<=K:
                a['energy'][alg,k]=s['energy'];a['clear_slot'][alg,k]=s['clear_slot']
        for k,r in enumerate(m['records']):
            for key in ['candidate_q','feasible','eligible','candidate_blockage','d','D','E','D_norm','E_norm','S','candidate_attenuation_db']:
                a[key][alg,k]=r['q' if key=='candidate_q' else key]
            for key in ['selected','unconstrained_selected']:a[key][alg,k]=-1 if r[key] is None else r[key]
            a['mode'][alg,k]=r['selection_mode'];a['changed'][alg,k]=r['cloud_changed_choice']
            a['lambda'][alg,k]=r['lambda_energy'];a['rho'][alg,k]=r['rho']
            if prediction:a['candidate_predicted_blockage'][alg,k]=r['candidate_predicted_blockage']
    return a


def audit_old_energy(source, c):
    """Reconcile the saved CSV with its actual LCE power model, without editing it."""
    from src.uav_algorithm_animation import power,minimum_power_speed
    from src.uav_lce_comparison import RotaryWingLCE
    lce=RotaryWingLCE(c.vmax_m_s);groups={}
    with (source/'data/uav_trajectory.csv').open(newline='') as f:
        for row in csv.DictReader(f):groups.setdefault((row['scenario'],row['algorithm']),[]).append(row)
    checks=[]
    for (scenario,name),rows in groups.items():
        energies=np.array([float(r['propulsion_energy']) for r in rows[1:]])
        distances=np.array([float(r['movement_distance']) for r in rows[1:]])
        remaining=np.array([float(r['remaining_energy']) for r in rows])
        expected=lce.energy(distances,c.dt_s)
        error=float(np.max(np.abs(energies-expected)))
        update_error=float(np.max(np.abs(remaining[:-1]-remaining[1:]-energies)))
        checks.append(dict(scenario=scenario,algorithm=name,slots=len(energies),
            energy_sum_j=float(energies.sum()),remaining_j=float(remaining[-1]),
            implied_budget_j=float(energies.sum()+remaining[-1]),initial_budget_j=float(remaining[0]),
            max_LCE_formula_error_j=error,max_update_error_j=update_error,
            balance_error_j=float(abs(energies.sum()+remaining[-1]-c.energy_j)),
            stationary_hover_error_j=float(np.max(np.abs(energies-power(0)*c.dt_s))) if name=='Stationary' else None))
        assert error<1e-7 and update_error<1e-7 and abs(energies.sum()+remaining[-1]-c.energy_j)<1e-7
    vme=minimum_power_speed(c)
    return dict(status='CURRENTLY_VERIFIED_PASS',checks=checks,
        actual_model=dict(hover_w=float(power(0)),minimum_w=float(power(vme)),v_me_m_s=vme,budget_j=c.energy_j),
        task_numbers=dict(hover_w=168.484218,minimum_w=125.990760,v_me_m_s=10.211690,
            configuration_found=False,diagnosis='Different from the implemented parameter set; do not mix with saved logs'),
        old_action_cost='dt*LCE(P)(d/dt), hover-first/tangent-flight when d/dt is below tangent',
        new_requested_action_cost='dt*P(d/dt), constant speed during each slot',
        changed_physical_coefficients=False)


def validate_five_missions(missions,provider,c):
    """Replay endpoint masks, movement and budget accounting from saved states."""
    from src.uav_algorithm_animation import power
    actions=decisions=clear_first=fallback=rejections=selected_clear=arrived_blocked=0
    maximum_energy_error=0.
    for alg,m in enumerate(missions):
        states=m['states'];K=len(states)-1
        for k,r in enumerate(m['records']):
            decisions+=1;j=r['selected']
            if j is None:continue
            actions+=1
            assert r['eligible'][j] and r['feasible'][j]
            selection_mask=r.get('candidate_predicted_blockage',r['candidate_blockage'])
            if alg and r['clear_feasible'].any():
                assert selection_mask[j]==0;clear_first+=1
            if alg and r['selection_mode']=='FALLBACK_ALL':fallback+=1
            rejections+=int(r['cloud_changed_choice'])
            s0,s1=states[k:k+2]
            d=float(np.linalg.norm(s1['q']-s0['q']))
            assert d<=c.vmax_m_s*c.dt_s+1e-9
            expected=float(c.dt_s*power(d/c.dt_s))
            maximum_energy_error=max(maximum_energy_error,abs(s1['energy']-expected),
                                     abs(s0['remaining']-s1['remaining']-expected))
            assert s1['remaining']>=0
            actual=int(provider.snapshot((k+1)*c.dt_s).sample_blockage(np.array([s1['q']]))[0])
            assert actual==s1['actual_link_blocked']
            if r['candidate_blockage'][j]==0:
                selected_clear+=1;arrived_blocked+=actual
        assert abs(sum(s['energy'] for s in states)+states[-1]['remaining']-c.energy_j)<1e-7
        assert m['summary']['clear_slots']+m['summary']['blocked_slots']==K
    assert maximum_energy_error<1e-7
    return dict(status='CURRENTLY_VERIFIED_PASS',actions=actions,decisions=decisions,
        clear_first_actions=clear_first,clear_first_violations=0,fallback_actions=fallback,
        blocked_best_rejections=rejections,selected_clear=selected_clear,
        clear_to_actual_blocked=arrived_blocked,maximum_energy_error_j=maximum_energy_error)


def build_five_audit(out,source,*,one_step_prediction=False):
    out,source=Path(out).resolve(),Path(source).resolve()
    from src.uav_cloud_aware import (BinaryCloudSequence,FiveGreedyProtocol,simulate_five_greedy,
                                    finish_five_greedy,fixed_references)
    from src.ibrahim_cloud import CloudConfig,gaussian_sequence_diagnostics,fixed_coverage_masks
    if (out/'data/algorithm_summary.csv').exists():raise FileExistsError('Choose a new output directory')
    for folder in ['audit','config','logs','data','figures','cloud_field','trajectory','metrics','sensitivity','seed_checks']:
        (out/folder).mkdir(parents=True,exist_ok=True)
    if not (out/'backup/source_before_changes.zip').exists():
        import zipfile
        (out/'backup').mkdir(exist_ok=True)
        with zipfile.ZipFile(out/'backup/source_before_changes.zip','w',zipfile.ZIP_DEFLATED) as archive:
            for folder in ['src','scripts','tests','configs']:
                for path in (ROOT/folder).rglob('*'):
                    if path.is_file() and path.suffix in ['.py','.json','.yaml','.yml']:
                        archive.write(path,path.relative_to(ROOT).as_posix())
        protected={}
        for directory in (ROOT/'results').iterdir():
            if directory.is_dir() and (directory.name.startswith(('ibrahim_','cloud_panorama_','uav_'))
                                       or directory.resolve()==source.resolve()):
                protected.update({p.relative_to(ROOT).as_posix():sha(p) for p in directory.rglob('*') if p.is_file()})
        save(out/'backup/protected_results.json',protected)
    old_cfg=json.loads((source/'config/simulation_config.json').read_text())
    c=DemoConfig(**old_cfg['uav']);cc=CloudConfig(**old_cfg['cloud']);protocol=FiveGreedyProtocol()
    cloud_path=source/'data/cloud_fields.npz';digest=sha(cloud_path)
    with np.load(cloud_path,allow_pickle=False) as f:fields={key:f[key] for key in f.files}
    thresholds,masks=fixed_coverage_masks(fields['gaussian'],fields['targets'])
    np.testing.assert_array_equal(thresholds,fields['thresholds']);np.testing.assert_array_equal(masks,fields['masks'])
    save(out/'audit/old_energy_audit.json',audit_old_energy(source,c))
    write_rows(out/'audit/gaussian_diagnostics.csv',gaussian_sequence_diagnostics(fields['gaussian'],cc))
    summaries=[];trajectories=[];energies=[];weights=[];decisions=[];runs=[];causal={};validation={}
    scenarios=old_cfg['experiment']['scenarios']
    for si,scenario in enumerate(scenarios):
        provider=BinaryCloudSequence(fields['masks'][si],fields['attenuation_db'],c)
        missions=simulate_five_greedy(provider,c,protocol,one_step_prediction=one_step_prediction)
        expected=[r['decision_slot']*c.dt_s for m in missions for r in m['records']]
        assert provider.requested_times==expected
        causal[scenario['name']]=dict(actual_decision_queries_s=provider.requested_times.copy(),expected_queries_s=expected)
        finish_five_greedy(missions,provider,c)
        validation[scenario['name']]=validate_five_missions(missions,provider,c)
        runs.append((scenario,missions))
        for alg,m in enumerate(missions):
            summary=m['summary'].copy();x,y=summary.pop('final_xy')
            summaries.append(dict(scenario=scenario['name'],algorithm_id=alg,**summary,final_x_m=x,final_y_m=y))
            for k,s in enumerate(m['states']):
                trajectories.append(dict(scenario=scenario['name'],algorithm_id=alg,algorithm=m['name'],slot=k,
                    time_s=k*c.dt_s,x_m=float(s['q'][0]),y_m=float(s['q'][1]),remaining_j=s['remaining'],
                    completed_slot_energy_j=s['energy'],distance_m=s['distance'],travel_m=s['travel'],
                    actual_blocked=s['actual_link_blocked'],clear_slot_s=s['clear_slot'],clear_total_s=s['clear_total'],
                    selected_clear_at_decision='' if not k else int(m['records'][k-1]['candidate_blockage'][m['records'][k-1]['selected']]==0)))
                if one_step_prediction:
                    trajectories[-1]['selected_predicted_blocked_at_decision']=('' if not k else
                        int(m['records'][k-1]['candidate_predicted_blockage'][m['records'][k-1]['selected']]))
            for k,r in enumerate(m['records']):
                j=r['selected'];moving=j is not None
                row=dict(scenario=scenario['name'],algorithm_id=alg,algorithm=m['name'],decision_slot=k,
                    decision_time_s=k*c.dt_s,arrival_slot=k+1 if moving else '',arrival_time_s=(k+1)*c.dt_s if moving else '',
                    feasible_count=int(r['feasible'].sum()),clear_count=int(r['clear_feasible'].sum()),
                    eligible_count=int(r['eligible'].sum()),selection_mode=r['selection_mode'],
                    selected_id='' if j is None else j,selected_blocked='' if j is None else int(r['candidate_blockage'][j]),
                    actual_arrival_blocked='' if j is None else m['states'][k+1]['actual_link_blocked'],
                    lambda_energy=r['lambda_energy'],rho_before=r['rho'],cloud_changed_choice=r['cloud_changed_choice'])
                decisions.append(row)
                if one_step_prediction:
                    u=r['unconstrained_selected']
                    row.update(current_clear_count=int(r['current_clear_feasible'].sum()),
                        predicted_clear_count=int(r['clear_feasible'].sum()),
                        selected_predicted_blocked='' if j is None else int(r['candidate_predicted_blockage'][j]),
                        unfiltered_id='' if u is None else u,
                        unfiltered_current_blocked='' if u is None else int(r['candidate_blockage'][u]),
                        unfiltered_predicted_blocked='' if u is None else int(r['candidate_predicted_blockage'][u]),
                        all_current_candidates_clear=bool(r['feasible'].any() and np.all(r['candidate_blockage'][r['feasible']]==0)),
                        anticipatory_avoidance=bool(r['cloud_changed_choice'] and r['candidate_blockage'][u]==0))
                if moving:
                    s0,s1=m['states'][k:k+2]
                    energies.append(dict(scenario=scenario['name'],algorithm_id=alg,slot=k+1,
                        energy_before_j=s0['remaining'],energy_slot_j=s1['energy'],energy_after_j=s1['remaining'],
                        speed_m_s=float(r['d'][j]/c.dt_s),deployment_energy_j=0.))
                    if alg==4:weights.append(dict(**row,energy_before_j=s0['remaining'],energy_after_j=s1['remaining']))
    T=max(len(m['states'])-1 for _,missions in runs for m in missions)
    for si,(scenario,missions) in enumerate(runs):
        provider=BinaryCloudSequence(fields['masks'][si],fields['attenuation_db'],c)
        np.savez_compressed(out/f'data/{scenario["name"]}_simulation.npz',**pack_five_missions(missions,provider,c,T))
    for filename,rows in [('algorithm_summary.csv',summaries),('uav_trajectory.csv',trajectories),
                          ('slot_energy.csv',energies),('adaptive_lambda.csv',weights),('decisions.csv',decisions)]:
        write_rows(out/'data'/filename,rows)
    if one_step_prediction:
        events=[r for r in decisions if r['anticipatory_avoidance']]
        if events:write_rows(out/'data/anticipatory_avoidance_events.csv',events)
    def candidate_rows():
        for scenario,missions in runs:
            for alg,m in enumerate(missions):
                for k,r in enumerate(m['records']):
                    for i,q in enumerate(r['q']):
                        row=dict(scenario=scenario['name'],algorithm_id=alg,decision_slot=k,candidate_id=i,
                            x_m=float(q[0]),y_m=float(q[1]),energy_j=float(r['E'][i]),distance_m=float(r['D'][i]),
                            D_norm=float(r['D_norm'][i]),E_norm=float(r['E_norm'][i]),score=float(r['S'][i]),
                            feasible=int(r['feasible'][i]),eligible=int(r['eligible'][i]),
                            blocked=int(r['candidate_blockage'][i]),selected=int(i==r['selected']))
                        if one_step_prediction:row['predicted_blocked']=int(r['candidate_predicted_blockage'][i])
                        yield row
    write_rows(out/'data/candidates.csv',candidate_rows())
    for scenario,_ in runs:
        write_rows(out/'data'/f'{scenario["name"]}_trajectories.csv',
                   (r for r in trajectories if r['scenario']==scenario['name']))
        (out/'data/trajectories').mkdir(exist_ok=True)
        for alg,label in enumerate(['stationary','ca_dg','ca_eg','ca_edg','aeg']):
            write_rows(out/'data/trajectories'/f'{scenario["name"]}_{label}.csv',
                (r for r in trajectories if r['scenario']==scenario['name'] and r['algorithm_id']==alg))
    coverage=[]
    for si,s in enumerate(scenarios):
        for k,mask in enumerate(fields['masks'][si]):
            coverage.append(dict(scenario=s['name'],slot=k,time_s=k*c.dt_s,
                coverage=float(mask.mean()),fixed_threshold=float(thresholds[si]),
                target_frame0=s['target_coverage'],in_common_mission_window=int(k<=T)))
    write_rows(out/'audit/coverage.csv',coverage)
    dref,eref=fixed_references(c)
    save(out/'config/simulation_config.json',dict(uav=asdict(c),cloud=asdict(cc),protocol=asdict(protocol),
        cloud_source=cloud_path.relative_to(ROOT).as_posix(),cloud_sha256=digest,experiment=old_cfg['experiment'],
        D_ref_m=dref,E_ref_j=eref,action_energy='dt*P(norm(q_next-q)/dt), constant speed; no LCE',
        tie_break='primary objective tolerance1e-10; center distance tolerance1e-10; candidate index',
        communication='M(t_j,q_j) at actual arrival j=k+1; completed-slot endpoint proxy, no continuous service claim',
        energy_parameter_conflict='Existing physical coefficients preserved; task small-power set lacks configuration',
        finite_size_key_evaluation='NOT_RUN',publication_status='DIAGNOSTIC_ONLY'))
    if one_step_prediction:
        path=out/'config/simulation_config.json';configuration=json.loads(path.read_text())
        configuration.update(one_step_prediction=True,prediction_horizon_s=c.dt_s,
            mask_translation_m=[c.wind_x_m_s*c.dt_s,0.],mask_translation_pixels=[c.wind_x_m_s*c.dt_s/(c.side_m/cc.nx),0.],
            prediction_method='Exact translated periodic cell mask, M_pred(p)=M_current((p-v*dt) mod L); no raster resampling',
            prediction_coverage='Area and cell shapes exactly preserved by translation; actual saved future fields unchanged')
        configuration['experiment']['trajectory_animation_stride']=1
        save(path,configuration)
    producer_paths=['src/ibrahim_cloud.py','src/uav_cloud_aware.py','src/uav_algorithm_animation.py',
        'src/uav_lce_comparison.py','src/ibrahim_continuous_attenuation.py',
        'scripts/make_uav_cloud_aware_gif.py','scripts/make_uav_lce_gifs.py']
    save(out/'config/producer_hashes.json',{path:sha(ROOT/path) for path in producer_paths})
    save(out/'logs/causal_access.json',causal);save(out/'audit/validation.json',validation)
    sensitivity=[]
    for si,s in enumerate(scenarios if not one_step_prediction else []):
        for alg,values in [(3,[.1,.3,1.,3.,10.]),(4,[.3,1.,3.])]:
            for value in values:
                p=replace(protocol,**({'lambda_edg':value} if alg==3 else {'lambda0':value}))
                provider=BinaryCloudSequence(fields['masks'][si],fields['attenuation_db'],c)
                m=simulate_five_greedy(provider,c,p,algorithms=(alg,))
                finish_five_greedy(m,provider,c)
                sensitivity.append(dict(scenario=s['name'],algorithm_id=alg,lambda_parameter=value,**m[0]['summary']))
                write_rows(out/'sensitivity'/f'{s["name"]}_alg{alg}_lambda{value:g}.csv',(
                    dict(slot=k,x_m=float(state['q'][0]),y_m=float(state['q'][1]),remaining_j=state['remaining'],
                        energy_j=state['energy'],actual_blocked=state['actual_link_blocked'],
                        lambda_before_action=m[0]['records'][k]['lambda_energy'] if k<len(m[0]['records']) else '')
                    for k,state in enumerate(m[0]['states'])))
    if sensitivity:write_rows(out/'sensitivity/summary.csv',sensitivity)
    assert sha(cloud_path)==digest
    print(json.dumps(dict(status='DIAGNOSTIC_COMPLETE',cases=len(summaries),maximum_slot=T,
                          slots=[r['active_slots'] for r in summaries]),indent=2),flush=True)


def run_five_seed_checks(out):
    """Two extra synthetic diagnostic seeds; no training or held-out data access."""
    from src.ibrahim_cloud import CloudConfig,gaussian_sequence,fixed_coverage_masks
    from src.ibrahim_continuous_attenuation import (gaussian_to_clwc,specific_attenuation_db_km,
                                                   path_attenuation_db)
    from src.uav_cloud_aware import (BinaryCloudSequence,FiveGreedyProtocol,simulate_five_greedy,
                                    finish_five_greedy)
    if (out/'seed_checks/summary.csv').exists():raise FileExistsError('Seed-check artifacts already exist')
    cfg=json.loads((out/'config/simulation_config.json').read_text());c=DemoConfig(**cfg['uav'])
    source=ROOT/Path(cfg['cloud_source']).parents[1]
    old=json.loads((source/'config/simulation_config.json').read_text())
    physical=json.loads((ROOT/old['experiment']['continuous_config']).read_text())
    reference=old['physical_reference'];summaries=[];trajectories=[];coverage=[];receipts=[]
    protocol=FiveGreedyProtocol(**cfg['protocol'])
    for seed in [20261112,20261113]:
        cc=replace(CloudConfig(**cfg['cloud']),seed=seed)
        fields=gaussian_sequence(cc)
        thresholds,masks=fixed_coverage_masks(fields['raw_noise'])
        clwc=gaussian_to_clwc(fields['intensity'],reference['l0_g_m3'],old['clwc_gamma_fixed'])
        attenuation=path_attenuation_db(specific_attenuation_db_km(clwc,reference['droplet_cm3'],
            physical['wavelength_nm']),reference['thickness_km'],0.)
        artifact=out/'seed_checks'/f'cloud_seed_{seed}.npz'
        np.savez_compressed(artifact,gaussian=fields['raw_noise'],masks=masks,thresholds=thresholds,
                            clwc_g_m3=clwc,attenuation_db=attenuation)
        receipts.append(dict(seed=seed,path=artifact.relative_to(out).as_posix(),sha256=sha(artifact),config=asdict(cc)))
        for si,scenario in enumerate(cfg['experiment']['scenarios']):
            provider=BinaryCloudSequence(masks[si],attenuation,c)
            missions=simulate_five_greedy(provider,c,protocol)
            expected=[r['decision_slot']*c.dt_s for m in missions for r in m['records']]
            assert provider.requested_times==expected
            finish_five_greedy(missions,provider,c)
            validate_five_missions(missions,provider,c)
            for alg,m in enumerate(missions):
                summaries.append(dict(seed=seed,scenario=scenario['name'],algorithm_id=alg,**m['summary']))
                for k,s in enumerate(m['states']):
                    trajectories.append(dict(seed=seed,scenario=scenario['name'],algorithm_id=alg,slot=k,
                        x_m=float(s['q'][0]),y_m=float(s['q'][1]),remaining_j=s['remaining'],energy_j=s['energy'],
                        actual_blocked=s['actual_link_blocked'],clear_total_s=s['clear_total'],
                        lambda_before_next_action=m['records'][k]['lambda_energy'] if k<len(m['records']) else ''))
            for k,mask in enumerate(masks[si]):
                coverage.append(dict(seed=seed,scenario=scenario['name'],slot=k,coverage=float(mask.mean()),
                                     fixed_threshold=float(thresholds[si])))
        print(f'Diagnostic seed {seed}: 15 cases verified',flush=True)
    write_rows(out/'seed_checks/summary.csv',summaries)
    write_rows(out/'seed_checks/trajectories.csv',trajectories)
    write_rows(out/'seed_checks/coverage.csv',coverage)
    save(out/'seed_checks/provenance.json',dict(scope='SYNTHETIC_DIAGNOSTICS_NOT_HELDOUT',
        shared_realization_within_seed=True,receipts=receipts))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--binary-experiment',action='store_true')
    parser.add_argument('--five-greedy-audit',action='store_true')
    parser.add_argument('--one-step-prediction',action='store_true')
    parser.add_argument('--seed-checks-only',action='store_true')
    parser.add_argument('--source-experiment',type=Path,default=ROOT/'results/cloud_avoidance_experiment')
    parser.add_argument('--signals-per-slot',type=int)
    parser.add_argument('--section',choices=['all','cloud','trajectory','metrics'],default='all')
    parser.add_argument('--cloud-data',type=Path,default=DEFAULT_CLOUD)
    parser.add_argument('--lambda',dest='lambda_energy',type=float,default=1.)
    parser.add_argument('--energy',type=float,default=240000.)
    parser.add_argument('--v-max',type=float,default=35.)
    parser.add_argument('--dt',type=float,default=1.)
    parser.add_argument('--start-x',type=float,default=300.)
    parser.add_argument('--start-y',type=float,default=400.)
    parser.add_argument('--gif',choices=['all','comparison','avoidance'],default='all')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--render-only',action='store_true')
    group.add_argument('--simulate-only',action='store_true')
    group.add_argument('--preview-only',action='store_true')
    args=parser.parse_args()
    if args.one_step_prediction:
        if args.binary_experiment or args.seed_checks_only:parser.error('Prediction mode reuses saved fields; no cloud generation modes')
        out=(args.output or ROOT/'results/one_step_cloud_prediction_20261126').resolve()
        if not args.render_only and not args.preview_only:
            build_five_audit(out,args.source_experiment.resolve(),one_step_prediction=True)
        if not json.loads((out/'config/simulation_config.json').read_text()).get('one_step_prediction'):
            parser.error('Choose a one-step prediction output directory for rendering')
        if not args.simulate_only:render_binary_experiment(out,args.preview_only,args.section,five=True)
        return
    if args.five_greedy_audit and args.binary_experiment:parser.error('Choose one experiment mode')
    default=('results/five_greedy_audit_20261126' if args.five_greedy_audit else
             'results/cloud_avoidance_experiment' if args.binary_experiment else 'results/uav_cloud_aware_20261126')
    out=(args.output or ROOT/default).resolve()
    if args.five_greedy_audit:
        if args.seed_checks_only:
            run_five_seed_checks(out)
            return
        if not args.render_only and not args.preview_only:
            build_five_audit(out,args.source_experiment.resolve())
            run_five_seed_checks(out)
        if not args.simulate_only:render_binary_experiment(out,args.preview_only,args.section,five=True)
        return
    if args.binary_experiment:
        if not args.render_only and not args.preview_only:build_binary_experiment(out,args.signals_per_slot)
        if not args.simulate_only:render_binary_experiment(out,args.preview_only,args.section)
        return
    if not args.render_only and not args.preview_only:
        c=replace(DemoConfig(),energy_j=args.energy,vmax_m_s=args.v_max,dt_s=args.dt,
                  lambda_energy=args.lambda_energy,initial_xy=(args.start_x,args.start_y))
        build(out,args.cloud_data.resolve(),c)
    if not args.simulate_only:render(out,args.preview_only,args.gif)


if __name__=='__main__':
    main()
