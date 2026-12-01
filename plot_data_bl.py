# Law of the wall from the JHTDB transitional boundary layer data (u_mean, y; see turb_bl_dp.py)
import numpy as np
from matplotlib import pyplot as plt

nu = 1.25e-3                                # kinematic viscosity of the JHTDB dataset (U_inf = 1)
u_mean = np.loadtxt('u_mean')
y = np.loadtxt('y')
u_star = np.sqrt(nu*u_mean[0]/y[0])         # friction velocity from the wall gradient at the first point

# create values of u+
u_plus = u_mean/u_star

# create values of y+
y_plus = y*u_star/nu

plt.figure(1)

plt.semilogx(y_plus, u_plus, label='DNS (mean of 50 snapshots)')

# Reference lines: viscous sublayer u+ = y+ and log law u+ = ln(y+)/kappa + B
kappa, B = 0.41, 5.0
y_sub = np.linspace(1, 15, 50)
y_log = np.logspace(np.log10(5), 3, 50)
plt.semilogx(y_sub, y_sub, 'k--', label='$u^+ = y^+$')
plt.semilogx(y_log, np.log(y_log)/kappa + B, 'k-.', label=r'$u^+ = \ln(y^+)/\kappa + B$')

plt.xlabel('$y^+$')
plt.ylabel('$u^+$')

plt.xlim(1,1000)
plt.ylim(0)
plt.legend()
plt.grid(True, which = 'both')
plt.show()
