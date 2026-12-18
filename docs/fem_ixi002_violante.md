# IXI002 head model for Figure 14

## Maps of the two carrier fields

For pair j, the current I_j and field per unit current E_j give the polarization
`eps_j = lambda_0 I_j (E_j . n)`, `lambda_0 = 0.5` mV per
V/m. The four maps use this same conversion factor.

| key in outputs | map | units |
|---|---|---|
| `env` | envelope excursion `2 min(abs(eps_1), abs(eps_2))` | mV |
| `quad` | quadratic excursion `2 abs(eps_1 eps_2)` | mV^2 |
| `msp` | mean-square polarization `(eps_1^2 + eps_2^2) / 2` | mV^2 |
| `iso` | isotropic beat excursion `(2/3) lambda_0^2 I_1 I_2 abs(E_1 . E_2)` | mV^2 |

No signed DC-source or mean-response map is computed.

## Tools

| step | tool |
|---|---|
| segmentation and head-model generation | SimNIBS 3.2.3 (headreco, CAT12 option) |
| electrode placement in the mesh | SimNIBS 3.2.3 |
| hippocampal label | FreeSurfer 6.0.0 (recon-all, aseg) |
| atlas label (sensitivity) | SimNIBS 3.2.3 (mni2subject, nonlinear MNI transform) |
| FEM solves and field recovery | Neuroelectrics' nonpublic TI library |
| hippocampal laminar coordinate (orientation comparison) | HippUnfold 1.5.2-pre.2 (DeKraker et al. 2022), Docker image; settings below |
| maps and statistics (outputs: `code/fem_quadmaps.json`, `code/fem_quadmaps.npz`) | Neuroelectrics' nonpublic TI library |
| field orientation and interface numbers (output: `code/fem_orientation_interface.json`) | Neuroelectrics' nonpublic TI library |
| Fig. 14, redrawn from the released outputs | `code/make_fem_fig.py` |
| check of the released outputs | `code/check_fem_integration.py` |

## Head model and solver

