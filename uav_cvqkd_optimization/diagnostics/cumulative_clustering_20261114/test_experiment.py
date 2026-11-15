import importlib.util
from pathlib import Path
import numpy as np
import pytest

spec=importlib.util.spec_from_file_location('cluster_experiment',Path(__file__).with_name('run.py'))
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)


def test_weighted_moments_use_mh_not_sqrt_effective_mean():
    result=d.aggregate_moments(np.array([.25,1]),np.array([.4,.9]),np.ones(2),np.array([1.,3.]),2.,.01,.005)
    assert result['mean_eta']==pytest.approx(.8125)
    assert result['mean_sqrt_eta']==pytest.approx(.775)
    assert result['T_f']==pytest.approx(.775**2)
    assert result['T_f']!=pytest.approx((.4**2+3*.9**2)/4)
    assert result['fading_variance']==pytest.approx(result['within_slot_variance']+result['between_slot_variance'])
    assert result['N_out']==pytest.approx(result['fading_variance']*2+.01*.8125+.005)


def test_empty_moments_do_not_fabricate_a_channel():
    assert d.aggregate_moments([],[],[],[],2,.01,.005) is None


def test_detector_noise_is_not_attenuated_twice():
    m1,mh,noise=d.slot_moments(np.array([.4]),np.array([.6]),np.ones(1),np.array([.25]),.0136,.005)
    assert m1[0]==.1 and mh[0]==.3
    assert noise[0]==pytest.approx(.0136*.1+.005)


@pytest.mark.parametrize('method',['equal_width','equal_frequency'])
def test_tie_safe_boundaries_and_exclusive_assignment(method):
    labels,edges=d.assign_bins(np.array([.1,.1,.2,.2,.3,.3]),3,method)
    assert len(labels)==6 and labels.min()==0 and labels.max()==len(edges)-2
    assert labels[0]==labels[1] and labels[-1]==labels[-2]


@pytest.mark.parametrize('policy',['proportional','equal_nonempty'])
def test_signal_and_epsilon_accounting(policy):
    eps=d.allocate_epsilon(np.array([0,100,300]),3e-8,policy)
    assert eps[0]==0 and eps.sum()==pytest.approx(3e-8)
    if policy=='proportional':assert eps[1]==pytest.approx(.25*3e-8)
    else:assert eps[1]==eps[2]


def test_paths_reproducible_continuous_and_coarse_queries_distinguished():
    c=d.load_config();times=np.arange(1000.)
    for name in c['trajectories']:
        q=d.path_positions(name,times,c)
        np.testing.assert_array_equal(q,d.path_positions(name,times,c))
        np.testing.assert_allclose(q[0],[1000,1000],atol=1e-12)
        assert np.max(np.linalg.norm(np.diff(q,axis=0),axis=1))<6
        clear,cloud=d.sample_indices(q)
        assert np.max(np.linalg.norm(q-clear*40,axis=1))<=np.sqrt(2)*20+1e-9
        assert cloud.min()>=0 and cloud.max()<50


def test_opaque_vs_operational_rejection_and_no_double_erasure():
    c=d.load_config()
    A=np.array([0.,.1,2.]);tau=10**(-A/10)
    assert np.all(tau>0)
    z=d.retained_mask('C',A,.1)
    assert z.tolist()==[True,False,False]
    counts=d.signal_counts(z,100000,1,.2)
    assert counts['eligible_key'].sum()==80000
    assert np.array_equal(counts['emitted'],counts['rejected']+counts['retained_before_PE'])
    assert np.array_equal(counts['retained_before_PE'],counts['eligible_key']+counts['PE_disclosed'])
    assert d.retained_mask('A',A,.1).all()


def test_fixed_source_authentication_and_native_clear_preflight():
    inputs=d.load_inputs();native=d.Native(inputs)
    checks=native.clear_preflight(inputs)
    assert len(checks)==3 and max(abs(r['K_residual']) for r in checks)==0
    assert native.source['source_evidence_class']=='INSUFFICIENT_EVIDENCE'


def test_all_complete_math_labels_parse():
    import ast
    from matplotlib.mathtext import MathTextParser
    tree=ast.parse(Path(__file__).with_name('plots.py').read_text(encoding='utf8'))
    parser=MathTextParser('agg')
    for node in ast.walk(tree):
        if isinstance(node,ast.Constant) and isinstance(node.value,str) and node.value.count('$')==2:
            parser.parse(node.value)


def test_cached_only_mode_never_evaluates_a_missing_state():
    native=d.Native(d.load_inputs());native.cache_only=True
    with pytest.raises(RuntimeError,match='cache'):native.evaluate(dict(T_f=.2,N_out=.02))


def test_every_setting_and_duration_has_auditable_cluster_rows(tmp_path,monkeypatch):
    import csv
    inputs=d.load_inputs();c=inputs['config'];c.update(slots=4,J_values=[1,2],binning_methods=['equal_width'],
        fs_sensitivity=[100000.],PE_fraction_sensitivity=[.2],duration_slots_sensitivity=[2,4],epsilon_allocation_sensitivity=['proportional'])
    for key in ('A','tau','clwc','binary','times'):inputs[key]=inputs[key][:4]
    monkeypatch.setattr(d,'cases',lambda c:[('A',None)])
    summary,clusters,_=d.compute(inputs,d.Native(inputs),tmp_path)
    key=lambda row:(row['trajectory'],row['scenario'],row['cutoff_db'],row['method'],row['requested_J'],row['setting'],row['K'])
    assert {key(r) for r in summary}=={key(r) for r in clusters}
    with (tmp_path/'cluster_assignments.csv').open() as f:assignments=list(csv.DictReader(f))
    assert {int(r['K']) for r in assignments}=={2,4}
    assert (tmp_path/'cluster_statistics.csv').exists()
