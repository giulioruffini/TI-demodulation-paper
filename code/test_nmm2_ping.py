"""Regression tests for the spectral screen and onset in the PING map."""
import unittest
import numpy as np
from nmm2_ping import common_drive_hopf, dominant_frequency


class PingMapTests(unittest.TestCase):
    def test_spectral_peak_between_bins(self):
        # At 1.5 s every odd integer frequency lies halfway between FFT bins.
        dt = 0.5  # ms
        time = np.arange(0, 1500, dt)[:, None] / 1000
        target = np.arange(30, 111)
        rate = 3 + np.cos(2*np.pi*time*target + 0.45)
        window = np.hanning(len(time))[:, None]
        wave = window * (rate - (rate*window).sum(0)/window.sum())
        np.testing.assert_allclose(dominant_frequency(wave, dt), target, atol=1e-3)

    def test_stronger_off_beat_line(self):
        dt = 0.05
        time = np.arange(0, 1500, dt) / 1000
        wave = np.cos(2*np.pi*51.41*time) + 0.25*np.cos(2*np.pi*55*time)
        freq = dominant_frequency((wave*np.hanning(len(time)))[:, None], dt)
        self.assertAlmostEqual(freq[0], 51.41, places=2)

    def test_onset(self):
        eta, frequency = common_drive_hopf()
        self.assertAlmostEqual(eta, 1.110447, places=5)
        self.assertAlmostEqual(frequency, 53.97, places=2)


if __name__ == "__main__":
    unittest.main()
