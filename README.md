# Advanced Fluid Mechanics: teaching codes

Python scripts, a notebook and an interactive tool I used to teach my Advanced Fluid Mechanics class: compressible flow,
open-channel flow, kinematics and the law of the wall.

## Law of the Wall Explorer

**Try it: [dpcfd.com/afm/law-of-the-wall/](https://dpcfd.com/afm/law-of-the-wall/)**

An interactive plot of u⁺ against y⁺ for a turbulent boundary layer, built from the class's DNS data:

- the viscous sublayer, buffer layer, log layer and outer layer, shaded;
- u⁺ = y⁺, the log law with adjustable κ and B, and Spalding's composite law;
- a converged DNS mean, which follows the law of the wall closely;
- the class data: 50 instantaneous snapshots at one point, which can be played one after another, and their mean, to show
  how far single snapshots, and even a short average at one point, are from the converged mean;
- a wall-units calculator that estimates u_τ and the first-cell height for a target y⁺ on a flat plate.

The page is `law-of-the-wall/index.html` (plain HTML and JavaScript, no build step). Its data file
`law-of-the-wall/dns.js` is generated from the data files below with `python3 tools/make_dns_js.py`.

## Downloading the data yourself: notebook

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/divyaprakash-iitd/afm/blob/master/jhtdb_law_of_the_wall.ipynb)

`jhtdb_law_of_the_wall.ipynb` downloads velocity profiles from the JHTDB with its current Python client
(`givernylocal`), step by step: one instantaneous profile, u_τ from the velocity gradient at the wall, the profile in
wall units, and then averages over the span and over time until the mean settles onto the law of the wall. It runs in
Google Colab with nothing to install and uses the JHTDB's shared testing token; averaging over 10 times takes 5 to 10
minutes, depending on how busy the server is. The notebook is written by `tools/make_notebook.py`.

## Scripts

| Script | Topic |
|---|---|
| `nozzle_afm.py` | Isentropic nozzle: temperature, velocity, density, area, speed of sound and Mach number against pressure |
| `f_flow.py` | Fanno flow: the Fanno line in the T–s plane |
| `ocf_plot.py` | Best hydraulic cross-section of a rectangular open channel (Manning's equation) |
| `lam_plot.py` | Laminar pipe flow: the parabolic velocity profile |
| `plot_3d.py` | A 3D velocity field drawn with arrows |
| `plot_animation.py` | An unsteady 2D velocity field, animated |
| `plot_afm_test.py` | A mean signal with random fluctuations superimposed (Reynolds decomposition) |
| `turb_bl_dp.py` | The 2019 download of velocity profiles from the JHTDB, with the old `pyJHTDB` client (see the notebook for the current way) |
| `plot_data.py` | Plots the downloaded instantaneous profiles and their mean |
| `plot_data_bl.py` | The law of the wall: the DNS mean in wall units against u⁺ = y⁺ and the log law |

Data files written by `turb_bl_dp.py`: `y` (wall-normal positions), `u_vel` (50 snapshots of the streamwise velocity at
those positions) and `u_mean` (their average). `y_values` is from an earlier, coarser download.
`jhtdb_mean_profile.csv` is the converged mean (y, mean u and rms of u), written by `tools/average_profile.py`.

Requirements: Python 3 with `numpy`, `scipy` and `matplotlib`. Run a script from the repository root, for example
`python3 plot_data_bl.py`.

## About the DNS data

The boundary-layer data come from the [Johns Hopkins Turbulence Databases](https://turbulence.idies.jhu.edu/)
(transitional boundary layer dataset), at x = 900 in the turbulent region (Re_τ ≈ 455, Re_θ ≈ 1290). The scripts that
download and plot them follow the examples on the JHTDB website.

- **Converged mean** (`jhtdb_mean_profile.csv`): averaged over 64 spanwise positions and 24 times (t = 0 to 273), with
  u_τ = 0.0444 from the mean velocity gradient at the wall. It follows u⁺ = y⁺ and the log law (κ = 0.41, B = 5.0) closely:
  u⁺ = 16.3 at y⁺ = 100, where the log law gives 16.2.
- **Class data** (`y`, `u_vel`, `u_mean`): 50 snapshots, 0.25 time units apart, at the single point z = 50. Over such a
  short time the wall shear at that point is about 40% above the long-run average (u_τ = 0.0525), and the mean sits about
  two units of u⁺ below the log law, a useful lesson in why turbulence statistics need long averages.

Please acknowledge the JHTDB if you use the data.

## History

Written in 2019 and first published at [divyaprakashpoddar/afm](https://github.com/divyaprakashpoddar/afm). Updated in
2026: the law-of-the-wall explorer, the download notebook and the converged profile, this README, and fixes so every script runs with current NumPy, SciPy and
Matplotlib (`plot_3d.py`, `plot_data_bl.py`; the Mach number in `f_flow.py` is now V/a).
