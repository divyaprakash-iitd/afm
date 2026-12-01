"""Average the streamwise velocity profile of the JHTDB transitional boundary layer over the span and over time.

Usage: python3 tools/average_profile.py [N_TIMES]        (from the repository root; default 24 times)

For each time, one request gets u at 64 spanwise positions x 60 wall-normal positions (3840 points, inside the
4096-point limit of the testing token) and a second gets du/dy at the wall at the same 64 positions. The running
average is written to jhtdb_mean_profile.csv after every time, so the script can be stopped at any point.
Each time takes about a minute (the server often needs a retry). Needs `pip install givernylocal`.
"""
import sys
import time
import numpy as np
from givernylocal.turbulence_dataset import turb_dataset
from givernylocal.turbulence_toolkit import getData

n_times = int(sys.argv[1]) if len(sys.argv) > 1 else 24
cube = turb_dataset(dataset_title='transition_bl', output_path='./jhtdb_output', auth_token='')
cube.auth_token = cube.metadata['constants']['pyJHTDB_testing_token']


def fetch(variable, t, spatial_method, operator, points, tries=6):
    points = np.asarray(points, dtype=np.float64)
    for attempt in range(tries):
        try:
            result = getData(cube, variable, float(t), 'none', spatial_method, operator, points, verbose=False)
            return np.array(result[0] if isinstance(result, list) else result)
        except Exception as error:
            message = str(error).strip().splitlines()[-1]
            time.sleep(1 + attempt)
    raise RuntimeError(f'JHTDB request failed {tries} times: {message}')


nu, x0 = 1 / 800, 900.0
z = np.linspace(0, 240, 64, endpoint=False)
y = np.geomspace(0.005, 15, 60)
times = np.linspace(0, 1175, 100)[:n_times]        # 11.9 time units apart, starting from t = 0
profile = [[x0, yy, zz] for zz in z for yy in y]
wall = [[x0, 0.0, zz] for zz in z]

u_sum, u2_sum, dudy = np.zeros_like(y), np.zeros_like(y), []
for i, t in enumerate(times, start=1):
    u = fetch('velocity', t, 'lag4', 'field', profile)[:, 0].reshape(len(z), len(y))
    dudy.append(fetch('velocity', t, 'fd4noint', 'gradient', wall)[:, 1].mean())
    u_sum += u.mean(axis=0)
    u2_sum += (u ** 2).mean(axis=0)
    u_mean, u_tau = u_sum / i, np.sqrt(nu * np.mean(dudy))
    u_rms = np.sqrt(np.maximum(u2_sum / i - u_mean ** 2, 0))
    header = (f'JHTDB transitional boundary layer, x = {x0:g}, mean over {len(z)} spanwise positions and {i} times '
              f'(t = {times[0]:g} to {t:.1f}). nu = 1/800, U_inf = 1. Wall gradient du/dy = {np.mean(dudy):.5f}, '
              f'u_tau = {u_tau:.5f}.\ny,u_mean,u_rms')
    np.savetxt('jhtdb_mean_profile.csv', np.column_stack([y, u_mean, u_rms]), delimiter=',', header=header,
               fmt='%.6g', comments='# ')
    print(f'{i}/{n_times}  t = {t:6.1f}  u_tau = {u_tau:.5f}', flush=True)
