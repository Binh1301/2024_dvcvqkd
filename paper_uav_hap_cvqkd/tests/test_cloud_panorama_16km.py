"""Checks for the new, explicitly separate frozen-flow reference illustration."""
import unittest
import numpy as np
from scripts.build_cloud_panorama_16km import build_arrays
from src.ibrahim_continuous_attenuation import gaussian_to_clwc


class PanoramaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.info, cls.domain, cls.coefficients = build_arrays()

    def test_geometry_and_no_reentry(self):
        self.assertEqual(self.data['gaussian'].shape, (50, 400))
        self.assertEqual(self.data['window_gaussian'].shape, (3, 50, 50))
        np.testing.assert_array_equal(self.data['x_m'], np.arange(20, 16000, 40))
        self.assertEqual(self.info['spectral_boundary']['status'], 'CURRENTLY_VERIFIED_PASS')

    def test_time_offset_sign_and_window_bounds(self):
        np.testing.assert_array_equal(self.data['window_time_s'], [0, 300, 1000])
        np.testing.assert_array_equal(self.data['window_origin_x_m'], [0, 1500, 5000])
        np.testing.assert_array_equal(self.data['window_origin_x_m'], 5*self.data['window_time_s'])
        self.assertLessEqual(float(self.data['window_origin_x_m'].max())+2000, 16000)

    def test_integer_windows_match_reference_without_wrapping(self):
        np.testing.assert_array_equal(self.data['window_gaussian'][0], self.data['gaussian'][:, :50])
        np.testing.assert_array_equal(self.data['window_gaussian'][2], self.data['gaussian'][:, 125:175])

    def test_half_cell_window_matches_independent_full_complex_fft(self):
        full = self.domain.to_real(self.coefficients)
        phase = np.exp(2j*np.pi*np.fft.fftfreq(full.shape[1])[None, :]*37.5)
        shifted = np.fft.ifft2(np.fft.fft2(full)*phase)
        self.assertLess(float(np.max(np.abs(shifted.imag))), 1e-12)
        expected = self.domain.crop(shifted.real)[:, :50]
        np.testing.assert_allclose(self.data['window_gaussian'][1], expected, atol=1e-12, rtol=0)
        np.testing.assert_array_equal(self.data['window_clwc_g_m3'][1],
            gaussian_to_clwc(self.data['window_gaussian'][1],
                             self.info['attenuation_scenario']['l0_g_m3'], self.info['gamma_fixed_reused']))

    def test_threshold_and_physical_transmittance(self):
        for prefix in ['', 'window_']:
            a = self.data[prefix+'attenuation_db']
            t = self.data[prefix+'physical_transmittance']
            b = self.data[prefix+'binary_classification']
            np.testing.assert_array_equal(b, (a >= .1).astype(np.uint8))
            np.testing.assert_allclose(t, 10**(-a/10), atol=0, rtol=1e-15)
            self.assertTrue(np.all(t > 0))
            self.assertTrue(np.any(b == 1))
            self.assertTrue(np.all(b[a == 0] == 0))

    def test_reproducible_new_realization(self):
        again, _, _, _ = build_arrays()
        for key in self.data:
            np.testing.assert_array_equal(self.data[key], again[key])

    def test_scope_has_no_AR_or_QKD_evaluation(self):
        self.assertEqual(self.info['AR_steps_executed'], 0)
        self.assertEqual(self.info['QKD_evaluations'], 0)
        self.assertIn('NOT_ORIGINAL_AR1', self.info['scope'])


if __name__ == '__main__':
    unittest.main()
