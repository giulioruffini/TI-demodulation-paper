# A reader’s guide to the temporal-interference simulations

*The cortical column as a tuned receiver: a network mechanism for temporal-interference
stimulation* (TN0484 / WP0185). Figure and section numbers refer to the December 18,
2026 journal manuscript and supplement (version `0.15.0-draft35`).
The [November preprint](https://doi.org/10.5281/zenodo.24145177) predates the
controls in Figs. 8c and S8.

The paper cites [`jne-submission-v2`](https://github.com/giulioruffini/TI-demodulation-paper/tree/jne-submission-v2).
For the exact software citation, use [CITATION.cff](CITATION.cff) with commit
[`3ba903387719e62483de251f302cfe4cb03b78d2`](https://github.com/giulioruffini/TI-demodulation-paper/tree/3ba903387719e62483de251f302cfe4cb03b78d2).
This guide was added later. Run the examples from the root of either checkout.

## The source of a low-frequency response

Temporal interference (TI) applies two sinusoids. Neither their difference frequency
(the beat) nor a steady component (DC) is present in the input. A circuit can generate
a beat, amplify it, or start oscillating at a frequency of its own. These mechanisms
make different predictions when one carrier is removed.

In Eq. (5), `ε₁` and `ε₂` are signed peak membrane polarizations in mV. Let
`c` denote the curvature of the static firing-rate curve at the unstimulated
voltage, in s⁻¹ mV⁻². For weak inputs the leading beat coefficient is `c ε₁ ε₂ / 2` and the
DC shift is `c (ε₁² + ε₂²) / 4`, both in s⁻¹ before recurrent amplification.
A single carrier can therefore generate a steady shift. Its sign depends on the
curvature. Translating an applied field in V/m into these polarizations requires
a separate measurement of membrane coupling at the carrier frequencies.

At the reference Jansen–Rit voltage of 8.30 mV, the [source calculation](code/make_feasibility_fig.py)
gives a TI-to-direct source ratio of `0.15893 × ε` for equal polarizations
`ε` expressed in mV. With 0.1–0.3 mV per tone, TI produces about 2–5% of the
source from a direct sinusoid at the beat frequency with peak polarization
`ε`. Equal applied fields need not give equal polarizations.

## Evidence and comparisons

| Result in the paper | What varies and what stays fixed | Public evidence and limits |
|---|---|---|
| Membrane filtering changes the source at fixed field (§§3.1–3.2, Figs. 4, 7). | For a 10 Hz beat and an assumed 0.2 ms filter, moving the carrier center from 1 to 9 kHz reduces the polarization product to 0.020 of its initial value. | [Two-tone simulations](code/jr_twotone_figs.py), [filter calculation](code/make_feasibility_fig.py) and [frequency ratios](code/feasibility_khz_anchors.json). The filter time is a model input. |
| Curvature generates the Jansen–Rit beat (§3.3, Fig. 8c). | At input rate 330 s⁻¹ and beat 11.1 Hz, replacing only the pyramidal sigmoid by its tangent at the common equilibrium reduces the beat from 1.336 to 0.00593 mV, a factor of 225.34. | [Model](code/jr_demod.py) and [control](code/verify_receiver_controls.py) (`jr`). Both interneuron sigmoids remain nonlinear. This ratio applies to one operating point. |
| TI and direct stimulation share the linear gain (§3.4, Figs. 9, S3, S11). | Adjusting the input rate keeps the resting voltage at 8.30 mV as coupling varies. Before saturation, gain at resonance grows approximately as inverse damping. | Compare the [amplitude-modulated surrogate](code/run_jcurve.py) and [its results](code/jcurve_main.npz) with the [direct drive](code/tacs_jsweep.py) and [its results](code/tacs_jsweep.npz). The [two-tone sweep](code/timing_not_rate_twotone.npz) separates beat modulation from the mean shift. |
| The detector depends on carrier frequency (§3.5, Fig. 11, Eq. B7). | In an uncoupled quadratic integrate-and-fire (QIF) population at fixed synaptic input, the weak mean-rate shift follows curvature at low frequency and slope at high frequency. Above the inflection it can change sign. | [Analytical limits and integrations](code/ping_fast_carrier_check.py) and [numerical comparisons](code/ping_fast_carrier_check.json). Panel b tests the fast approximation at four stable network states. |
| A spectral peak alone cannot establish phase locking (Figs. 10, S8). | In the pyramidal–interneuron gamma model, 27 parameter pairs above onset have a dominant peak within 0.3 Hz of the beat in 1.5 s. A later 3 s window retains all 27 and adds one. | [Model](code/nmm2_ping.py) and [frequency screen](code/verify_receiver_controls.py) (`ping`). The screen uses amplitude modulation (Fig. S8). [Figure 10](code/make_nmm2_twotone_fig.py) uses two tones. |
| Gamma can occur without a beat (§3.6, Figs. 12–13). | Compare equal root-mean-square (RMS) input currents in the mean field below. The [finite spiking runs](code/qif_raster.py) measure population rate and spike timing separately. | [Finite network](code/qif_raster_twotone.npz) and [cutoff test](code/verify_receiver_controls.py) (`qif`, §S4.7). Pooled spike timing is sensitive to the spike cutoff. The matched carrier control is a mean-field result. |

## Current redistribution in one head model

Table 2 and Fig. 14 use the [IXI002 head and Violante montage](docs/fem_ixi002_violante.md).
The two pairs supply 4 mA in total, using peak currents. The posterior share `x`
changes from 0.50 (2 + 2 mA) to 0.75 (1 + 3 mA). At each node the projection
direction maximizes the envelope at 1:1 and stays fixed throughout the sweep.

The envelope excursion is `2 min(|ε₁|, |ε₂|)` in mV. The quadratic beat excursion
is `2 |ε₁ ε₂|` and the mean square is `(ε₁² + ε₂²) / 2`, both in mV². These maps
describe polarization. A signed neuronal response also depends on the detector.

The region comprises 1,568 gray- and white-matter nodes in the left hippocampus
(FreeSurfer label 17). For each map the focus is the centroid of its highest
10% of nodes in this region. The displacement along the region’s first principal
axis is positive anteriorly. This Python 3 check uses only the standard library.
It computes changes in regional means and reads the stored displacements from
the [sweep](code/fem_quadmaps.json). It runs in under a second.

```sh
python3 - <<'PY'
import json

with open("code/fem_quadmaps.json") as f:
    s = json.load(f)["sweep"]
x = s["share"]
i, j = x.index(0.50), x.index(0.75)
for key in ("env", "quad", "msp"):
    means = s[key]["roi_mean"]
    shifts = s[key]["disp_axis_top10_mm"]
    if len(means) != len(shifts) or len(means) != len(x) or len(x) != 33:
        raise ValueError("Expected 33 current splits per map")
    change = 100 * (means[j] / means[i] - 1)
    print(key, f"{means[i]:.6f} {means[j]:.6f} {change:+.2f}% {shifts[j]:+.3f} mm")
q = s["quad"]["roi_mean"]
if any(abs(v / q[i] - 4*p*(1-p)) > 1e-12 for p, v in zip(x, q)):
    raise ValueError("Quadratic mean departs from the fixed-projection prediction")
PY
```

| Map | Mean at 1:1 | Mean at 1:3 | Change | Focus shift |
|---|---:|---:|---:|---:|
| `env` (mV) | 0.162885 | 0.090106 | −44.68% | +2.544 mm |
| `quad` (mV²) | 0.018303 | 0.013727 | −25.00% | 0.000 mm |
| `msp` (mV²) | 0.009426 | 0.011727 | +24.41% | −4.492 mm |

Allow one unit in the last displayed digit. At fixed total current, the product
of the pair currents relative to 1:1 is `4x(1−x)`. Every quadratic map value
scales by that factor, preserving the ranking of nodes. The check tests the
mean at all 33 splits to an absolute tolerance of 10⁻¹². A failure would call
for checking the current convention and projection before inferring steering.

The [array check](code/check_fem_integration.py) compares the [archived arrays](code/fem_quadmaps.npz)
with the summaries. They also support [redrawing Fig. 14](code/make_fem_fig.py).
Recomputing centroids requires the original fields and labels. The field solve
and map production use Neuroelectrics’ proprietary TI library. Interface checks
also require the mesh and potentials. The corresponding author can provide
supporting head-model data privately on request. The public files contain no
individual node export.

The spatial bound in §1.2 has narrower assumptions. In homogeneous, isotropic, source-free
tissue with uniform linear projection, both polarizations are harmonic. The
Laplacian of their mean square is the sum of their squared gradients, hence
nonnegative. With uniform curvature the magnitude of the quadratic DC source
therefore has no strict interior maximum. Tissue interfaces and spatially varying
coupling can violate the hypotheses. [Figure S13](code/make_spatial_maps.py)
illustrates idealized profiles.

## A single carrier can also induce gamma

Figure 13c,d compares two tones at 272.5 and 327.5 Hz, each of peak amplitude
`A`, with a 300 Hz carrier of peak amplitude `√2 A`. Both inputs have RMS
current `A` in model units. Mean excitability is 0.85. At `A = 35` the
[carrier-averaged model](code/ping_field_operating_point.py) predicts that
the steady shift destabilizes the equilibrium (§S4.9). The [leading eigenvalue’s
real part](docs/r7_ping_field_operating_point_2026-10-05.json) changes from
−0.0057 ms⁻¹ without stimulation to +0.032 ms⁻¹ in this approximation.
The traces below come from integrating the full equations.

After 800 ms of settling, the [saved excitatory rates](code/ping_carrier_control_traces.npz) span 800 ms
at a 0.05 ms step. This gives 1.25 Hz spacing between Fourier bins.

With NumPy installed as in the [setup instructions](README.md#installation-and-tests),
the following calculation takes seconds. It applies the [figure’s Hann window](code/make_qif_regimes_fig.py)
to each centered rate and divides the sinusoidal peak amplitude by the mean rate.
The resulting depth is dimensionless.

```sh
python3 - <<'PY'
import numpy as np

with np.load("code/ping_carrier_control_traces.npz", allow_pickle=False) as d:
    for key in ("TI_10", "carrier_10", "TI_35", "carrier_35"):
        r = d[key]
        step = float(d["dt_ms"]) / 1000
        freq = np.fft.rfftfreq(r.size, step)
        bins = np.array([41, 44])
        np.testing.assert_allclose(freq[bins], [51.25, 55], atol=1e-10, rtol=0)
        w = np.hanning(r.size)
        depth = 2 * abs(np.fft.rfft((r - r.mean()) * w)) / (w.sum() * r.mean())
        print(key, *(f"{v:.6f}" for v in depth[bins]))
PY
```

| Input | Depth at 51.25 Hz | Depth at 55 Hz |
|---|---:|---:|
| `TI_10` | 0.000001 | 0.127768 |
| `carrier_10` | 0.000001 | 0.000001 |
| `TI_35` | 0.605419 | 0.299722 |
| `carrier_35` | 0.709264 | 0.010983 |

Allow an absolute difference of 0.000001. At `A = 10` only TI gives a resolved
beat response. At `A = 35` both inputs produce gamma near 51 Hz.
A finite window can spread that line into the 55 Hz bin.
The [control simulation](code/verify_r7_followups.py) stores only the short
window. To test leakage as in §S4.5, the following command integrates the
[mean field](code/nmm2_ping.py) again from the [field-free equilibrium](code/ping_fast_carrier_check.py).
This step takes a few seconds with the full [dependencies](requirements.txt).
Two coincident tones of peak `35/√2` implement the single carrier.

```sh
python3 - <<'PY'
import sys
import numpy as np
sys.path.insert(0, "code")
import nmm2_ping as model
from ping_fast_carrier_check import ping_equilibrium

model.WAVE = "twotone"
dt, eta = 0.05, 0.85
wc = 2 * np.pi * 300 / 1000
for name, a, beat in (("TI", 35, 55), ("carrier", 35 / np.sqrt(2), 0)):
    omega = 2 * np.pi * beat / 1000
    y, t, rate = ping_equilibrium(15, eta), 0.0, []
    for k in range(round(4000 / dt)):
        y = model._rk4(y, t, dt, eta, a, omega, wc)
        t += dt
        if k >= round(800 / dt):
            rate.append(y[0])
    for ms in (800, 3200):
        r = np.array(rate[:round(ms / dt)])
        w = np.hanning(r.size)
        line = np.fft.rfft((r - r.mean()) * w)[round(55 * ms / 1000)]
        print(name, ms, f"{2 * abs(line) / (w.sum() * r.mean()):.7f}")
PY
```

Extending the window from 800 to 3,200 ms reduces the single carrier’s 55 Hz
depth from 0.0109826 to 0.0000920. The TI depth changes from 0.2997220 to
0.3138372 (absolute tolerance 0.000001). A persistent single-carrier line
of comparable size across windows would challenge the leakage interpretation.

For the other [numerical controls](README.md#numerical-controls), allow several
minutes for `python3 code/verify_receiver_controls.py`. Use only trusted QIF
archives with scripts that load object arrays. Some [figure simulations](README.md#figures)
overwrite cached arrays. Run those in a separate checkout.

## A further test of the detector law

An amplitude sweep with equal tones changes both the product and the envelope
excursion. To separate them experimentally, hold the smaller measured membrane
polarization fixed and vary the larger one. Keep frequencies, relative phase
and circuit state fixed in the weak-response regime. The ideal envelope
excursion stays constant. A quadratic detector predicts a beat amplitude
proportional to the larger polarization. A change in coupling or circuit gain
during the sweep would confound this comparison.
