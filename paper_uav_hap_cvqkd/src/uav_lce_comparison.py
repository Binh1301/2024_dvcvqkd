"""Independent four-policy simulation using the continuous speed-power LCE."""
import numpy as np
from scipy.optimize import brentq
from src.uav_algorithm_animation import (
    DemoConfig, NAMES, power, minimum_power_speed, candidates as raw_candidates,
    normalized, choose, clear_time, cloud_intersection,
)


def power_derivative(v):
    """Analytic derivative of the inherited rotary-wing power, same parameters."""
    v=np.asarray(v,dtype=float)
    rho,area=1.225,np.pi*.5**2
    p0=.012/8*rho*.05*area*400**3*.5**3
    pi=1.1*100**1.5/np.sqrt(2*rho*area)
    v0=np.sqrt(100/(2*rho*area))
    x=v*v/(2*v0*v0)
    f=1/np.sqrt(np.sqrt(1+x*x)+x)
    return 6*p0*v/200**2-pi*f*v/(2*v0*v0*np.sqrt(1+x*x))+1.5*.3*rho*.05*area*v*v


class RotaryWingLCE:
    """LCE of P(v) on [0,vmax], for nonnegative collinear speed time sharing.

    Here it is the hover-to-tangent chord followed by the original convex branch.
    This is not P(d/dt), nor a minimum over 2D loitering or acceleration dynamics.
    """
    def __init__(self,vmax=35.):
        if not np.isfinite(vmax) or vmax<=0:
            raise ValueError('Positive finite vmax required')
        self.vmax=float(vmax)
        self.hover=float(power(0))
        g=lambda v:float(v*power_derivative(v)-(power(v)-self.hover))
        grid=np.linspace(min(1e-4,self.vmax/100),self.vmax,2049)
        values=np.array([g(v) for v in grid])
        roots=[brentq(g,a,b,xtol=1e-12) for a,b,ga,gb in zip(grid[:-1],grid[1:],values[:-1],values[1:]) if ga<0<=gb]
        choices=roots+[self.vmax]
        self.tangent=min(choices,key=lambda v:float((power(v)-self.hover)/v))
        self.slope=float((power(self.tangent)-self.hover)/self.tangent)
        probe=np.linspace(0,self.vmax,20001)
        envelope=self.average_power(probe)
        # Numerical software guard, not a physical/numerical certification theorem.
        if np.max(envelope-power(probe))>1e-8:
            raise ValueError('Unsupported power shape: chord is not a lower support')
        slopes=np.diff(envelope)/np.diff(probe)
        if np.min(np.diff(slopes)) < -1e-7:
            raise ValueError('Unsupported power shape: envelope not convex')
        self.checks=dict(sample_nodes=len(probe),maximum_above_power_w=float(np.max(envelope-power(probe))),
            minimum_slope_increment=float(np.min(np.diff(slopes))),
            tangency_residual=abs(g(self.tangent)) if self.tangent<self.vmax else None,
            status='NUMERICALLY_CHECKED_NOT_INTERVAL_CERTIFIED')

    def average_power(self,v):
        v=np.asarray(v,dtype=float)
        if not np.isfinite(v).all() or np.any(v<0) or np.any(v>self.vmax+1e-9):
            raise ValueError('Speed outside envelope domain')
        v=np.minimum(v,self.vmax)
        return np.where(v<=self.tangent,self.hover+self.slope*v,power(v))

    def energy(self,d,dt):
        if not np.isfinite(dt) or dt<=0:
            raise ValueError('Positive finite slot duration required')
        return dt*self.average_power(np.asarray(d,dtype=float)/dt)

    def profile(self,d,dt):
        """Energy-attaining deterministic order: hover first, then fly forward."""
        self.energy(d,dt)
        speed=float(d/dt)
        if speed<=self.tangent:
            fly=float(d/self.tangent)
            return dt-fly,fly,self.tangent
        return 0.,dt,speed


def lce_candidates(q,remaining,heading,config,lce,v_me):
    r=raw_candidates(q,remaining,heading,config,v_me)
    r['E']=np.asarray(lce.energy(r['d'],config.dt_s))
    r['feasible']=r['inside']&r['speed_ok']&(r['E']<=remaining)
    r['D_norm']=normalized(r['D'],r['feasible'])
    r['E_norm']=normalized(r['E'],r['feasible'])
    r['S']=r['D_norm']+config.lambda_energy*r['E_norm']
    return r


