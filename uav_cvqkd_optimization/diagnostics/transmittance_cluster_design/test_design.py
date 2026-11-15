import importlib.util
from pathlib import Path
import numpy as np
import pytest

spec=importlib.util.spec_from_file_location('phase1_design',Path(__file__).with_name('run.py'))
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)


def test_weighted_stats_and_quantiles_are_signal_not_node_counts():
    s=d.describe(np.array([.1,.9]),np.array([1.,9.]))
    assert s['mean']==pytest.approx(.82)
    assert s['median']==.9
    assert s['standard_deviation']==pytest.approx(np.sqrt(.1*(.1-.82)**2+.9*(.9-.82)**2))
    assert s['relative_range_percent_Tmax']==pytest.approx(100*.8/.9)


def test_zero_weights_and_empty_samples_stay_undefined():
    s=d.describe([.1,.2],[0,0]);assert s['Tmin'] is None and s['weight_sum']==0
    assert d.describe([],[])['median'] is None
    assert d.describe([0,0],[1,1])['coefficient_of_variation'] is None


@pytest.mark.parametrize('method',['equal_width','equal_frequency'])
def test_boundaries_include_extremes_without_splitting_ties(method):
    a=np.array([.1,.1,.2,.9,.9]);w=np.array([1,1,2,9,9])
    labels,edges=d.design_bins(a,w,3,method)
    assert labels.min()==0 and labels.max()==len(edges)-2
    assert labels[0]==labels[1] and labels[-1]==labels[-2]
    assert edges[0]==a.min() and edges[-1]==a.max()


def test_constant_proxy_does_not_invent_three_clusters():
    labels,edges=d.design_bins(np.ones(5)*.2,np.ones(5),3,'equal_frequency')
    assert len(edges)==2 and np.all(labels==0)
    assert d.describe(np.full(1000,.22346671313982036),np.ones(1000))['standard_deviation']==0


def test_quantile_cut_at_max_preserves_terminal_point_mass():
    a=np.array([.1,.2,.9,.9,.9]);labels,edges=d.design_bins(a,np.ones(5),3,'equal_frequency')
    assert labels[-1]!=labels[0]
    assert np.all(a[labels==labels[-1]]==.9)
    assert edges[-1]==edges[-2]==.9 and len(edges)-1<=3


def test_constant_CDF_is_visible_and_has_correct_tails():
    spec=importlib.util.spec_from_file_location('phase1_plots',Path(__file__).with_name('plots.py'))
    plots=importlib.util.module_from_spec(spec);spec.loader.exec_module(plots)
    x,y=plots.ecdf_plot_points([.2],[1.],.1,.3)
    np.testing.assert_array_equal(x,[.1,.2,.3]);np.testing.assert_array_equal(y,[0,1,1])


def test_static_J3_is_node_inventory_not_signal_packages(inputs):
    bins=d.static_J3(inputs)
    assert len(bins)==3 and sum(b['native_grid_nodes'] for b in bins)==2601
    assert all(b['package_count'] is None and b['valid_signals'] is None for b in bins)
    assert bins[0]['boundary_lower']==pytest.approx(.22264575005030587)


def test_moment_variance_preserves_intrinsic_fading():
    result=d.moment_quality([.25,1],[.4,.9],[1,3])
    assert result['implied_variance_sqrt_eta']==pytest.approx(.8125-.775**2)
    assert result['implied_variance_sqrt_eta']==pytest.approx(result['intrinsic_variance_floor']+result['between_record_variance'])
    assert result['implied_variance_sqrt_eta']>result['between_record_variance']
    assert 'T_f_cluster' not in result and 'xi_f' not in result


@pytest.fixture(scope='module')
def inputs():return d.load_inputs()


def test_data_are_coarse_proxies_not_instantaneous_or_estimated(inputs):
    packages=d.packages(inputs)
    assert len(packages)==9000
    assert all(r['eta_instantaneous'] is None and r['T_hat'] is None and r['estimation_sd'] is None for r in packages)
    assert all(r['package_end_s']-r['package_start_s']==1 for r in packages)
    assert all(r['T_eff_slot_proxy']>0 for r in packages)
    for r in packages:
        assert r['emitted_signals']==r['rejected_signals']+r['retained_signals_before_PE']
        assert r['retained_signals_before_PE']==r['PE_signals']+r['eligible_key_signals']


def test_clear_sky_inventory_regression_has_no_signal_counts(inputs):
    t=np.array([float(r['T_eff']) for r in inputs['grid']])
    assert len(t)==2601 and t.min()==pytest.approx(.22264575005030587)
    assert t.max()==pytest.approx(.22346671313982036)


def test_no_key_or_native_calls_in_phase1_source():
    import ast
    tree=ast.parse(Path(__file__).with_name('run.py').read_text(encoding='utf8'))
    forbidden={'finite_key','evaluate','evaluate_batch','solve_dp','solve_baseline','Native','homodyne_mi','components'}
    calls={n.func.id for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)}
    calls|={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
    assert not (calls&forbidden)


def test_radial_zones_are_global_not_forced_to_occupy_all_paths():
    labels,edges=d.radial_bins(np.array([0,400,800]),3)
    assert edges[-1]==pytest.approx(np.sqrt(2)*1000)
    assert np.bincount(labels,minlength=3).tolist()==[2,1,0]
