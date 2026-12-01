# Advanced Fluid Mechanics: teaching codes

Python scripts and an interactive tool I used to teach my Advanced Fluid Mechanics class: compressible flow, open-channel
flow, kinematics and the law of the wall.

## Law of the Wall Explorer

**Try it: [dpcfd.com/afm/law-of-the-wall/](https://dpcfd.com/afm/law-of-the-wall/)**

An interactive plot of u⁺ against y⁺ for a turbulent boundary layer, built from the class's DNS data:

- the viscous sublayer, buffer layer, log layer and outer layer, shaded;
- u⁺ = y⁺, the log law with adjustable κ and B, and Spalding's composite law;
- the DNS mean and its 50 instantaneous snapshots, which can be played one after another, to show that single snapshots
  scatter widely and only their average follows the law of the wall;
- a wall-units calculator that estimates u_τ and the first-cell height for a target y⁺ on a flat plate.

The page is `law-of-the-wall/index.html` (plain HTML and JavaScript, no build step). Its data file
`law-of-the-wall/dns.js` is generated from the files below with `python3 tools/make_dns_js.py`.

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
| `turb_bl_dp.py` | Downloads streamwise velocity profiles from the JHTDB transitional boundary layer (needs `pyJHTDB`) |
| `plot_data.py` | Plots the downloaded instantaneous profiles and their mean |
| `plot_data_bl.py` | The law of the wall: the DNS mean in wall units against u⁺ = y⁺ and the log law |

Data files written by `turb_bl_dp.py`: `y` (wall-normal positions), `u_vel` (50 snapshots of the streamwise velocity at
those positions) and `u_mean` (their average). `y_values` is from an earlier, coarser download.

Requirements: Python 3 with `numpy`, `scipy` and `matplotlib`. Run a script from the repository root, for example
`python3 plot_data_bl.py`.

## About the DNS data

The boundary-layer data come from the [Johns Hopkins Turbulence Databases](https://turbulence.idies.jhu.edu/)
(transitional boundary layer dataset), sampled at one point in the turbulent region (x = 900, z = 50; Re_τ ≈ 520,
Re_θ ≈ 1100). The scripts that download and plot them follow the examples on the JHTDB website.

The mean is an average of only 50 snapshots, 0.25 time units apart, at that one point. That is too few to converge
the statistics, so above y⁺ ≈ 10 it sits about two units of u⁺ below the standard log law (κ = 0.41, B = 5.0); the
near-wall agreement with u⁺ = y⁺ is very good. Please acknowledge the JHTDB if you use the data.

## History

Written in 2019 and first published at [divyaprakashpoddar/afm](https://github.com/divyaprakashpoddar/afm). Updated in
2026: the law-of-the-wall explorer, this README, and fixes so every script runs with current NumPy, SciPy and
Matplotlib (`plot_3d.py`, `plot_data_bl.py`; the Mach number in `f_flow.py` is now V/a).
