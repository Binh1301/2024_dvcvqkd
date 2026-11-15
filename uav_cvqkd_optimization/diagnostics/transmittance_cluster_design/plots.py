"""Five figures of coarse effective-transmittance proxies, not measured eta/T_hat."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def ecdf_plot_points(x,cdf,left,right):
    x,cdf=np.asarray(x,float),np.asarray(cdf,float)
    if len(x)==0:return x,cdf
    return np.r_[left,x,right],np.r_[0.,cdf,1.]


def make_figures(directory,packages,hist,cdf):
    out=directory/'figures';out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','DejaVu Serif'],
        'mathtext.fontset':'stix','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,
        'legend.fontsize':6,'axes.linewidth':.6,'pdf.fonttype':42})
    paths=list(dict.fromkeys(r['trajectory'] for r in packages));titles=['Stationary (illustrative)','Horizontal (illustrative)','Circle (illustrative)']
    def data(path,case,accepted=None):
        return [r for r in packages if r['trajectory']==path and r['case']==case and (accepted is None or r['accepted']==accepted)]
    def save(fig,name):
        for ext in ('png','pdf'):fig.savefig(out/(name+'.'+ext),dpi=600)
        plt.close(fig)
    fig,axes=plt.subplots(2,3,figsize=(7.16,4.5),layout='constrained')
    for col,path in enumerate(paths):
        a=data(path,'A');cc=data(path,'C');t=[r['package_start_s'] for r in cc]
        axes[0,col].plot(t,[r['T_eff_slot_proxy'] for r in a],color='.5',ls='--',label='Clear effective proxy')
        axes[0,col].plot(t,[r['T_eff_slot_proxy'] for r in cc],color='#009e73',lw=.9,label='Cloud-attenuated effective proxy')
        rej=data(path,'C',False);axes[0,col].scatter([r['package_start_s'] for r in rej],[r['T_eff_slot_proxy'] for r in rej],
            marker='x',s=2,color='#d55e00',label='Rejected, still positive',rasterized=True)
        axes[1,col].plot(t,[r['cloud_attenuation_db'] for r in cc],color='#0072b2',lw=.8)
        axes[1,col].axhline(.1,color='#d55e00',ls='--',lw=.8,label='0.1 dB illustrative cutoff')
        axes[0,col].set_title(titles[col],fontsize=8)
        for row in range(2):axes[row,col].set(xlabel='Coarse record start time (s)',xlim=(0,1000));axes[row,col].grid(alpha=.15)
    axes[0,0].set_ylabel(r'Slot-effective proxy $T_{\mathrm{eff},k}$');axes[1,0].set_ylabel('Cloud attenuation (dB)')
    axes[0,0].legend(frameon=False,loc='lower left',fontsize=5.6);axes[1,0].legend(frameon=False)
    save(fig,'fig01_transmittance_time')
    fig,axes=plt.subplots(2,3,figsize=(7.16,4.5),layout='constrained')
    for col,path in enumerate(paths):
        h=[r for r in hist if r['trajectory']==path and r['case']=='C' and r['subset']=='all_modeled']
        accepted=[r for r in hist if r['trajectory']==path and r['case']=='C' and r['subset']=='accepted']
        rejected=[r for r in hist if r['trajectory']==path and r['case']=='C' and r['subset']=='rejected']
        x=np.array([(r['lower']+r['upper'])/2 for r in h]);width=np.array([r['upper']-r['lower'] for r in h])
        ac=np.array([r['packages'] for r in accepted]);rc=np.array([r['packages'] for r in rejected])
        axes[0,col].bar(x,ac,width=width,color='#0072b2',label='Accepted coarse records')
        axes[0,col].bar(x,rc,bottom=ac,width=width,color='.7',label='Rejected coarse records')
        eligible=np.array([r['eligible_key_signals'] for r in h]);pe=np.array([r['PE_signals'] for r in h]);rejected_signal=np.array([r['rejected_signals'] for r in h])
        axes[1,col].bar(x,eligible,width=width,color='#0072b2',label='Eligible uses (assumed rate)')
        axes[1,col].bar(x,pe,bottom=eligible,width=width,color='#d55e00',label='PE uses (assumed fraction)')
        axes[1,col].bar(x,rejected_signal,bottom=eligible+pe,width=width,color='.7',label='Rejected offered uses')
        axes[0,col].set_title(titles[col],fontsize=8)
        for row in range(2):axes[row,col].set_xlabel(r'Slot-effective proxy $T_{\mathrm{eff},k}$')
        axes[1,col].ticklabel_format(axis='y',style='sci',scilimits=(0,0),useMathText=True)
    axes[0,0].set_ylabel('Coarse records per bin');axes[1,0].set_ylabel('Assumed signal uses per bin')
    axes[0,0].legend(frameon=False);axes[1,0].legend(frameon=False)
    save(fig,'fig02_histogram_packages_signals')
    fig,axes=plt.subplots(1,3,figsize=(7.16,3.05));fig.subplots_adjust(left=.07,right=.98,bottom=.29,top=.88,wspace=.25)
    styles=[('A','all_modeled','package_uniform','.5','-','A: all coarse records'),
            ('B','accepted','package_uniform','#0072b2','--','B: accepted records'),
            ('C','all_modeled','package_uniform','#009e73','-','C: all modeled records'),
            ('C','accepted','package_uniform','#d55e00','--','C: accepted records'),
            ('C','all_modeled','eligible_key_signals','#cc79a7',':','C: eligible-signal weighted')]
    for ax,path,title in zip(axes,paths,titles):
        support=[r['T'] for r in cdf if r['trajectory']==path];lo,hi=min(support),max(support)
        pad=max((hi-lo)*.025,1e-4);left,right=max(0,lo-pad),min(1,hi+pad)
        for case,subset,weight,color,style,label in styles:
            points=[r for r in cdf if r['trajectory']==path and r['case']==case and r['subset']==subset and r['weight_basis']==weight]
            x,y=ecdf_plot_points([r['T'] for r in points],[r['cdf'] for r in points],left,right)
            ax.step(x,y,where='post',color=color,ls=style,label=label,lw=1.2 if case=='A' else .9)
        ax.set(xlabel=r'Slot-effective proxy $T_{\mathrm{eff},k}$',ylim=(0,1.02));ax.set_title(title,fontsize=8);ax.grid(alpha=.15)
    axes[0].set_ylabel('Empirical cumulative probability')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False,fontsize=6,bbox_to_anchor=(.52,.01))
    save(fig,'fig03_empirical_CDF')
    fig,axes=plt.subplots(1,3,figsize=(7.16,2.9),layout='constrained');maximum=max(r['cloud_attenuation_db'] for r in packages)
    for ax,path,title in zip(axes,paths,titles):
        a=data(path,'A');cc=data(path,'C');L=np.array([r['link_distance_m']/1000 for r in cc])
        ax.scatter(L,[r['T_eff_slot_proxy'] for r in a],s=3,color='.5',label='Clear proxy',rasterized=True)
        image=ax.scatter(L,[r['T_eff_slot_proxy'] for r in cc],s=3,c=[r['cloud_attenuation_db'] for r in cc],
            cmap='viridis',vmin=0,vmax=maximum,rasterized=True)
        ax.set(xlabel='Actual-position link distance (km)',ylim=(0,.24));ax.set_title(title,fontsize=8)
        if np.ptp(L)==0:ax.set_xlim(L[0]-.0005,L[0]+.0005);ax.set_xticks([L[0]]);ax.text(.05,.07,'Link distance is constant',transform=ax.transAxes,fontsize=6)
        else:ax.ticklabel_format(axis='x',style='plain',useOffset=False);ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(3))
        ax.grid(alpha=.15)
    axes[0].set_ylabel(r'Slot-effective proxy $T_{\mathrm{eff},k}$');axes[0].legend(frameon=False)
    fig.colorbar(image,ax=axes.ravel().tolist(),fraction=.025,pad=.02,label='Saved cloud attenuation (dB)')
    save(fig,'fig04_transmittance_link_distance')
    fig,axes=plt.subplots(1,3,figsize=(7.16,2.9),layout='constrained')
    from run import describe
    for ax,path,title in zip(axes,paths,titles):
        selections=[data(path,'A'),data(path,'B',True),data(path,'C'),data(path,'C',True),data(path,'C',False)]
        names=['A all','B acc.','C all','C acc.','C rej.'];boxes=[]
        for selected,label in zip(selections,names):
            values=np.array([r['T_eff_slot_proxy'] for r in selected]);s=describe(values,np.ones(len(values)))
            boxes.append(dict(label=label,med=s['P50'],q1=s['P25'],q3=s['P75'],whislo=s['P5'],whishi=s['P95'],
                fliers=values[(values<s['P5'])|(values>s['P95'])]))
        artists=ax.bxp(boxes,showfliers=True,patch_artist=True,widths=.6,flierprops=dict(marker='.',markersize=1.3,alpha=.4),medianprops=dict(color='black',lw=.8))
        for patch,color in zip(artists['boxes'],('.7','#0072b2','#009e73','#d55e00','#cc79a7')):patch.set_facecolor(color);patch.set_alpha(.55)
        ax.set(ylim=(0,.24));ax.set_title(title,fontsize=8);ax.tick_params(axis='x',rotation=35,labelsize=6);ax.grid(axis='y',alpha=.15)
    axes[0].set_ylabel(r'Slot-effective proxy $T_{\mathrm{eff},k}$')
    save(fig,'fig05_clear_cloud_distributions')
