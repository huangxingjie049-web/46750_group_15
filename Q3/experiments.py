"""Run the Q3 report experiments in order after the project validation."""

import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path
from shutil import copytree

from q3.paths import RESULTS_DIR

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESULTS = ROOT / "results" / "q3"
SDP = shlex.quote("results/q3/sdp" if RESULTS_DIR == DEFAULT_RESULTS else (RESULTS_DIR / "sdp").as_posix())
N5 = "data/q3/n5_vectors"
POOL5 = "pool:in5"
POOL10 = "pool:in10"
EXPERIMENTS = (
    ("scenarios", "scenarios"),
    ("fixed_price_baselines", "baseline"),
    ("DP_cap_only", "sdp --model E --set expected --bb none"),
    ("DP_BB", "sdp --model E --set expected --time-limit 600"),
    ("E_in5_cap_only", f"sdp --model E --set in5 --bb none --warm {POOL5}"),
    ("E_in10_cap_only", f"sdp --model E --set in10 --bb none --warm {POOL10},{SDP}/SDP_E_in5_bb-none/prices.json"),
    ("E_in5", f"sdp --model E --set in5 --time-limit 1800 --warm {POOL5}"),
    ("CVaR_in5", f"sdp --model CVaR --set in5 --time-limit 1800 --warm {POOL5}"),
    ("CVaR_weight", f"sweep --model CVaR --param weight --values 0.01,0.25,0.75,1 --time-limit 600 --warm {POOL5}"),
    ("CVaR_alpha", f"sweep --model CVaR --param alpha --values 0.4,0.6,0.8 --weight 0.5 --time-limit 600 --warm {POOL5}"),
    ("CC_in5", f"sweep --model CC --param epsilon --values 0,0.2,0.4,0.6 --time-limit 600 --warm {POOL5}"),
    ("CC_in10", f"sweep --model CC --param epsilon --values 0,0.3,0.6 --set in10 --time-limit 1800 --warm {POOL10},{N5}/D.json,{N5}/A.json"),
    ("E_in10", f"sdp --model E --set in10 --time-limit 900 --warm {POOL10},{N5}/D.json"),
    ("CVaR_in10", f"sdp --model CVaR --set in10 --time-limit 900 --warm {POOL10},{N5}/D.json"),
    ("select_in5", "select --oos"),
    ("E_pen3", f"sdp --model E --penalty 3 --time-limit 900 --rules optimistic --warm {POOL5}"),
    ("CVaR_pen3", f"sdp --model CVaR --penalty 3 --time-limit 900 --rules optimistic --warm {POOL5}"),
    ("CC_pen3", f"sweep --model CC --param epsilon --values 0,0.2,0.4,0.6 --penalty 3 --time-limit 900 --warm {POOL5}"),
    ("N_study", "nstudy --values 1,2,5,10,20 --time-limit 1800"),
    ("summary", "summary"),
    ("figures", "figures"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Print each reproducible command.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--from", dest="first", type=int, choices=range(1, len(EXPERIMENTS) + 1), default=1)
    group.add_argument("--only", type=int, choices=range(1, len(EXPERIMENTS) + 1))
    group.add_argument("--recorded-figures", action="store_true", help="Redraw from the recorded outputs without solving.")
    args = parser.parse_args()
    if args.recorded_figures:
        if args.dry_run:
            parser.error("--dry-run is for individual experiments or the full suite.")
        review = RESULTS_DIR / "recorded_review"
        copytree(DEFAULT_RESULTS / "recorded", review, dirs_exist_ok=True)
        env = {**os.environ, "Q3_RESULTS_DIR": str(review), "Q3_FIGURES_DIR": str(review / "figures")}
        return subprocess.run([sys.executable, "Q3/run_q3.py", "figures"], cwd=ROOT, env=env).returncode

    chosen = range(args.first, len(EXPERIMENTS) + 1) if args.only is None else (args.only,)
    for number in chosen:
        name, command = EXPERIMENTS[number - 1]
        print(f"{number:02d} {name}  python Q3/run_q3.py {command}", flush=True)
        if args.dry_run:
            continue
        log = RESULTS_DIR / "logs" / f"{number:02d}_{name}.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        print(f"   log: {os.path.relpath(log, ROOT)}", flush=True)
        with log.open("w", encoding="utf-8") as stream:
            result = subprocess.run([sys.executable, "-u", "Q3/run_q3.py", *shlex.split(command)],
                                    cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode:
            print(f"Experiment {number} failed. See {os.path.relpath(log, ROOT)}.", file=sys.stderr)
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
