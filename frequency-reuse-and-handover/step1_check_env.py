"""
Mini Project 3.1, Procedure step 1:
Verify NumPy and Matplotlib import correctly and print their versions
before writing any simulation logic.
"""
import platform
import sys

import matplotlib
import numpy as np

print(f"Python     {platform.python_version()}  ({sys.executable})")
print(f"NumPy      {np.__version__}")
print(f"Matplotlib {matplotlib.__version__}")

# Quick sanity checks that both libraries actually work, not just import.
x = np.linspace(0, 1, 5)
assert np.isclose(x.sum(), 2.5), "NumPy arithmetic check failed"
matplotlib.use("Agg")  # draw to files, no window needed
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.plot(x, x**2)
plt.close(fig)
print("OK: NumPy computes and Matplotlib can draw. Ready for step 2.")