def simulate_lce(config=DemoConfig()):
    for value in [config.dt_s,config.energy_j,config.vmax_m_s]:
        if not np.isfinite(value) or value<=0:raise ValueError('Positive finite dt/energy/vmax required')
    if not np.isfinite(config.lambda_energy) or config.lambda_energy<0:
        raise ValueError('lambda must be finite and nonnegative')
    if not np.all((np.asarray(config.initial_xy)>=0)&(np.asarray(config.initial_xy)<=config.side_m)):
        raise ValueError('Initial position outside square')
    lce=RotaryWingLCE(config.vmax_m_s)
    v_me=minimum_power_speed(config)
    missions=[]
    for alg in range(4):
        q=np.array(config.initial_xy);remaining=config.energy_j;heading=0.
        states=[dict(q=q.copy(),remaining=remaining,energy=0.,travel=0.,
                     distance=float(np.linalg.norm(q-config.center_xy)))]
        records=[]
        for k in range(10000):
            r=lce_candidates(q,remaining,heading,config,lce,v_me)
            selected=choose(r,alg);r['selected']=selected;records.append(r)
            if selected is None:break
            energy=float(power(0)*config.dt_s) if alg==0 else float(r['E'][selected])
            q=r['q'][selected].copy();remaining-=energy
            if r['d'][selected]>1e-10:heading=float(r['angle'][selected])
            states.append(dict(q=q.copy(),remaining=remaining,energy=energy,
                travel=states[-1]['travel']+float(r['d'][selected]),distance=float(r['D'][selected])))
        else:raise RuntimeError('Mission exceeds bounded illustration limit')
        missions.append(dict(name=NAMES[alg],states=states,records=records))
    return missions,lce,v_me


def profile_clear_time(q0,q1,k,cloud,config,lce):
    distance=float(np.linalg.norm(q1-q0))
    hover,flight,_=lce.profile(distance,config.dt_s)
    total=clear_time(q0,q0,k,cloud,config,hover/config.dt_s) if hover>0 else 0.
    if flight>0:
        total+=clear_time(q0,q1,k+hover/config.dt_s,cloud,config,flight/config.dt_s)
    return float(total)


def evaluate_lce_communication(missions,cloud,config,lce):
    for mission in missions:
        total=0.;mission['states'][0]['clear_total']=0.;mission['states'][0]['clear_slot']=0.
        for k,(a,b) in enumerate(zip(mission['states'][:-1],mission['states'][1:])):
            duration=profile_clear_time(a['q'],b['q'],k,cloud,config,lce)
            total+=duration;b['clear_slot']=duration;b['clear_total']=total
        states=mission['states'];last=states[-1]
        mission['summary']=dict(name=mission['name'],operational_time_s=(len(states)-1)*config.dt_s,
            slots=len(states)-1,energy_used_j=config.energy_j-last['remaining'],remaining_j=last['remaining'],
            travel_m=last['travel'],unblocked_time_s=total,
            mean_center_distance_m=float(np.mean([s['distance'] for s in states[1:]])) if len(states)>1 else None,
            final_xy=last['q'].tolist())


def channel_inputs(q,k,fields,config):
    screen=cloud_intersection(np.asarray(q),config)
    reference=screen.copy();reference[0]-=config.wind_x_m_s*k*config.dt_s
    ix,iy=np.floor(reference/40).astype(int)
    if not(0<=iy<fields['attenuation_db'].shape[0] and 0<=ix<fields['attenuation_db'].shape[1]):
        raise ValueError('Outside saved cloud domain; no extrapolation or wrap')
    horizontal=float(np.linalg.norm(np.asarray(q)-config.center_xy))
    dh=config.hap_altitude_m-config.uav_altitude_m
    return dict(screen_x_m=float(screen[0]),screen_y_m=float(screen[1]),
        reference_x_m=float(reference[0]),reference_y_m=float(reference[1]),
        clwc_mg_m3=float(fields['clwc_g_m3'][iy,ix]*1000),
        cloud_attenuation_db=float(fields['attenuation_db'][iy,ix]),
        cloud_transmittance=float(fields['physical_transmittance'][iy,ix]),
        cloud_blocked=bool(fields['attenuation_db'][iy,ix]>=.1),
        link_distance_m=float(np.hypot(horizontal,dh)),zenith_deg=float(np.degrees(np.arctan2(horizontal,dh))),
        clear_channel_pdf='',total_channel_transmittance='',cluster_id='',finite_size_key_bits='',
        channel_status='PENDING_VALIDATED_CLEAR_CHANNEL_PDF_AND_FINITE_SIZE_METHOD')
