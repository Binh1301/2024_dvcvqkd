"""Produce a traceable 42s 1080p illustrative comparison, no finite-size keys."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.uav_algorithm_animation import (
    DemoConfig, NAMES, power, simulate, evaluate_communication, configuration_dict,
    cloud_intersection, clear_time,
)

COLORS = ['#77838f', '#2373b6', '#d97b23', '#259468']
NAVY, INK, MUTED = '#163551', '#263c51', '#62788c'
FPS, SECONDS = 30, 42
SOURCE = ROOT / 'results/cloud_panorama_16km_20261115_v2/panorama.npz'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(p, obj):
    p.write_bytes((json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False)+'\n').encode())


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    c = DemoConfig()
    source_digest = sha(SOURCE)
    with np.load(SOURCE) as source:
        cloud = source['binary_classification']
    missions, v_me = simulate(c)
    evaluate_communication(missions, cloud, c)
    T = max(len(m['states'])-1 for m in missions)
    C = len(missions[0]['records'][0]['q'])
    arrays = dict(K=np.array([len(m['states'])-1 for m in missions]),
                  q=np.empty((4, T+1, 2)), remaining=np.empty((4, T+1)),
                  energy=np.empty((4, T+1)), travel=np.empty((4, T+1)),
                  distance=np.empty((4, T+1)), clear_total=np.empty((4, T+1)),
                  clear_slot=np.zeros((4, T+1)), selected=np.full((4, T+1), -1, dtype=int),
                  candidate_q=np.full((4, T+1, C, 2), np.nan),
                  feasible=np.zeros((4, T+1, C), dtype=bool))
    for key in ['d', 'D', 'E', 'D_norm', 'E_norm', 'S']:
        arrays['candidate_'+key] = np.full((4, T+1, C), np.nan)
    with (out/'candidate_evaluations.csv').open('w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['algorithm', 'slot', 'candidate', 'x_m', 'y_m', 'move_m', 'center_m',
                         'energy_j', 'feasible', 'D_norm', 'E_norm', 'score', 'selected'])
        for alg, mission in enumerate(missions):
            for k in range(T+1):
                state = mission['states'][min(k, len(mission['states'])-1)]
                for key in ['q', 'remaining', 'energy', 'travel', 'distance', 'clear_total']:
                    arrays[key][alg, k] = state[key]
                arrays['clear_slot'][alg, k] = state.get('clear_slot', 0.)
            for k, record in enumerate(mission['records']):
                arrays['candidate_q'][alg, k] = record['q']
                arrays['feasible'][alg, k] = record['feasible']
                arrays['selected'][alg, k] = -1 if record['selected'] is None else record['selected']
                for key in ['d', 'D', 'E', 'D_norm', 'E_norm', 'S']:
                    arrays['candidate_'+key][alg, k] = record[key]
                for j, q in enumerate(record['q']):
                    values = [float(record[key][j]) if np.isfinite(record[key][j]) else ''
                              for key in ['D_norm', 'E_norm', 'S']]
                    writer.writerow([NAMES[alg], k, j, *q, record['d'][j], record['D'][j],
                        record['E'][j], bool(record['feasible'][j]), *values, j == record['selected']])
    np.savez_compressed(out/'simulation.npz', **arrays)
    save(out/'configuration.json', configuration_dict(c))
    save(out/'summary.json', dict(missions=[m['summary'] for m in missions], v_me_m_s=v_me,
        hover_power_w=float(power(0)), minimum_power_w=float(power(v_me)),
        simulated_final_time_s=T, video_seconds=SECONDS, FPS=FPS, frame_count=SECONDS*FPS,
        cloud_source=SOURCE.relative_to(ROOT).as_posix(), cloud_sha256=source_digest,
        cloud_motion='Shared frozen reference, -5m/s, no wrapping',
        valid_time_method='Exact residence in piecewise-constant advected screen cells along each linear leg',
        candidate_count=C, finite_size_key_results=None, algorithm_ranking=None,
        QKD_or_channel_evaluator_executed=False,
        producer_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in
            [Path(__file__), ROOT/'src/uav_algorithm_animation.py']},
        frozen_actual_sha256=sha(ROOT/'docs/FINAL_MODEL_SPEC.md'),
        scope='ILLUSTRATIVE_CONSTANT_SPEED_POLICY_DEMONSTRATION_NOT_PUBLICATION_EVALUATION'))
    assert sha(SOURCE) == source_digest
    print(json.dumps([m['summary'] for m in missions], indent=2))


class Movie:
    def __init__(self, out):
        self.out = out
        self.summary = json.loads((out/'summary.json').read_text())
        with np.load(out/'simulation.npz') as source:
            self.data = {k:source[k] for k in source.files}
        with np.load(SOURCE) as source:
            self.cloud = source['binary_classification']
        self.c = DemoConfig()
        self.T = self.summary['simulated_final_time_s']
        self.cloud_texture = Image.fromarray(np.flipud(self.cloud*100).astype('uint8'))
        self.fonts = {}
        for size in [11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 24, 28, 32, 36]:
            for bold in [False, True]:
                self.fonts[size, bold] = ImageFont.truetype(
                    'C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf', size)

    def text(self, draw, xy, text, size=16, color=INK, bold=False):
        draw.text(xy, str(text), font=self.fonts[size, bold], fill=color)

    def dashed(self, draw, p0, p1, color, width=2, dash=7):
        p0, p1 = np.array(p0, float), np.array(p1, float)
        distance = np.linalg.norm(p1-p0)
        if distance < 1:
            return
        for a in np.arange(0, distance, dash*2):
            b = min(a+dash, distance)
            draw.line([tuple(p0+(p1-p0)*a/distance), tuple(p0+(p1-p0)*b/distance)], fill=color, width=width)

    @staticmethod
    def star(draw, x, y):
        points = [(x+(14 if k%2 == 0 else 5.5)*np.sin(k*np.pi/5),
                   y-(14 if k%2 == 0 else 5.5)*np.cos(k*np.pi/5)) for k in range(10)]
        draw.polygon(points, fill='#d53b45')

    @staticmethod
    def drone(draw, x, y, color):
        draw.line((x-7, y-7, x+7, y+7), fill=color, width=3)
        draw.line((x-7, y+7, x+7, y-7), fill=color, width=3)
        for a, b in [(-7,-7), (-7,7), (7,-7), (7,7)]:
            draw.ellipse((x+a-4, y+b-4, x+a+4, y+b+4), fill='white', outline=color, width=2)
        draw.ellipse((x-3,y-3,x+3,y+3), fill=color)

    def clock(self, seconds):
        # Detail stages pause physical time for inspection; all four maps share it.
        segments = [(0,2,'detail',0), (2,8,'detail',0), (8,14,'fast',(1,30)),
                    (14,19,'detail',30), (19,27,'fast',(31,self.T-1)),
                    (27,31,'detail',self.T-1), (31,33,'fast',(self.T,self.T)),
                    (33,37,'flow',self.T), (37,42,'final',self.T)]
        for a,b,kind,value in segments:
            if a <= seconds < b:
                u = (seconds-a)/(b-a)
                if kind == 'fast':
                    t = value[0]+u*(value[1]-value[0])
                    return t, int(np.floor(t)), 5, t%1, 'Accelerated mission evolution', kind
                if kind in ['final','flow']:
                    return float(value), value, 6, 1., 'Final measured comparison', kind
                phase = 0 if seconds < 2 else min(6, int(u*7))
                fraction = (u*7)%1
                motion = fraction if phase == 5 else (1. if phase == 6 else 0.)
                stage = ['1 Current position','2 Reachable movement circle','3 Generate candidates',
                         '4 Evaluate objectives','5 Select minimum cost','6 Move UAV','7 Update energy / trajectory'][phase]
                return value+motion, value, phase, motion, stage, kind
        return float(self.T), self.T, 6, 1., 'Final comparison', 'flow'

    def background_cloud(self, t):
        # One shared texture for all four panels. Affine translation is display only;
        # link accounting uses exact binary cells rather than smoothed display pixels.
        alpha = self.cloud_texture.transform((300,300), Image.Transform.AFFINE,
            (1/6,0,5*t/40,0,1/6,0), resample=Image.Resampling.BICUBIC)
        patch = Image.new('RGBA',(300,300),(105,137,160,0))
        patch.putalpha(alpha)
        return patch

    def panel(self, image, alg, left, top, t, k, phase, motion, kind, cloud):
        draw = ImageDraw.Draw(image)
        color = COLORS[alg]
        draw.rounded_rectangle((left,top,left+912,top+420),radius=12,fill='white',outline='#d4e0ea',width=2)
        draw.rounded_rectangle((left,top,left+912,top+40),radius=10,fill=NAVY)
        self.text(draw,(left+16,top+7),f'{alg+1}. {NAMES[alg]}',22,'white',True)
        K = int(self.data['K'][alg])
        active = k < K and kind not in ['final','flow']
        kk = min(k,K)
        fraction = motion if active else 0.
        q0 = self.data['q'][alg,kk]
        q1 = self.data['q'][alg,min(kk+1,K)]
        q = q0+fraction*(q1-q0)
        remaining = self.data['remaining'][alg,kk]-fraction*self.data['energy'][alg,min(kk+1,K)]
        spent = self.c.energy_j-remaining
        travel = self.data['travel'][alg,kk]+fraction*np.linalg.norm(q1-q0)
        clear_total = self.data['clear_total'][alg,kk]
        if active:
            clear_total += clear_time(q0,q,k,self.cloud,self.c,fraction)
        mx, my = left+38, top+57
        tile = Image.new('RGBA',(300,300),'#fbfdff')
        tile.alpha_composite(cloud)
        md = ImageDraw.Draw(tile)
        for i in [0,150,299]:
            md.line((i,0,i,299), fill='#d7e2ec')
            md.line((0,i,299,i), fill='#d7e2ec')
        def point(v):
            return (float(v[0])*.15, 300-float(v[1])*.15)
        path = self.data['q'][alg,:kk+1]
        pts = [point(p) for p in path]+[point(q)]
        if len(pts)>1:
            md.line(pts,fill=color,width=3)
        center = point(self.c.center_xy)
        self.star(md,*center)
        self.text(md,(center[0]+12,center[1]-19),'Center / HAP Projection',11,'#b22d38')
        selected = int(self.data['selected'][alg,min(k,self.T)]) if active else -1
        if active and alg != 0 and phase >= 1 and kind != 'final':
            u = point(q0);r=self.c.vmax_m_s*.15
            for start in range(0,360,30):
                md.arc((u[0]-r,u[1]-r,u[0]+r,u[1]+r),start,start+15,fill='#516b82',width=1)
            if phase >= 2:
                raw = self.data['candidate_q'][alg,k]
                feasible = self.data['feasible'][alg,k]
                for p,f in zip(raw,feasible):
                    xx,yy=point(p)
                    if f:md.ellipse((xx-1,yy-1,xx+1,yy+1),fill='#8995a0')
                    else:
                        md.line((xx-2,yy-2,xx+2,yy+2),fill='#dc4b56')
                        md.line((xx-2,yy+2,xx+2,yy-2),fill='#dc4b56')
            if selected>=0 and phase>=3:
                target=point(self.data['candidate_q'][alg,k,selected])
                md.line([point(q0),target],fill='#2185cf',width=2)
                self.dashed(md,target,center,'#db8a2f',1,5)
                if phase>=4:md.ellipse((target[0]-4,target[1]-4,target[0]+4,target[1]+4),fill='#17ab65',outline='white')
        self.drone(md,*point(q),color if active else '#8494a3')
        image.paste(tile,(mx,my),tile)
        draw = ImageDraw.Draw(image)
        draw.rectangle((mx,my,mx+300,my+300),outline='#536c82',width=1)
        for value in [0,1000,2000]:
            xx=mx+value*.15;yy=my+300-value*.15
            self.text(draw,(xx-12,my+303),value,11,MUTED)
            self.text(draw,(mx-34,yy-6),value,11,MUTED)
        self.text(draw,(mx+270,my-17),'x (m)',12,MUTED)
        self.text(draw,(mx-32,my-17),'y (m)',12,MUTED)
        sx=left+365
        rules=['Q(k+1) = Q0;  E = P(0) dt','min D(q) = ||q - Qcenter||',
               'min E(q) = dt P(d(q)/dt)','min S(q) = Dnorm(q) + Enorm(q)']
        self.text(draw,(sx,top+55),rules[alg],18,color,True)
        explanations=['No adaptation. Fixed initial position.', 'Closest feasible candidate to the center.',
            'Lowest slot energy; not forced toward center.', 'Per-slot min-max normalization; lambda = 1.']
        self.text(draw,(sx,top+84),explanations[alg],15,MUTED)
        if not active:
            self.text(draw,(sx,top+135),'Mission completed',22,color,True)
            self.text(draw,(sx,top+170),'Insufficient remaining energy.',17,MUTED)
            self.text(draw,(sx,top+208),f'Operational time: {K} s',20)
            summary=self.summary['missions'][alg]
            self.text(draw,(sx,top+245),f'Mean center distance: {summary["average_distance_to_center_m"]:.1f} m',18)
        elif alg==0:
            self.text(draw,(sx,top+140),f'Hover power  P(0) = {float(power(0)):.1f} W',20,color,True)
            self.text(draw,(sx,top+176),'Clouds change the link gate, not the position.',16)
            self.text(draw,(sx,top+214),'Hover energy is charged every active second.',16)
        elif active and phase>=1:
            self.detail(draw,alg,sx,top+118,k,phase)
        if alg==2 and active:
            self.power_graph(draw,left+555,top+264)
        # Compact real-time dashboard; completed missions are not charged further.
        sidx=min(kk+1,K) if active else kk
        slot_energy=fraction*float(self.data['energy'][alg,sidx]) if active else 0.
        screen=cloud_intersection(q,self.c);screen[0]+=5*t
        ix,iy=np.floor(screen/40).astype(int)
        blocked=bool(self.cloud[iy,ix])
        status=('Blocked' if blocked else 'Clear') if active else 'Inactive'
        self.text(draw,(left+20,top+376),f'k {kk:3d}   Q ({q[0]:.0f}, {q[1]:.0f}) m   D {np.linalg.norm(q-np.array(self.c.center_xy)):.1f} m   '
                  f'Link: {status}',15)
        self.text(draw,(left+20,top+398),f'Slot spent {slot_energy:.1f} J   Used {spent:,.0f} J   Travel {travel:.1f} m   Unblocked {clear_total:.2f} s',14)
        bx,by=left+680,top+363
        draw.rounded_rectangle((bx,by,bx+207,by+18),radius=3,outline='#8da2b4',width=1)
        draw.rectangle((bx+2,by+2,bx+2+203*max(0,remaining/self.c.energy_j),by+16),fill=color)
        self.text(draw,(bx,by-21),f'Energy {remaining:,.0f} J ({100*remaining/self.c.energy_j:.1f}%)',13,MUTED)

    def detail(self, draw, alg, sx, y, k, phase):
        raw=self.data['candidate_q'][alg,k];feasible=self.data['feasible'][alg,k]
        q0=self.data['q'][alg,k];selected=int(self.data['selected'][alg,k])
        cx,cy=sx+80,y+91;scale=1.9
        draw.rounded_rectangle((sx,y,sx+162,y+182),radius=6,fill='#f3f7fa',outline='#d5e2eb')
        self.text(draw,(sx+7,y+4),'Local action zoom',12,MUTED)
        r=35*scale
        for angle in range(0,360,24):draw.arc((cx-r,cy-r,cx+r,cy+r),angle,angle+12,fill='#75899b',width=1)
        if phase>=2:
            for j,(p,f) in enumerate(zip(raw,feasible)):
                x1=cx+(p[0]-q0[0])*scale;y1=cy-(p[1]-q0[1])*scale
                if f:draw.ellipse((x1-2,y1-2,x1+2,y1+2),fill='#8a98a4')
                else:
                    draw.line((x1-3,y1-3,x1+3,y1+3),fill='#d74c56',width=1)
                    draw.line((x1-3,y1+3,x1+3,y1-3),fill='#d74c56',width=1)
        if selected>=0 and phase>=3:
            p=raw[selected];target=(cx+(p[0]-q0[0])*scale,cy-(p[1]-q0[1])*scale)
            draw.line([(cx,cy),target],fill='#2185cf',width=2)
            if phase>=4:draw.ellipse((target[0]-5,target[1]-5,target[0]+5,target[1]+5),fill='#18a661',outline='white',width=1)
            self.text(draw,(sx+5,y+162),f'd = {self.data["candidate_d"][alg,k,selected]:.2f} m',12,'#2185cf')
        draw.ellipse((cx-3,cy-3,cx+3,cy+3),fill=NAVY)
        tx=sx+180
        self.text(draw,(tx,y+3),f'{int(feasible.sum())}/{len(feasible)} feasible; r = 35 m',14,MUTED)
        if phase<3:
            self.text(draw,(tx,y+38),'Interior radii + current position',14)
            self.text(draw,(tx,y+64),'Bounds / speed / energy checked',14)
            return
        ids=[selected,0]
        for j in np.flatnonzero(feasible)[::-1]:
            if j not in ids:ids.append(int(j))
            if len(ids)==3:break
        ids=[j for j in ids if j>=0][:3]
        widths=[40,63,65,49,49,48]
        labels=['ID','D(m)','E(J)','Dn','En','S']
        x=tx
        for label,w in zip(labels,widths):
            self.text(draw,(x,y+32),label,12,MUTED,True);x+=w
        for row,j in enumerate(ids):
            yy=y+57+row*25
            if j==selected and phase>=4:draw.rectangle((tx-3,yy-3,tx+315,yy+20),fill='#e0f3e9')
            vals=[f'C{j:02d}',f'{self.data["candidate_D"][alg,k,j]:.1f}',f'{self.data["candidate_E"][alg,k,j]:.0f}']
            vals.extend(f'{self.data["candidate_"+key][alg,k,j]:.2f}' if feasible[j] else '--' for key in ['D_norm','E_norm','S'])
            x=tx
            for val,w in zip(vals,widths):self.text(draw,(x,yy),val,12);x+=w
        if alg==3:
            self.text(draw,(tx,y+139),'Dn = (D - Dmin) / (Dmax - Dmin)',12,MUTED)
            self.text(draw,(tx,y+160),'En: same rule for E; zero if range = 0',12,MUTED)
        elif alg!=2:
            self.text(draw,(tx,y+139),'Blue: movement d   Orange: center D',12,MUTED)
        if alg==1 and phase>=4 and selected>=0:
            self.text(draw,(tx,y+160),f'Selected C{selected:02d}: lowest objective',13,'#24855e',True)

    def power_graph(self,draw,x,y):
        vs=np.linspace(0,35,100);ps=power(vs)
        draw.rectangle((x,y,x+320,y+82),fill='white')
        self.text(draw,(x,y-16),'Nonlinear P(v): hovering need not be cheapest',12,MUTED)
        pts=[(x+20+v/35*275,y+56-(p-900)/600*55) for v,p in zip(vs,ps)]
        draw.line((x+20,y+6,x+20,y+56,x+300,y+56),fill='#8a9bac',width=1)
        draw.line(pts,fill=COLORS[2],width=2)
        vm=self.summary['v_me_m_s'];p=float(power(vm));xx=x+20+vm/35*275;yy=y+56-(p-900)/600*55
        draw.ellipse((xx-4,yy-4,xx+4,yy+4),fill='#259468')
        self.text(draw,(xx-45,yy-18),f'v_me={vm:.2f} m/s',11,'#24855e')
        self.text(draw,(x+2,y+2),'W',11,MUTED)
        self.text(draw,(x+260,y+58),'v (m/s)',11,MUTED)

    def frame(self, frame_number):
        seconds=frame_number/FPS
        t,k,phase,motion,stage,kind=self.clock(seconds)
        image=Image.new('RGB',(1920,1080),'#f3f7fb');draw=ImageDraw.Draw(image)
        self.text(draw,(30,20),'Comparison of UAV Position Optimization Algorithms',36,NAVY,True)
        self.text(draw,(32,65),'Energy Consumption and Distance-to-Center Trade-off in HAP-to-UAV CV-QKD',22,MUTED)
        self.text(draw,(33,106),f'Simulation time {t:6.1f} s   |   {stage}',20,NAVY,True)
        self.text(draw,(1110,107),'dt = 1 s   Emax = 240 kJ   vmax = 35 m/s   Wind = -5 m/s',17,MUTED)
        if kind=='flow':
            self.flow(image)
        else:
            cloud=self.background_cloud(t)
            for alg,(left,top) in enumerate([(24,148),(984,148),(24,586),(984,586)]):
                self.panel(image,alg,left,top,t,k,phase,motion,kind,cloud)
            if kind=='final':
                self.text(ImageDraw.Draw(image),(30,1022),'Measured illustration only: compare the displayed quantities; no algorithm ranking or key-value claims.',18,NAVY,True)
            else:
                self.text(ImageDraw.Draw(image),(30,1022),'Candidates: gray feasible / red infeasible / green selected. Clouds block communication, not flight.',17,MUTED)
        self.text(ImageDraw.Draw(image),(30,1051),'Illustrative binary link gate, A >= 0.1 dB. UAV/HAP: 1 / 20 km. Constant-speed legs; acceleration and landing energy omitted.',15,MUTED)
        return image

    def flow(self,image):
        draw=ImageDraw.Draw(image)
        self.text(draw,(60,165),'Post-trajectory processing',32,NAVY,True)
        self.text(draw,(60,210),'No finite-size key length is used for position selection.',22,MUTED)
        labels=[('UAV trajectory','Computed'),('Valid communication slots','Binary gate evaluated'),
                ('Position-dependent PDFs','Pending'),('Aggregate PDF','Pending'),
                ('Channel subdivision / clustering','Pending'),('Finite-size secret key evaluation','Under development')]
        for i,(title,status) in enumerate(labels):
            col=i%3;row=i//3;x=60+col*620;y=275+row*180
            draw.rounded_rectangle((x,y,x+560,y+125),radius=14,fill='white',outline='#c8d8e6',width=2)
            self.text(draw,(x+20,y+20),title,22,NAVY,True)
            self.text(draw,(x+20,y+70),status,20,'#27845f' if i<2 else '#ac7424')
            if col<2:
                draw.line((x+568,y+62,x+606,y+62),fill=MUTED,width=3)
                draw.polygon([(x+606,y+62),(x+596,y+56),(x+596,y+68)],fill=MUTED)
        draw.line([(1580,400),(1580,430),(340,430),(340,455)],fill=MUTED,width=3)
        draw.polygon([(340,455),(334,445),(346,445)],fill=MUTED)
        self.text(draw,(60,665),'Measured mission summaries',28,NAVY,True)
        for i,summary in enumerate(self.summary['missions']):
            x=60+i*465
            draw.rounded_rectangle((x,720,x+435,960),radius=12,fill='white',outline=COLORS[i],width=2)
            self.text(draw,(x+16,738),NAMES[i],18,COLORS[i],True)
            for j,line in enumerate([f'Time: {summary["operational_time_s"]:.0f} s',
                f'Energy: {summary["energy_used_j"]:,.0f} J',f'Unblocked: {summary["unblocked_time_s"]:.2f} s',
                f'Mean center distance: {summary["average_distance_to_center_m"]:.1f} m',
                f'Travel: {summary["distance_traveled_m"]:.1f} m']):
                self.text(draw,(x+16,780+j*30),line,18)


def render(out):
    movie=Movie(out)
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    command=[ffmpeg,'-y','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgb24',
             '-s','1920x1080','-r',str(FPS),'-i','-','-an','-c:v','libx264',
             '-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',
             str(out/'uav_algorithm_comparison.mp4')]
    with (out/'ffmpeg.log').open('wb') as log:
        process=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log)
        for i in range(FPS*SECONDS):
            frame=movie.frame(i)
            if i in [0,120,180,450,750,870,1050,1170]:
                frame.save(out/f'frame_{i:04d}.png')
            process.stdin.write(frame.tobytes())
            if i%(FPS*5)==0:print(f'Rendered {i}/{FPS*SECONDS} frames',flush=True)
        process.stdin.close()
        code=process.wait()
        if code:raise RuntimeError(f'ffmpeg failed: {code}; inspect ffmpeg.log')
    save(out/'render_receipt.json',dict(status='CURRENTLY_VERIFIED_PASS',resolution=[1920,1080],
        fps=FPS,frames=FPS*SECONDS,duration_s=SECONDS,video_sha256=sha(out/'uav_algorithm_comparison.mp4'),
        simulation_sha256=sha(out/'simulation.npz'),ffmpeg=ffmpeg,command=command,
        producer_sha256=sha(Path(__file__)),audio=False,codec='H264 / yuv420p / faststart'))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'results/uav_algorithm_animation_20261126')
    parser.add_argument('--render-only',action='store_true')
    args=parser.parse_args();out=args.output.resolve()
    if not args.render_only:build(out)
    render(out)
