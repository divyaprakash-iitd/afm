"""Write jhtdb_law_of_the_wall.ipynb (run from the repository root: python3 tools/make_notebook.py).

The notebook is kept as this script so that its text and code are easy to review and edit.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
REPO = 'divyaprakash-iitd/afm'

nb.cells = [
md(f"""# Downloading turbulence data from the Johns Hopkins Turbulence Databases

<a href="https://colab.research.google.com/github/{REPO}/blob/master/jhtdb_law_of_the_wall.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"></a>

The [Johns Hopkins Turbulence Databases](https://turbulence.idies.jhu.edu/) (JHTDB) store complete direct numerical
simulations (DNS) of turbulent flows, and let anyone ask for the velocity at any point and time. In this notebook we
download velocity profiles from a **flat-plate boundary layer** and check the **law of the wall** ourselves:

1. look at the dataset;
2. download one instantaneous velocity profile;
3. find the friction velocity $u_\\tau$ from the velocity gradient at the wall;
4. plot the profile in wall units, $u^+ = \\bar u / u_\\tau$ against $y^+ = y u_\\tau / \\nu$;
5. average over the span and over time, and watch the mean settle onto the law of the wall.

Companion interactive plot: [Law of the Wall Explorer](https://dpcfd.com/afm/law-of-the-wall/).

*Runs in Google Colab (button above) or any Jupyter installation. Downloads need an internet connection.*"""),

md("""## Setup

`givernylocal` is the JHTDB's Python client. Its `getData` function returns the velocity (or pressure, or gradients) at
the points we ask for."""),
code("""%pip install -q givernylocal

import time
import numpy as np
import matplotlib.pyplot as plt
from givernylocal.turbulence_dataset import turb_dataset
from givernylocal.turbulence_toolkit import getData"""),

md("""### Authorization token

The JHTDB has a shared **testing token**, limited to 4096 points per request; that is enough for everything here. For
larger downloads, request a personal token by email (address printed below) and paste it into `MY_TOKEN`."""),
code("""MY_TOKEN = ''          # paste a personal token here, or leave empty to use the testing token

cube = turb_dataset(dataset_title='transition_bl', output_path='./jhtdb_output', auth_token=MY_TOKEN)
constants = cube.metadata['constants']
if not MY_TOKEN:
    cube.auth_token = constants['pyJHTDB_testing_token']
print('Using the', 'personal' if MY_TOKEN else 'testing', 'token. Request a personal one from', constants['turbulence_email_address'])"""),

md("""The server is busy at times and some requests fail with `result was not filled correctly`; trying again usually
works. This helper retries a few times and returns the result as a NumPy array."""),
code("""def fetch(variable, t, spatial_method, operator, points, tries=6):
    \"\"\"getData with retries: returns an array with one row per point.\"\"\"
    points = np.asarray(points, dtype=np.float64)
    for attempt in range(tries):
        try:
            result = getData(cube, variable, float(t), 'none', spatial_method, operator, points, verbose=False)
            return np.array(result[0] if isinstance(result, list) else result)
        except Exception as error:
            message = str(error).strip().splitlines()[-1]
            time.sleep(1 + attempt)
    raise RuntimeError(f'JHTDB request failed {tries} times: {message}')"""),

md("""## 1. The dataset

The **transitional boundary layer** (`transition_bl`) is a DNS of the flow over a flat plate: laminar near the leading
edge, transitional further along, and fully turbulent downstream. All quantities are non-dimensional: the free-stream
velocity is $U_\\infty = 1$ and the kinematic viscosity is $\\nu = 1/800$."""),
code("""nu = 1 / 800
sim = cube.metadata['datasets']['transition_bl']['simulation']
for axis in 'xyzt':
    lim = sim[axis + 'lims']
    print(f"{axis}: {float(lim['lower']):g} to {float(lim['upper']):g}, {lim['n']} grid points or time steps")"""),

md("""## 2. One instantaneous velocity profile

We ask for the streamwise velocity $u$ along a wall-normal line at $x = 900$ (well into the turbulent region), at one
spanwise position $z = 50$ and one time $t = 100$. `lag4` interpolates between grid points; `field` asks for the
velocity itself (not its gradient). Each row of the result is $(u, v, w)$."""),
code("""x0, z0, t0 = 900.0, 50.0, 100.0
y = np.geomspace(0.005, 15, 60)                      # finer near the wall, where the profile changes fastest
line = [[x0, yy, z0] for yy in y]

u_inst = fetch('velocity', t0, 'lag4', 'field', line)[:, 0]

plt.figure(figsize=(5, 4))
plt.plot(u_inst, y)
plt.xlabel('$u$'); plt.ylabel('$y$'); plt.title(f'Instantaneous profile at x = {x0:g}, z = {z0:g}, t = {t0:g}')
plt.grid(True); plt.show()"""),

md("""## 3. Friction velocity from the wall gradient

At the wall the shear stress is $\\tau_w = \\mu\\, \\partial u/\\partial y$, so $u_\\tau = \\sqrt{\\tau_w/\\rho} = \\sqrt{\\nu\\, \\partial u/\\partial y}$.
With the `gradient` operator, each row holds the nine velocity derivatives
$(\\partial u/\\partial x, \\partial u/\\partial y, \\partial u/\\partial z, \\partial v/\\partial x, \\dots)$, so column 1 is
$\\partial u/\\partial y$. `fd4noint` is a fourth-order finite difference on the grid."""),
code("""dudy_inst = fetch('velocity', t0, 'fd4noint', 'gradient', [[x0, 0.0, z0]])[0, 1]
u_tau_inst = np.sqrt(nu * dudy_inst)
print(f'du/dy at the wall = {dudy_inst:.4f},  u_tau = {u_tau_inst:.4f}')"""),

md("""## 4. Wall units and the law of the wall

Near the wall, $u^+ = y^+$ (viscous sublayer). Further out, the **log law** $u^+ = \\frac{1}{\\kappa}\\ln y^+ + B$ holds,
with $\\kappa \\approx 0.41$ and $B \\approx 5.0$."""),
code("""kappa, B = 0.41, 5.0

def law_of_the_wall_axes(title):
    yp = np.geomspace(0.1, 1000, 200)
    plt.figure(figsize=(6, 4.2))
    plt.semilogx(yp[yp < 15], yp[yp < 15], 'k--', label='$u^+ = y^+$')
    plt.semilogx(yp[yp > 5], np.log(yp[yp > 5]) / kappa + B, 'k-.', label=r'$u^+ = \\ln(y^+)/\\kappa + B$')
    plt.xlabel('$y^+$'); plt.ylabel('$u^+$'); plt.xlim(0.5, 1000); plt.ylim(0, 25)
    plt.grid(True, which='both', alpha=0.4); plt.title(title)

law_of_the_wall_axes('One instant at one point')
plt.semilogx(y * u_tau_inst / nu, u_inst / u_tau_inst, label='instantaneous')
plt.legend(); plt.show()"""),

md("""A single instant does **not** follow the law of the wall: turbulence makes the instantaneous profile wander. The law
of the wall describes the **mean** velocity, so we average. The flow is statistically the same at every spanwise
position $z$ and at every time, so we can average over both."""),

md("""## 5. Averaging over the span and over time

For each time we download the profile at 64 spanwise positions in one request ($64 \\times 60 = 3840$ points, inside
the 4096-point limit of the testing token), together with the wall gradient at the same 64 positions. Times are spread
over the whole record, so that they are roughly independent. More times give a better-converged mean, but each time
takes about half a minute to a minute to download, depending on how busy the server is; 10 times take 5 to 10 minutes."""),
code("""n_times = 10
times = np.linspace(0, 1175, n_times)
z = np.linspace(0, 240, 64, endpoint=False)
profile_points = [[x0, yy, zz] for zz in z for yy in y]
wall_points = [[x0, 0.0, zz] for zz in z]

u_sum = np.zeros_like(y)
dudy_sum = 0.0
history = []                                           # running u_tau and u+ at y+ about 100, for the convergence plot
for i, t in enumerate(times, start=1):
    u = fetch('velocity', t, 'lag4', 'field', profile_points)[:, 0].reshape(len(z), len(y))
    dudy = fetch('velocity', t, 'fd4noint', 'gradient', wall_points)[:, 1]
    u_sum += u.mean(axis=0)
    dudy_sum += dudy.mean()
    u_tau = np.sqrt(nu * dudy_sum / i)
    up, yp = u_sum / i / u_tau, y * u_tau / nu
    history.append((i, u_tau, np.interp(np.log(100), np.log(yp), up)))
    print(f'{i:2d}/{n_times}  t = {t:6.1f}   u_tau = {u_tau:.4f}', end='\\r')

u_mean = u_sum / n_times
u_tau = np.sqrt(nu * dudy_sum / n_times)
print(f'\\nAveraged over {n_times} times x {len(z)} spanwise points: u_tau = {u_tau:.4f}')"""),
code("""law_of_the_wall_axes(f'Mean over {n_times} times and {len(z)} spanwise positions')
plt.semilogx(y * u_tau_inst / nu, u_inst / u_tau_inst, color='0.7', label='one instant (section 4)')
plt.semilogx(y * u_tau / nu, u_mean / u_tau, 'C3', lw=2.5, label='mean')
plt.legend(); plt.show()

n, ut, up100 = np.array(history).T
fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
ax[0].plot(n, ut, 'o-'); ax[0].set_xlabel('number of times averaged'); ax[0].set_ylabel(r'$u_\\tau$')
ax[1].plot(n, up100, 'o-'); ax[1].axhline(np.log(100) / kappa + B, color='k', ls='-.', label='log law')
ax[1].set_xlabel('number of times averaged'); ax[1].set_ylabel('$u^+$ at $y^+ = 100$'); ax[1].legend()
for a in ax: a.grid(True, alpha=0.4)
plt.tight_layout(); plt.show()"""),

md("""## 6. Things to try

1. **Fit the log law.** Fit $u^+ = \\frac{1}{\\kappa}\\ln y^+ + B$ to the mean for $30 < y^+ < 0.2\\,\\delta^+$ and compare
   your $\\kappa$ and $B$ with 0.41 and 5.0.
2. **Move upstream.** Repeat at $x = 200$, where the boundary layer is still laminar. What does the profile look like in
   wall units?
3. **How many samples?** Plot the mean for 1, 3 and 10 times. Why do the instantaneous profiles scatter so much more in the
   buffer layer than in the viscous sublayer?
4. **Reynolds stress.** Download $v$ as well (column 1 of the velocity result), form $u' = u - \\bar u$ and
   $v' = v - \\bar v$, and plot $-\\overline{u'v'}^+$ against $y^+$.

## Acknowledgement

Data: the Johns Hopkins Turbulence Databases, transitional boundary layer dataset. If you use JHTDB data in your work,
please acknowledge the database as described on [its website](https://turbulence.idies.jhu.edu/)."""),
]

nb.metadata = {'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'},
               'language_info': {'name': 'python'}, 'colab': {'provenance': []}}
nbf.write(nb, 'jhtdb_law_of_the_wall.ipynb')
print('wrote jhtdb_law_of_the_wall.ipynb with', len(nb.cells), 'cells')
