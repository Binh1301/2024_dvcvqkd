import unittest
from dataclasses import replace
import numpy as np
from src.ibrahim_cloud import CloudConfig,CloudSimulator,gaussian_sequence,fixed_coverage_masks
from src.uav_algorithm_animation import DemoConfig,minimum_power_speed
from src.uav_lce_comparison import RotaryWingLCE,lce_candidates
from src.uav_cloud_aware import BinaryCloudSequence,BinaryCloudSnapshot,simulate_cloud_aware,select_cloud_aware,finish_binary_communication


class BinaryCloudExperimentTests(unittest.TestCase):
    def setUp(self):
        self.c=DemoConfig();self.lce=RotaryWingLCE();self.vme=minimum_power_speed(self.c)

    def test_sequence_reuses_original_Algorithm1_exactly(self):
        c=CloudConfig(p=.002,P=.05,duration_s=8)
        fields=gaussian_sequence(c);repeat=gaussian_sequence(c);sim=CloudSimulator(c)
        for k in range(9):
            frame=sim.frame() if k==0 else sim.step()
            for key in fields:
                np.testing.assert_array_equal(fields[key][k],getattr(frame,key))
                np.testing.assert_array_equal(fields[key],repeat[key])

    def test_fixed_raw_quantiles_nested_masks_and_actual_coverage_drift(self):
        reference=np.linspace(-2,2,2500).reshape(50,50)
        raw=np.array([reference,reference*.01,reference*.1+.2])
        gamma,masks=fixed_coverage_masks(raw)
        np.testing.assert_allclose(masks[:,0].mean(axis=(1,2)),[.2,.5,.8])
        for i,target in enumerate([.2,.5,.8]):
            self.assertEqual(gamma[i],np.quantile(reference,1-target))
            np.testing.assert_array_equal(masks[i],raw>gamma[i])
        self.assertTrue(np.all(masks[0]<=masks[1]));self.assertTrue(np.all(masks[1]<=masks[2]))
        self.assertNotEqual(masks[0,1].mean(),.2)
        self.assertEqual(set(np.unique(masks)),{0,1})

    def test_ray_intersection_manual_cells(self):
        mask=np.zeros((50,50),np.uint8);A=np.arange(2500).reshape(50,50)
        snapshot=BinaryCloudSnapshot(mask,A,0,self.c)
        q=np.array([[0.,0.],[2000.,2000.],[1000.,1000.],[300.,400.]])
        iy,ix=snapshot.indices(q)
        np.testing.assert_array_equal(ix,[1,48,25,8]);np.testing.assert_array_equal(iy,[1,48,25,10])

    def test_temporal_frame_has_no_second_wind_shift(self):
        masks=np.zeros((21,50,50),np.uint8);masks[20,25,25]=1
        provider=BinaryCloudSequence(masks,np.zeros_like(masks,dtype=float),self.c)
        self.assertEqual(provider.snapshot(20).sample_blockage(np.array([[1000.,1000.]]))[0],1)
        self.assertEqual(provider.snapshot(0).sample_blockage(np.array([[1000.,1000.]]))[0],0)

    def test_mask_overrides_both_zero_and_large_attenuation(self):
        q=np.array(self.c.initial_xy);r=lce_candidates(q,240000,0,self.c,self.lce,self.vme)
        for blocked,A in [(0,100.),(1,0.)]:
            snapshot=BinaryCloudSnapshot(np.full((50,50),blocked,np.uint8),np.full((50,50),A),0,self.c)
            for alg in [1,2,3]:
                result=select_cloud_aware(r,alg,snapshot)
                self.assertTrue(np.all(result['candidate_blockage'][r['feasible']]==blocked))
                self.assertEqual(result['selection_mode'],'FALLBACK_ALL' if blocked else 'CLEAR_ONLY')
                self.assertIsNotNone(result['selected'])

    def test_endpoint_status_after_update_not_decision_status(self):
        c=replace(self.c,energy_j=5000.)
        masks=np.zeros((12,50,50),np.uint8);masks[1]=1
        provider=BinaryCloudSequence(masks,np.zeros_like(masks,dtype=float),c)
        missions,_,_=simulate_cloud_aware(provider,c)
        finish_binary_communication(missions,provider,c,signals_per_slot=17)
        for m in missions:
            r=m['records'][0];self.assertEqual(r['candidate_blockage'][r['selected']],0)
            first=m['states'][1];self.assertEqual(first['actual_link_blocked'],1)
            self.assertEqual(first['clear_slot'],0);self.assertEqual(first['valid_signals'],0)
            self.assertFalse(first['data_collection_allowed'])
            second=m['states'][2];self.assertEqual(second['valid_signals'],17)
            self.assertEqual(second['clear_total'],1.)
            self.assertEqual(m['summary']['clear_slots'],len(m['states'])-2)

    def test_clear_unknown_signal_rate_not_fabricated(self):
        c=replace(self.c,energy_j=5000.)
        provider=BinaryCloudSequence(np.zeros((12,50,50),np.uint8),np.zeros((12,50,50)),c)
        missions,lce,_=simulate_cloud_aware(provider,c)
        finish_binary_communication(missions,provider,c)
        for m in missions:
            self.assertIsNone(m['states'][1]['valid_signals']);self.assertIsNone(m['summary']['valid_signals'])
            self.assertEqual(m['states'][0]['valid_signals'],0)

    def test_current_only_access_and_reproducibility(self):
        c=replace(self.c,energy_j=8000.)
        rng=np.random.default_rng(7);masks=rng.integers(0,2,(20,50,50),dtype=np.uint8);A=np.zeros_like(masks,dtype=float)
        provider=BinaryCloudSequence(masks,A,c);missions,_,_=simulate_cloud_aware(provider,c)
        self.assertEqual(provider.requested_times,[k*c.dt_s for m in missions for k in range(len(m['records']))])
        repeat,_,_=simulate_cloud_aware(BinaryCloudSequence(masks,A,c),c)
        for alg,(a,b) in enumerate(zip(missions,repeat)):
            np.testing.assert_array_equal([s['q'] for s in a['states']],[s['q'] for s in b['states']])
            for r in a['records']:
                if alg and r['selected'] is not None and r['clear_feasible'].any():self.assertEqual(r['candidate_blockage'][r['selected']],0)

    def test_all_blocked_moves_but_never_collects_valid_data(self):
        c=replace(self.c,energy_j=5000.)
        mask=np.ones((12,50,50),np.uint8);provider=BinaryCloudSequence(mask,np.zeros_like(mask,dtype=float),c)
        missions,_,_=simulate_cloud_aware(provider,c)
        finish_binary_communication(missions,provider,c)
        for alg,m in enumerate(missions):
            self.assertGreater(len(m['states']),1)
            self.assertEqual(m['summary']['unblocked_time_s'],0)
            self.assertEqual(m['summary']['valid_signals'],0)
            for s in m['states']:
                self.assertEqual(s['valid_signals'],0);self.assertFalse(s['data_collection_allowed'])
            if alg:self.assertEqual(m['records'][0]['selection_mode'],'FALLBACK_ALL')

    def test_future_mutation_cannot_change_first_decision(self):
        c=replace(self.c,energy_j=5000.)
        a=np.zeros((12,50,50),np.uint8);b=a.copy();b[1:]=1
        first,_,_=simulate_cloud_aware(BinaryCloudSequence(a,np.zeros_like(a,dtype=float),c),c)
        second,_,_=simulate_cloud_aware(BinaryCloudSequence(b,np.zeros_like(b,dtype=float),c),c)
        for m,n in zip(first,second):
            self.assertEqual(m['records'][0]['selected'],n['records'][0]['selected'])
            np.testing.assert_array_equal(m['states'][1]['q'],n['states'][1]['q'])

    def test_invalid_mask_time_and_geometry_fail_closed(self):
        with self.assertRaises(ValueError):BinaryCloudSequence(np.full((2,50,50),255),np.zeros((2,50,50)),self.c)
        provider=BinaryCloudSequence(np.zeros((2,50,50),np.uint8),np.zeros((2,50,50)),self.c)
        with self.assertRaises(ValueError):provider.snapshot(2)
        with self.assertRaises(ValueError):provider.snapshot(.5)
        with self.assertRaises(ValueError):provider.snapshot(np.inf)
        with self.assertRaises(ValueError):provider.snapshot(0).indices(np.array([[-1.,0.]]))

    def test_dynamic_renderer_extent_matches_sampler_and_does_not_shift_twice(self):
        from scripts.make_uav_cloud_aware_gif import cloud_extent
        cloud=dict(clwc_g_m3=np.zeros((2,50,50)))
        extent=cloud_extent(self.c,cloud,0)
        self.assertEqual(extent,cloud_extent(self.c,cloud,1000))
        q=np.array([[300.,400.],[1000.,1000.]])
        snapshot=BinaryCloudSnapshot(np.zeros((50,50),np.uint8),np.zeros((50,50)),0,self.c)
        iy,ix=snapshot.indices(q)
        np.testing.assert_array_equal(np.floor((q[:,0]-extent[0])/(extent[1]-extent[0])*50),ix)
        np.testing.assert_array_equal(np.floor((q[:,1]-extent[2])/(extent[3]-extent[2])*50),iy)

    def test_scientific_palette_preserves_categorical_colors(self):
        from PIL import Image,ImageColor
        from scripts.make_uav_cloud_aware_gif import scientific_palette,COLORS
        colors=COLORS+['#70c88e','#ee929a','#e6a000','#e51b32']
        rgb=np.array([[ImageColor.getrgb(c) for c in colors]],dtype=np.uint8)
        output=Image.fromarray(rgb).quantize(palette=scientific_palette(),dither=Image.Dither.NONE).convert('RGB')
        np.testing.assert_array_equal(np.array(output),rgb)

    def test_scientific_writer_keeps_frame_timing_and_exact_color(self):
        import tempfile
        from pathlib import Path
        from PIL import Image
        from scripts.make_uav_cloud_aware_gif import ScientificPillowWriter
        with tempfile.TemporaryDirectory() as folder:
            writer=ScientificPillowWriter(fps=10);writer.outfile=str(Path(folder)/'color.gif')
            writer._frames=[Image.new('RGB',(8,8),'white'),Image.new('RGB',(8,8),'white')]
            writer._frames[0].paste('#c92e35',(2,2,6,6));writer._frames[1].paste('#e6a000',(2,2,6,6))
            writer.finish()
            with Image.open(writer.outfile) as gif:
                self.assertEqual(gif.n_frames,2)
                for i,color in [(0,(201,46,53)),(1,(230,160,0))]:
                    gif.seek(i);self.assertEqual(gif.info['duration'],100)
                    self.assertEqual(gif.convert('RGB').getpixel((2,2)),color)
                    self.assertEqual(gif.convert('RGB').getpixel((0,0)),(255,255,255))


if __name__=='__main__':unittest.main()
