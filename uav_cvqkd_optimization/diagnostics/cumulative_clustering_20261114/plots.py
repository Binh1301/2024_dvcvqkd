"""Six figures from actually computed illustrative clustering records only."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def make_figures(output,summary,clusters,slots):
    directory=output/'figures';directory.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','DejaVu Serif'],
        'mathtext.fontset':'stix','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,
        'legend.fontsize':6,'axes.linewidth':.6,'pdf.fonttype':42})
    paths=list(dict.fromkeys(r['trajectory'] for r in slots));titles=['Stationary (illustrative)','Horizontal (illustrative)','Circle (illustrative)']
    colors={'A':'#777777','B':'#0072b2','C':'#d55e00'}
    def base(rows,path,scenario,**more):
        return [r for r in rows if r['trajectory']==path and r['scenario']==scenario and
            (r['cutoff_db']==.1 if scenario!='A' else r['cutoff_db'] is None) and
            (r.get('setting','base')=='base' if 'setting' not in more else True) and all(r[k]==v for k,v in more.items())]
    def save(fig,stem):
        for extension in ('png','pdf'):fig.savefig(directory/(stem+'.'+extension),dpi=600)
        plt.close(fig)
    fig,axes=plt.subplots(2,3,figsize=(7.16,4.6),layout='constrained')
    for col,path in enumerate(paths):
        c=base(slots,path,'C');a=base(slots,path,'A');t=[r['frame_time_s'] for r in c]
        axes[0,col].plot(t,[r['cloud_attenuation_db'] for r in c],color='#0072b2',lw=.8)
        axes[0,col].axhline(.1,color='#d55e00',ls='--',lw=.7,label='0.1 dB illustrative cutoff')
        axes[0,col].set_title(titles[col],fontsize=8)
        axes[1,col].plot(t,[r['eta_slot_conditional_mean'] for r in a],color='.5',label='Clear conditional mean')
        axes[1,col].plot(t,[r['eta_slot_conditional_mean'] for r in c],color='#009e73',label='Attenuated conditional mean',lw=.9)
        rejected=[r for r in c if not r['retained']]
        axes[1,col].scatter([r['frame_time_s'] for r in rejected],[r['eta_slot_conditional_mean'] for r in rejected],s=2,
            color='#d55e00',marker='x',label='Operationally rejected',rasterized=True)
        for row in range(2):axes[row,col].set_xlabel('Saved frame time (s)');axes[row,col].grid(alpha=.15)
    axes[0,0].set_ylabel('Cloud attenuation (dB)');axes[1,0].set_ylabel(r'Conditional mean $\langle\eta\rangle_k$')
    axes[0,0].legend(frameon=False);axes[1,0].legend(frameon=False,loc='lower left')
    save(fig,'fig01_cloud_channel_time')
    primary=paths[1];fig,axes=plt.subplots(2,4,figsize=(7.16,4.5),layout='constrained')
    for row,cutoff in enumerate((.1,None)):
        data=[r for r in slots if r['trajectory']==primary and r['scenario']=='C' and r['cutoff_db']==cutoff and r['retained']]
        tag=np.array([r['eta_slot_conditional_mean'] for r in data])
        for col,J in enumerate((3,5,10,20)):
            ax=axes[row,col];ax.hist(tag,bins=30,color='.8',edgecolor='white',lw=.2)
            for method,color,style in [('equal_width','#0072b2','-'),('equal_frequency','#d55e00','--')]:
                bins=sorted([r for r in clusters if r['trajectory']==primary and r['scenario']=='C' and r['setting']=='base' and
                    r['cutoff_db']==cutoff and r['method']==method and r['requested_J']==J],key=lambda r:r['cluster'])
                for i,b in enumerate(bins):ax.axvline(b['tag_lower'],color=color,ls=style,alpha=.65,lw=.55,label=method.replace('_',' ') if i==0 else None)
                if bins:ax.axvline(bins[-1]['tag_upper'],color=color,ls=style,alpha=.65,lw=.55)
            ax.set_title(f'$J={J}$',fontsize=8);ax.set_xlabel(r'Slot mean $\langle\eta\rangle_k$')
            ax.tick_params(axis='x',labelsize=6);ax.ticklabel_format(axis='x',useOffset=False,style='sci',scilimits=(0,0))
            if col==0:ax.set_ylabel(('0.1 dB cutoff' if cutoff==.1 else 'No rejection sensitivity')+'\nRetained 1-s slots');ax.legend(frameon=False,fontsize=5.5)
    save(fig,'fig02_retained_histogram_bins')
    fig,axes=plt.subplots(2,3,figsize=(7.16,4.5),layout='constrained')
    for col,scenario in enumerate(('A','B','C')):
        records=sorted(base(clusters,primary,scenario,method='equal_width',requested_J=5),key=lambda r:r['cluster'])
        j=[r['cluster'] for r in records]
        axes[0,col].plot(j,[r.get('T_f',np.nan) for r in records],'o-',color=colors[scenario],ms=3)
        axes[1,col].plot(j,[r.get('fading_variance',np.nan) for r in records],'o-',color=colors[scenario],ms=3,label='Total fading variance')
        axes[1,col].plot(j,[r.get('between_slot_variance',np.nan) for r in records],'s--',color='#009e73',ms=3,label='Between-slot component')
        axes[0,col].set_title('Scenario '+scenario,fontsize=8)
        for row in range(2):axes[row,col].set_xlabel('Cluster index (scenario-specific)');axes[row,col].grid(alpha=.15)
    axes[0,0].set_ylabel(r'Group-effective $T_{f,j}$');axes[1,0].set_ylabel(r'$\mathrm{Var}_j(\sqrt{\eta})$')
    axes[1,0].legend(frameon=False)
    save(fig,'fig03_cluster_effective_moments')
    fig,axes=plt.subplots(2,4,figsize=(7.16,4.4),layout='constrained')
    for row,method in enumerate(('equal_width','equal_frequency')):
        for col,J in enumerate((3,5,10,20)):
            records=sorted(base(clusters,primary,'C',method=method,requested_J=J),key=lambda r:r['cluster'])
            axes[row,col].bar([r['cluster'] for r in records],[r['valid_signals'] for r in records],color='#0072b2' if row==0 else '#d55e00')
            axes[row,col].set_title(f'$J={J}$',fontsize=8);axes[row,col].set_xlabel('Cluster index')
            axes[row,col].ticklabel_format(axis='y',style='sci',scilimits=(0,0),useMathText=True)
            if col==0:axes[row,col].set_ylabel(method.replace('_',' ').title()+'\nEligible key signals')
    save(fig,'fig04_signals_per_cluster')
    fig,axes=plt.subplots(2,3,figsize=(7.16,4.8),layout='constrained')
    for col,path in enumerate(paths):
        for scenario in ('A','B','C'):
            for method,style in [('equal_width','-'),('equal_frequency','--')]:
                records=sorted(base(summary,path,scenario,setting='base',method=method),key=lambda r:r['requested_J'])
                axes[0,col].plot([r['requested_J'] for r in records],[r['key_bits'] if r['key_bits'] is not None else np.nan for r in records],
                    color=colors[scenario],ls=style,marker='o' if method=='equal_width' else 's',ms=2,
                    label=scenario+' '+('width' if method=='equal_width' else 'frequency'))
        for cutoff,color in [(.1,'#d55e00'),(.5,'#0072b2'),(1.,'#009e73'),(None,'#cc79a7')]:
            rs=sorted([r for r in summary if r['trajectory']==path and r['scenario']=='C' and r['cutoff_db']==cutoff and
                r['setting']=='base' and r['method']=='equal_width'],key=lambda r:r['requested_J'])
            axes[1,col].plot([r['requested_J'] for r in rs],[r['key_bits'] if r['key_bits'] is not None else np.nan for r in rs],
                color=color,marker='o',ms=2,label='No rejection' if cutoff is None else f'{cutoff:g} dB cutoff')
        axes[0,col].set_title(titles[col],fontsize=8)
        for row in range(2):
            axes[row,col].set_xlabel('Requested clusters $J$');axes[row,col].set_xticks([1,10,30,50]);axes[row,col].grid(alpha=.15)
            axes[row,col].ticklabel_format(axis='y',style='sci',scilimits=(0,0),useMathText=True)
    axes[0,0].set_ylabel('Accumulated key proxy (bits)');axes[1,0].set_ylabel('C: cutoff sensitivity (bits)')
    axes[0,0].legend(frameon=False,fontsize=5.5,ncol=2);axes[1,0].legend(frameon=False,fontsize=5.5)
    for ax in axes.ravel():
        values=np.concatenate([np.asarray(line.get_ydata(),float) for line in ax.lines])
        finite=values[np.isfinite(values)]
        if len(finite):
            maximum=float(finite.max());ax.set_ylim(0,max(1,maximum*1.06))
            if maximum==0:ax.text(.5,.6,'All proxy yields = 0',ha='center',transform=ax.transAxes,fontsize=7)
    save(fig,'fig05_key_yield_vs_J')
    fig,axes=plt.subplots(1,3,figsize=(7.16,2.8),layout='constrained')
    for ax,path,title in zip(axes,paths,titles):
        for scenario in ('A','B','C'):
            for method,style in [('equal_width','-'),('equal_frequency','--')]:
                rs=sorted(base(summary,path,scenario,setting='base',method=method),key=lambda r:r['requested_J'])
                good=[r for r in rs if r['sum_penalty_bits'] is not None and r['valid_signals']>0]
                ax.plot([r['weighted_fading_variance'] for r in good],[r['sum_penalty_bits']/r['valid_signals'] for r in good],
                    color=colors[scenario],ls=style,marker='o' if method=='equal_width' else 's',ms=2,label=scenario+' '+('width' if method=='equal_width' else 'frequency'))
        ax.set_title(title,fontsize=8);ax.set_xlabel(r'Weighted within-bin $\mathrm{Var}(\sqrt{\eta})$');ax.grid(alpha=.15)
        ax.ticklabel_format(axis='x',useOffset=False,style='sci',scilimits=(0,0),useMathText=True)
    axes[0].set_ylabel('Sum proxy penalties / valid signals (bits/use)');axes[0].legend(frameon=False,fontsize=5.4)
    save(fig,'fig06_variance_penalty_tradeoff')
