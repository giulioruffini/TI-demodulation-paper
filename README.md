# The cortical column as a tuned receiver

Simulation code and numerical results for *The cortical column as a tuned receiver:
a network mechanism for temporal-interference stimulation*, by Giulio Ruffini,
Ricardo Salvador, Borja Mercadal, Raul de Palma Aristides, Francesca Castaldo,
Santiago Canals and Claudio Mirasso.

The [reader’s guide to the evidence](README_AI.md) links the paper’s claims to
the public files. It includes a Python check of the hippocampal maps in Table 2
and a test of the single-carrier control in Figure 13.

The simulations separate membrane polarization, nonlinear detection and circuit
amplification. The figure numbers below refer to the journal manuscript. The
[November 2026 preprint](https://doi.org/10.5281/zenodo.24145177) predates the
control calculations in Fig. 8c and Fig. S8 and has an earlier byline.

## Installation and tests

The checks below ran with Python 3.14 and the versions in [requirements.txt](requirements.txt).
From the repository root, create a virtual environment and run the short tests.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python code/test_jr_demod.py
python code/test_nmm2_ping.py
python code/test_run_all.py
python code/check_fem_integration.py
```

## Numerical controls

Run `python code/verify_receiver_controls.py` for the complete check, which can take
several minutes. The optional argument selects one calculation.

| Argument | Location | Quantity checked |
|---|---|---|
| `jr` | Fig. 8c | The nonlinear and tangent models start at the same field-free equilibrium. Linearizing the pyramidal sigmoid reduces the beat amplitude by a factor of 225.34. |
| `ping` | Fig. S8 | At 27 grid points above onset, the largest spectral peak lies within 0.3 Hz of the beat. All 27 recur in a later 3 s window. Frequency agreement alone does not establish phase locking. |
| `qif` | §S4.7 | Sensitivity of the population rate, beat amplitude and pooled spike vector strength to the time step and spike cutoff. |

The archived quadratic integrate-and-fire (QIF) simulations use NumPy object arrays.
Use only trusted inputs with the scripts that read those arrays.

The following commands reproduce the stability calculation in §S4.6 and the
five finite-network conditions in Table S11 (§S4.8).

```bash
python code/s10_periodic_stability_check.py --json docs/s10_stability.json
python code/theta_pilot.py --runs off,on,dt2,n2,long
```

The first calculation gives a largest multiplier of 0.034 over the two-second
forcing period. In the second, doubling the population changes the beat depth
from 0.156 to 0.137. This exceeds the 5% tolerance specified for extending the
theta-neuron calculation to single-carrier controls.

## Figures

`code/run_all.py` selects simulations by figure name. Use `--list` for the names
and `--dry-run` to inspect the requested steps. For example, the first command
below redraws Fig. 9 from its cached arrays. The second runs the Jansen–Rit
calculations for Figs. 4 and 8.

```bash
python code/run_all.py --from-cache --only fig_jcurve --figdir figures
python code/run_all.py --only fig_demodulation_twotone --figdir figures
```

The driver writes plots to `figures/` by default. Some simulations replace input
arrays in `code/`, even with `--figdir` set. Recompute in a separate checkout if
you want to keep those arrays unchanged. The cache-only option skips simulations.
For Figs. 1, 3, 5 and 6, run the producers first. For the manuscript layout of
Figs. 1, 4, 9 and 10, use Matplotlib 3.10.7. The pinned version, 3.11.0, gives
slightly different spacing. Figure 2 also requires a LaTeX installation with
TikZ and the `standalone` class.

| Figure | Driver selection or separate command | Source |
|---|---|---|
| 1, 3, 6 | `fig_concept` | `analyses_v2.py`, `figures_v2.py` and the continuation data in `jr_bifurcation.npz` |
| 2 | `pdflatex -output-directory=figures figures_src/fig_models_ti.tex` | Circuit schematic in TikZ |
| 4, 8 | `fig_demodulation_twotone` | `jr_twotone_figs.py` |
| 5 | `fig_resonance` | `rerun_resonance.py` |
| 7 | `python code/make_feasibility_fig.py` | Membrane access and polarization estimates |
| 9 | `fig_jcurve` | `run_jcurve.py`, `run_res.py`, `make_jfig.py` |
| 10 | `fig_nmm2_resonance_twotone` | `make_nmm2_twotone_fig.py` |
| 11 | `fig_mpr_crossover` | `ping_fast_carrier_check.py`, `mpr_crossover_fig.py` |
| 12, S12 | `fig_qif_raster_twotone` | `qif_raster.py`, `make_qif_figs.py` |
| 13 | `fig_qif_regimes` | `make_qif_regimes_fig.py` with the two QIF runs and the equal-RMS controls |
| 14 | `python code/make_fem_fig.py` | IXI002 maps and summary statistics |
| S1, S7 | `fig_lanmm_field_p2_twotone` | `lanmm_field_tongues.py`, `make_lanmm_field_figs.py` |
| S2 | `figures/fig_lanmm_setup.png` | Hand-drawn schematic of the laminar model. The manuscript adds the panel letters in LaTeX. |
| S3 | `fig_tacs_jcurve` | `tacs_jsweep.py` |
| S4 | `fig_entrainment` | `entrain.py`, `entrain_crit.py`, `make_entrain_fig.py` |
| S5 | `fig_khz` | `khz_analysis.py` |
| S6 | `fig_khz_twotone` | `khz_twotone_producer.py`, `make_khz_twotone_fig.py` |
| S8 | `fig_nmm2_map` | `nmm2_ping.py` |
| S9 | `fig_khz_direct` | `khz_direct.py` |
| S10 | `fig_nmm2_jcurve` | `nmm2_jcD.py`, `nmm2_jcurve_modes.py`, `make_nmm2_jfig.py` |
| S11 | `fig_timing_not_rate` | `timing_not_rate_twotone.py`, `make_timing_fig.py` |
| S13 | `python code/make_spatial_maps.py --paper` | Analytical spatial profiles and numerical integrals |

## Head-model data and access

The [IXI002 protocol](docs/fem_ixi002_violante.md) gives the finite-element
model, conductivities, electrode placement and region definitions. The released
arrays suffice to redraw Fig. 14 and compare the current-ratio sweep with its
summary statistics. Recomputing the fields requires the original inputs and
Neuroelectrics’ nonpublic TI library. The interface analysis also requires the
mesh and electric potentials. The release contains no individual node export.

## Citation and license

[CITATION.cff](CITATION.cff) identifies the software and its authors.
The code and summary outputs are licensed under CC BY 4.0. The image slice
and derived maps from the [IXI dataset](https://brain-development.org/ixi-dataset/)
are licensed under CC BY-SA 4.0. See [LICENSE](LICENSE) for attribution and terms.
