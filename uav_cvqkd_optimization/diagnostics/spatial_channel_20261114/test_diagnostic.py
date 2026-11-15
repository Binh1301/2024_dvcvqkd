import importlib.util
from pathlib import Path
import numpy as np
import pytest

PATH=Path(__file__).with_name('run.py')
spec=importlib.util.spec_from_file_location('spatial_diagnostic',PATH)
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)


def test_statistics_denominators_and_population_sd():
    s=d.statistics([2,4,6],4)
    assert s['mean']==4 and s['population_sd']==pytest.approx(np.std([2,4,6]))
    assert s['range_percent_mean']==100 and s['range_percent_min']==200
    assert s['min_departure_percent_center']==-50 and s['max_departure_percent_center']==50
    assert d.statistics([0,1],0)['max_abs_departure_percent_center'] is None
    constant=d.statistics(np.full(2601,1.358333319784304),1.358333319784304)
    assert constant['population_sd']==0 and constant['mean']==1.358333319784304


@pytest.mark.parametrize('method',['equal_width','equal_frequency'])
def test_binning_preserves_extremes_and_ties(method):
    a=np.array([1.,1.,1.,2.,2.,3.,3.])
    labels,edges=d.assign_bins(a,3,method)
    assert labels.min()==0 and labels.max()==len(edges)-2
    for value in np.unique(a):assert len(np.unique(labels[a==value]))==1
    assert np.bincount(labels,minlength=len(edges)-1).sum()==len(a)


def test_constant_transmission_does_not_invent_clusters():
    for method in ('equal_width','equal_frequency'):
        labels,edges=d.assign_bins(np.ones(5),30,method)
        assert np.array_equal(labels,np.zeros(5,int)) and len(edges)==2


def test_quantile_edges_collapse_without_splitting_ties():
    a=np.r_[np.ones(95),np.full(5,2.)]
    labels,edges=d.assign_bins(a,30,'equal_frequency')
    assert len(edges)<31 and len(np.unique(labels[a==1]))==1


def test_pairwise_discrepancy_excludes_self_pairs():
    keys=('T_eff','xi_eff_selectedVA','N_out_selectedVA','R_asy_catalog','beam_wL_m')
    rows=[dict(radius2_m2=1,radial_m=1,**{k:x for k in keys}) for x in (1.,3.)]
    group=d.radial_summary(rows,'radius2_m2')[0]
    assert group['T_eff_mean_abs_pairwise_difference']==2
    assert d.radial_summary(rows[:1],'radius2_m2')[0]['T_eff_mean_abs_pairwise_difference'] is None


def test_seal_recovery_refuses_unmatched_data():
    import hashlib
    raw=b'{"a":1}\n';expected=hashlib.sha256(b'{"a":1}\r\n').hexdigest()
    recovered,mode=d.exact_bytes(raw,expected)
    assert recovered==b'{"a":1}\r\n' and mode=='LF_TO_CRLF_EXACT_HASH'
    with pytest.raises(ValueError):d.exact_bytes(raw,'f'*64)


@pytest.fixture(scope='module')
def source():return d.load_source()


def test_native_grid_and_signed_raw_quantities(source):
    rows,meta,trace=source
    assert len(rows)==2601 and len({r['radius2_m2'] for r in rows})==294
    assert min(r['T_eff'] for r in rows)==pytest.approx(.22264575005030587)
    assert max(r['R_asy_catalog'] for r in rows)==.00495533778991275
    assert all(r['omega_noise'] is None for r in rows)
    assert {r['nu_raw_catalog'] for r in rows}=={.3}
    assert meta['physical']['Dr_m']==.3 and meta['xi_ch']==.0136


def test_radial_symmetry_in_saved_deduplicated_data(source):
    rows,_,_=source
    radial=d.radial_summary(rows,'radius2_m2')
    assert len(radial)==294
    assert max(r['T_eff_range'] for r in radial)==0
    assert max(r['xi_eff_selectedVA_range'] for r in radial)==0


def test_cluster_population_conservation_and_real_spread(source):
    rows,_,_=source
    for method in ('equal_width','equal_frequency'):
        configs,clusters,_=d.cluster_tables(rows,method)
        for J in d.J_VALUES:
            bins=[r for r in clusters if r['requested_J']==J]
            assert sum(r['grid_points'] for r in bins)==2601
            assert all(r['omega_noise_status']=='UNAVAILABLE' for r in bins)
        five=next(r for r in configs if r['requested_J']==5)
        assert five['max_T_range_percent_min']<(.08 if method=='equal_width' else .2)
        for cluster in clusters:
            if cluster['grid_points']:
                assert cluster['T_max']-cluster['T_min']<=cluster['upper_T']-cluster['lower_T']+1e-16


def test_spatial_quantization_is_not_a_new_channel_model(source):
    rows,_,_=source
    configs,_,assignments=d.cluster_tables(rows,'equal_width')
    T=np.array([r['T_eff'] for r in rows])
    for config in configs:
        lab=assignments[config['requested_J']]
        reconstruction=np.array([T[lab==k].mean() for k in lab])
        mse=float(np.mean((T-reconstruction)**2))
        assert config['T_spatial_rmse']==pytest.approx(np.sqrt(mse))
        assert config['T_spatial_variance_explained_percent']==pytest.approx(100*(1-mse/np.var(T)))
