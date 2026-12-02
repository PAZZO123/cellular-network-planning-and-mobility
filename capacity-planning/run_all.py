"""
Run every step (and lab) script of this project in order, with one command:

    python run_all.py              all steps, then all labs
    python run_all.py --steps      steps only
    python run_all.py --labs       labs only

Works from any folder: it switches to this project's folder first, so figures and logs
always land in this project's figures/ (and logs/).
Stops at the first script that fails and says which one.
"""
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)


def order(name):
    """step2 before step10 (number order, not alphabetical); steps before labs."""
    kind = 0 if name.startswith("step") else 1
    return kind, int(re.search(r"\d+", name).group())


want = sys.argv[1] if len(sys.argv) > 1 else "--all"
scripts = sorted((f for f in os.listdir(HERE) if re.match(r"(step|lab)\d+.*\.py$", f)), key=order)
if want == "--steps":
    scripts = [s for s in scripts if s.startswith("step")]
elif want == "--labs":
    scripts = [s for s in scripts if s.startswith("lab")]

project = os.path.basename(HERE)
print(f"Running {len(scripts)} scripts of {project}\n")
start_all = time.time()
for i, s in enumerate(scripts, 1):
    print("=" * 100)
    print(f"[{i}/{len(scripts)}] python {s}")
    print("=" * 100, flush=True)
    t0 = time.time()
    code = subprocess.call([sys.executable, s])
    if code != 0:
        print(f"\nSTOPPED: {s} failed (exit code {code}). Fix it, then run again.")
        sys.exit(code)
    print(f"--- {s} done in {time.time() - t0:.1f} s\n", flush=True)
print(f"All {len(scripts)} scripts of {project} finished in {time.time() - start_all:.0f} s. "
      f"Figures are in {os.path.join(project, 'figures')}.")
