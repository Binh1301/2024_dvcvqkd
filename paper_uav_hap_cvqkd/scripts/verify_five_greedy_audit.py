"""Independent saved-artifact checks for the bounded five-greedy diagnostic."""
from pathlib import Path
import argparse
import ast
import csv
import json
import sys
import zipfile
import numpy as np
from PIL import Image,ImageColor

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.uav_algorithm_animation import DemoConfig,candidates,minimum_power_speed,power
from scripts.make_uav_lce_gifs import sha,save


def verify(out):
    cfg=json.loads((out/'config/simulation_config.json').read_text())
    c=DemoConfig(**cfg['uav']);source=ROOT/cfg['cloud_source']
    prediction=cfg.get('one_step_prediction',False)
    assert sha(source)==cfg['cloud_sha256']
    with np.load(source,allow_pickle=False) as f:
        G,masks,A,thresholds=f['gaussian'],f['masks'],f['attenuation_db'],f['thresholds']
    np.testing.assert_array_equal(masks,(G[None]>thresholds[:,None,None,None]).astype(np.uint8))
    assert np.all(masks[0]<=masks[1]) and np.all(masks[1]<=masks[2])
    actions=decisions=clear_violations=candidate_count=0
    max_error=0.;rows=list(csv.DictReader((out/'data/algorithm_summary.csv').open()))
    dref,eref=cfg['D_ref_m'],cfg['E_ref_j']
    fraction=(c.cloud_screen_altitude_m-c.uav_altitude_m)/(c.hap_altitude_m-c.uav_altitude_m)

    def block(q,si,k,forecast=False):
        projected=(1-fraction)*q+fraction*np.asarray(c.center_xy)
        if forecast:
            projected=(projected-np.array([c.wind_x_m_s*c.dt_s,0.]))%c.side_m
        ix=np.minimum((projected[:,0]/(c.side_m/masks.shape[-1])).astype(int),masks.shape[-1]-1)
        iy=np.minimum((projected[:,1]/(c.side_m/masks.shape[-2])).astype(int),masks.shape[-2]-1)
        return masks[si,k,iy,ix]

    vme=minimum_power_speed(c);saved_arrays={}
    for si,s in enumerate(cfg['experiment']['scenarios']):
        with np.load(out/f'data/{s["name"]}_simulation.npz',allow_pickle=False) as f:a={key:f[key] for key in f.files}
        saved_arrays[s['name']]=a
        for alg in range(5):
            K=int(a['K'][alg]);spent=0.;selected_clear=actual_changed=clear_slots=pred_clear=pred_false=pred_correct=0
            np.testing.assert_array_equal(a['q'][alg,0],c.initial_xy)
            assert a['remaining'][alg,0]==c.energy_j
            for k in range(a['q'].shape[1]):
                assert a['current_blockage'][alg,k]==int(block(a['q'][alg,k:k+1],si,k)[0])
                if a['mode'][alg,k]=='MISSION_COMPLETED':continue
                decisions+=1
                generated=candidates(a['q'][alg,k],a['remaining'][alg,k],0.,c,vme)
                q=generated['q'];energy=c.dt_s*power(np.linalg.norm(q-a['q'][alg,k],axis=1)/c.dt_s)
                distance=np.linalg.norm(q-np.asarray(c.center_xy),axis=1)
                F=np.all((q>=0)&(q<=c.side_m),axis=1)&(generated['d']<=c.vmax_m_s*c.dt_s+1e-9)&(energy<=a['remaining'][alg,k])
                np.testing.assert_array_equal(q,a['candidate_q'][alg,k])
                np.testing.assert_allclose(energy,a['E'][alg,k],rtol=0,atol=1e-10)
                np.testing.assert_array_equal(F,a['feasible'][alg,k])
                B=np.full(len(F),255,np.uint8);B[F]=block(q[F],si,k)
                np.testing.assert_array_equal(B,a['candidate_blockage'][alg,k])
                selection_B=B
                if prediction:
                    predicted=np.full(len(F),255,np.uint8);predicted[F]=block(q[F],si,k,forecast=True)
                    np.testing.assert_array_equal(predicted,a['candidate_predicted_blockage'][alg,k])
                    selection_B=predicted
                clear=F&(selection_B==0)
                eligible=np.zeros_like(F) if alg==0 else clear if clear.any() else F
                if alg==0:eligible[0]=F[0]
                np.testing.assert_array_equal(eligible,a['eligible'][alg,k])
                rho=float(a['remaining'][alg,k]/c.energy_j)
                weight=min(10.,cfg['protocol']['lambda0']/max(rho,.1)) if alg==4 else cfg['protocol']['lambda_edg']
                assert a['lambda'][alg,k]==weight and a['rho'][alg,k]==rho
                score=distance/dref+weight*energy/eref
                np.testing.assert_allclose(a['D_norm'][alg,k],distance/dref,atol=1e-14,rtol=0)
                np.testing.assert_allclose(a['E_norm'][alg,k],energy/eref,atol=1e-14,rtol=0)
                np.testing.assert_allclose(a['S'][alg,k],score,atol=1e-13,rtol=0)
                ids=np.flatnonzero(eligible);j=int(a['selected'][alg,k]);candidate_count+=len(F)
                if not len(ids):
                    assert j==-1 and k==K
                    continue
                cost=distance if alg==1 else energy if alg==2 else score
                ties=ids[np.abs(cost[ids]-cost[ids].min())<=1e-10]
                ties=ties[np.abs(distance[ties]-distance[ties].min())<=1e-10]
                assert j==(0 if alg==0 else int(ties.min()))
                if alg and clear.any():
                    clear_violations+=int(selection_B[j]!=0)
                assert k<K
                np.testing.assert_array_equal(a['q'][alg,k+1],q[j])
                assert generated['d'][j]<=c.vmax_m_s*c.dt_s+1e-9
                max_error=max(max_error,abs(a['energy'][alg,k+1]-energy[j]),
                    abs(a['remaining'][alg,k]-a['remaining'][alg,k+1]-energy[j]))
                spent+=float(energy[j]);actions+=1
                actual=int(block(q[j:j+1],si,k+1)[0]);clear_slots+=1-actual
                if B[j]==0:selected_clear+=1;actual_changed+=actual
                if prediction and selection_B[j]==0:pred_clear+=1;pred_false+=actual
                if prediction:pred_correct+=int(selection_B[j])==actual
            assert spent<=c.energy_j+1e-8 and a['remaining'][alg,K]>=0
            assert abs(spent+a['remaining'][alg,K]-c.energy_j)<1e-7
            row=next(r for r in rows if r['scenario']==s['name'] and int(r['algorithm_id'])==alg)
            assert int(row['active_slots'])==K and int(row['clear_slots'])==clear_slots
            assert int(row['selected_clear_count'])==selected_clear
            assert int(row['clear_to_actual_blocked_count'])==actual_changed
            expected=actual_changed/selected_clear if selected_clear else None
            actual=float(row['p_actual_blocked_given_selected_clear']) if row['p_actual_blocked_given_selected_clear'] else None
            assert actual==expected
            if prediction:
                assert int(row['predicted_clear_count'])==pred_clear
                assert int(row['predicted_clear_actual_blocked_count'])==pred_false
                expected=pred_false/pred_clear if pred_clear else None
                actual=float(row['p_actual_blocked_given_predicted_clear']) if row['p_actual_blocked_given_predicted_clear'] else None
                assert actual==expected
                assert abs(float(row['prediction_accuracy'])-pred_correct/K)<1e-14
            assert abs(float(row['energy_used_j'])-spent)<1e-7
            assert abs(float(row['travel_m'])-np.linalg.norm(np.diff(a['q'][alg,:K+1],axis=0),axis=1).sum())<1e-7
    assert clear_violations==0 and max_error<1e-7 and len(rows)==15
    if prediction:
        with (out/'data/candidates.csv').open(newline='') as f:
            for row in csv.DictReader(f):
                a=saved_arrays[row['scenario']];alg,k,i=map(int,[row['algorithm_id'],row['decision_slot'],row['candidate_id']])
                assert int(row['blocked'])==a['candidate_blockage'][alg,k,i]
                assert int(row['predicted_blocked'])==a['candidate_predicted_blockage'][alg,k,i]
        with (out/'data/decisions.csv').open(newline='') as f:
            for row in csv.DictReader(f):
                a=saved_arrays[row['scenario']];alg,k=int(row['algorithm_id']),int(row['decision_slot'])
                if row['selected_id']:
                    j=int(row['selected_id'])
                    assert int(row['selected_blocked'])==a['candidate_blockage'][alg,k,j]
                    assert int(row['selected_predicted_blocked'])==a['candidate_predicted_blockage'][alg,k,j]
                    assert int(row['actual_arrival_blocked'])==a['current_blockage'][alg,k+1]
    protected=json.loads((out/'backup/protected_results.json').read_text())
    for path,digest in protected.items():assert sha(ROOT/path)==digest,path
    old=zipfile.ZipFile(out/'backup/source_before_changes.zip')
    for path in ['src/uav_algorithm_animation.py','src/uav_lce_comparison.py']:
        assert (ROOT/path).read_bytes()==old.read(path),path
    before=ast.parse(old.read('src/ibrahim_cloud.py').decode('utf-8-sig'))
    after=ast.parse((ROOT/'src/ibrahim_cloud.py').read_text(encoding='utf-8-sig'))
    new={n.name:ast.dump(n,include_attributes=False) for n in after.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    for n in before.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)):assert ast.dump(n,include_attributes=False)==new[n.name],n.name
    receipts=json.loads((out/'logs/render_receipt.json').read_text());gif_checks=[]
    for path,receipt in receipts.items():
        target=out/path;assert sha(target)==receipt['sha256']
        gif=Image.open(target);duration=0;maes=[];retention=[]
        for frame in range(gif.n_frames):
            gif.seek(frame);gif.convert('RGB').load();duration+=gif.info.get('duration',0)
        assert duration==len(receipt['source_slots'])*1000/receipt['fps']
        for tag,frame in [('first',0),('middle',len(receipt['source_slots'])//2),('last',len(receipt['source_slots'])-1)]:
            assert gif.n_frames==len(receipt['source_slots'])
            gif.seek(frame);encoded=np.asarray(gif.convert('RGB'),int)
            reference=np.asarray(Image.open(out/'figures/qa'/f'{target.stem}_{tag}.png').convert('RGB'),int)
            assert encoded.shape==reference.shape
            error=float(np.abs(encoded-reference).mean());maes.append(error);assert error<3.
            for color in ['white','black','#185ac5','#c92e35','#168649','#8b3fc5']:
                rgb=ImageColor.getrgb(color);positions=np.all(reference==rgb,axis=2)
                if positions.any():
                    fraction_kept=float(np.mean(np.all(encoded[positions]==rgb,axis=1)))
                    retention.append(fraction_kept);assert fraction_kept>.999
        gif_checks.append(dict(path=path,frames=gif.n_frames,duration_ms=duration,
            sample_mae_rgb=maes,minimum_categorical_retention=min(retention)))
    assert len(gif_checks)==(12 if prediction else 11)
    if prediction:
        assert all(g['frames']>1 for g in gif_checks)
        for s in cfg['experiment']['scenarios']:
            receipt=receipts[f'trajectory/uav_trajectory_{s["name"]}.gif']
            assert receipt['source_slots']==list(range(len(receipt['source_slots'])))
    result=dict(status='CURRENTLY_VERIFIED_PASS',actions=actions,decisions=decisions,
        candidates=candidate_count,clear_first_violations=clear_violations,maximum_energy_error_j=max_error,
        protected_old_files=len(protected),physical_modules_byte_identical=True,
        original_cloud_generator_AST_identical=True,gaussian_source_sha256=cfg['cloud_sha256'],
        one_step_prediction=prediction,gifs=gif_checks)
    save(out/'audit/independent_verification.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='gifs'},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'results/five_greedy_audit_20261126')
    verify(parser.parse_args().output.resolve())