| item | setting |
|---|---|
| subject | IXI002, IXI dataset (https://brain-development.org/ixi-dataset/), T1, female, 35 y |
| tissues | six: scalp, skull, CSF, GM, WM, eyes |
| conductivities (S/m) | Scalp 0.33, skull 0.008, CSF 1.79, GM 0.40, and WM 0.15 follow [Salvador et al. (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12351633/). The IXI002 model also assigns 0.33 to the eyes, 4.0 to gel and 10 to metal. |
| frequency | quasi-static, low-frequency conductivities, no dispersion correction |
| electrodes | 20 mm discs, 3 mm gel under 2 mm metal; each montage has its own mesh carrying only its own four electrodes |
| mesh (Violante) | 660,174 nodes, 3,637,257 linear tetrahedra |
| boundary conditions | Neumann current injection over each electrode's metal contact, weighted by nodal area; zero normal current elsewhere; one pinned node for the gauge |
| solver | P1 FEM, conjugate gradients with algebraic-multigrid preconditioning, relative residual 1e-8 |
| field recovery | superconvergent patch recovery (Zienkiewicz and Zhu 1992) at GM and WM nodes, per compartment: 446,877 node-compartment rows |
| solves | two per montage, one per pair, 1 A each; every current condition is a scaling of the two fields |

## Montages and currents

Primary: Violante et al. (2023), placed by their published recipe on the subject's
registered 10-10 positions.

| pair | electrodes | position |
|---|---|---|
| 1 (anterior) | e1 to e2 | e1: 25 mm from T9 toward FT9; e2: 10 mm from AF8 toward Fp2 |
| 2 (posterior) | e3 to e4 | e3: 25 mm from T9 toward TP9; e4: 10 mm from P8 toward PO8 |

Sensitivity: the 10-10 rendering of that montage, FT7-F8 (anterior) and TP7-P8
(posterior), the starting montage of Yatsuda et al. (2024).

Total 4 mA (peak pair currents). 1:1 = 2 + 2 mA; 1:3 = 1 mA anterior + 3 mA posterior.
Sweep (primary montage): posterior share `I_2 / (I_1 + I_2)` = 0.100 to 0.900 in steps
of 0.025.

The manuscript denotes the field per unit current by `F_j`, in (V/m)/mA, and
expresses pair currents in mA. The producer step, in Neuroelectrics' nonpublic TI
library, uses amperes throughout and denotes its fields per unit current by `E_j`,
in (V/m)/A. Thus the manuscript's `F_j` equals the producer's `E_j / 1000`;
multiplying by the corresponding current gives the same applied field.

## Orientation

- **Primary, held fixed:** `n*(x)`, the direction that maximizes the envelope excursion at
  1:1 (closed form, Grossman et al. 2017), chosen once per node and used for every ratio
  and all three maps. At 1:1 the envelope map along `n*` equals its maximum over
  orientation (checked to 2e-15). In the sensitivity grid each montage uses its own `n*`.
- **Sensitivity:** the radial direction from the centroid of the brain nodes.
- **Isotropic:** the signed mixing term averaged over uniform orientations before the
  magnitude, `<eps_1 eps_2>_n = lambda_0^2 I_1 I_2 (E_1 . E_2) / 3`.
- **Laminar (orientation comparison only):** the normalized gradient of HippUnfold's
  inner-outer Laplace coordinate, below. No map or ratio of Fig. 14 uses it.

## HippUnfold run (laminar direction)

| item | setting |
|---|---|
| image | `khanlab/hippunfold@sha256:b14d6593839d09de56c21c585df2c02fe78e045d53f445f9d52727dd766a408a` |
| version | HippUnfold 1.5.2-pre.2 |
| arguments | `/bids /out participant --modality T1w --participant-label IXI002 --cores 8` |
| configuration | otherwise the image's defaults: both hemispheres, output density 0p5mm, native output space |
| input | the subject's 1 mm T1 that FreeSurfer was run on, with the same grid and affine as the head model's T1, so HippUnfold's T1w-space outputs are in the mesh coordinates |
| segmentation model | nnU-Net `trained_model.3d_fullres.Task101_hcp1200_T1w.nnUNetTrainerV2.model_best.tar`, downloaded at run time from the URL pinned in the image (Zenodo record 4508747); sha256 `d5080d795b506a635c7d52a271c6d8e43d9d05e44291187ad9b2ba45e75ae22d` |
| file used | `sub-IXI002_dir-IO_hemi-L_space-cropT1w_label-hipp_desc-laplace_coords.nii.gz` (left inner-outer Laplace coordinate, 0.2 mm grid in T1 world coordinates) |
| laminar direction | normalized gradient of that coordinate at the nearest voxel to each ROI node, no smoothing; defined at 934 of the 1,568 ROI nodes; interior nodes (voxel and its six face neighbours inside the Laplace domain): 565 |

The run, with `<bids>` a BIDS dataset holding the T1 as `sub-IXI002/anat/sub-IXI002_T1w.nii.gz`:

    docker run -e HIPPUNFOLD_CACHE_DIR=/cache \
      -v <bids>:/bids:ro -v <out>:/out -v <cache>:/cache \
      khanlab/hippunfold@sha256:b14d6593839d09de56c21c585df2c02fe78e045d53f445f9d52727dd766a408a \
      /bids /out participant --modality T1w --participant-label IXI002 --cores 8

## Regions

| region | definition | nodes |
|---|---|---|
| target (ROI) | GM + WM nodes inside FreeSurfer aseg label 17 (Left-Hippocampus, 3903 mm^3), run on the same T1 | 1,568 |
| target, GM only (sensitivity) | GM nodes inside the same label | 1,174 |
| cortex | GM nodes outside the ROI | 273,544 |
| atlas label (sensitivity) | Neuromorphometrics label 48, warped into the subject (Dice 0.72 with aseg, centroids 1.6 mm apart) | 1,345 (GM only: 1,013) |

Mesh-image alignment with the aseg was checked by tag volume ratio, tag centroid hit
(worst, CSF 0.852 against 0.85) and WM centroid inside the aseg brain (0.998). All passed.

The output key `cortex` includes deep gray matter outside the ROI. The manuscript
therefore calls it the reference region and reports target-to-reference ratios;
it is not a cortex-only mask. The output keys remain unchanged.

## Statistics

- target-to-cortex ratio `tc_p95` = ROI p95 / cortex p95; `tc_mean` = ROI mean / cortex p95;
- degree-matched: the same statistic on the square root of each second-order map;
- focus: centroid of the top 10% of ROI nodes by the map's own value (5, 25, 50% as
  sensitivity); displacement from 1:1 along the ROI's first principal axis, anterior
  positive;
- sensitivity grid: the 1:1 to 1:3 displacement for 2 montages x 2 labels x 2 ROI tissue
  definitions x 4 focus fractions = 32 per map (`sensitivity_grid` in the JSON);
- GM-only ROI contrasts: the conditions table at 1:1 and 1:3 with the ROI restricted to its
  GM nodes, against the unchanged GM reference (`conditions_gm_only_roi`);
- steering, 1:1 to 1:3: for the 8 ROI variants of the grid (the focus fraction enters neither
  statistic), each map's ROI-mean change and the share of ROI and reference nodes where it
  rises, per node, along each montage's own `n*` and radially; the envelope rises where
  `|a| > 2|b|` and the mean square where `|a/b| < sqrt(5/3)`, with `a`, `b` the anterior and
  posterior polarizations at 1:1, checked node by node (`steering_1to3`);
- upper tail at 1:1: the ROI nodes above the cortical p95, their white-matter fraction and
  their centroid relative to the ROI centroid (`upper_tail_1to1` in the JSON).

## Interfaces

- interface: a face shared by two tetrahedra of different tissue tags (CSF/GM, GM/WM; this
  segmentation has no WM/CSF faces); conductivity ratio `r` from the table above
  (CSF/GM 4.475, GM/WM 2.667);
- near an interface: Euclidean distance from a node to the nearest interface vertex or face
  centroid of at most 2 mm;
- map jump across an interface: at each interface node, the mean element field over the
  adjacent tetrahedra on each side (from the node potentials), with the maps along the GM row's
  `n*`; beside it the jump-condition prediction `E_low = E_high + (r - 1)(E_high . nu) nu` with the
  area-weighted node normal `nu`, and the own-maximum maps (closed-form maxima over orientation)
  of the same side fields, whose continuum ratios obey `[1, r]` (`[1, r^2]` for second-order maps);
  the nodes outside the bound are counted, with the minimum and maximum, and the E1 normal jump
  and tangential mismatch at those nodes are given beside all nodes' (`outside_bound_E1`);
- field components: per face, each side's element field split on the face's own normal; the
  normal jump (low over high side) over the faces whose high-side normal component is at least
  a fraction `f` of `|E|`, `f` = 0, 0.05, 0.1, 0.2, 0.3, 0.5; the same per node.

## Scope of the checks

`code/check_fem_integration.py` compares the sweep arrays and sagittal slices with
the reported statistics. `code/make_fem_fig.py` redraws Fig. 14 from the same
two files. `code/fem_orientation_interface.json` reports the orientation and
interface statistics. Both JSON summaries include the hashes of the source
inputs. The legacy key `inputs_sha512` in `fem_quadmaps.json` contains
BLAKE2b-512 hashes.

Recomputing the head-model results (the fields, region labels, maps, statistics,
and orientation and interface numbers) requires the original IXI002 fields and
labels and Neuroelectrics' nonpublic TI library; the interface analysis also
requires the mesh and electric potentials. This distribution includes neither
the library nor these inputs. The IXI002 image slice and field maps carry the attribution
and license in [LICENSE](../LICENSE).
