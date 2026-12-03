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
DPBB = f"{SDP}/SDP_E_expected_bb-expectation/prices.json"
PEN3_CAP = f"{SDP}/SDP_E_pen3_in5_bb-none/prices.json"
NSTUDY = shlex.quote("results/q3/nstudy" if RESULTS_DIR == DEFAULT_RESULTS else (RESULTS_DIR / "nstudy").as_posix())
# December 2026 revision (Round 2 feedback): Q2's price bounds [0, max p + (1 - beta) tau_imp + alpha], outside option
# min(R, I) per scenario, the optimistic rule for every model, the chance constraint on the daily budget deficit, and
# SOS1 meter logic. IR is measured out of sample (all runs); the IR requirement in the pricing model is one extra
# experiment (steps 18-19, folders *_ir-exp).
EXPERIMENTS = (
    ("scenarios", "scenarios"),
    ("fixed_price_baselines", "baseline"),
    ("DP_cap_only", "sdp --model E --set expected --bb none --warm C"),
    ("DP_BB", "sdp --model E --set expected --time-limit 900 --warm C"),
    ("E_in5_cap_only", f"sdp --model E --set in5 --bb none --warm {POOL5},C"),
    ("E_in10_cap_only", f"sdp --model E --set in10 --bb none --warm {POOL10},C,{SDP}/SDP_E_in5_bb-none/prices.json"),
    ("E_in5", f"sdp --model E --set in5 --time-limit 1800 --warm {POOL5},C,{DPBB}"),
    ("CVaR_in5", f"sdp --model CVaR --set in5 --time-limit 1800 --warm {POOL5},C,{DPBB}"),
    ("CVaR_weight", f"sweep --model CVaR --param weight --values 0.01,0.25,0.75,1 --time-limit 600 --warm {POOL5}"),
    ("CVaR_alpha", f"sweep --model CVaR --param alpha --values 0.4,0.6,0.8 --weight 0.5 --time-limit 600 --warm {POOL5}"),
    # epsilon = 0 on in5 is solved in step 23, after the in10 runs: the epsilon = 0 prices of in10 balance the budget on
    # every in10 day, hence on the nested in5 days, and are a feasible start for it
    ("CC_budget_in5", f"sweep --model CC --param epsilon --values 0.2,0.4,0.6 --time-limit 1200 --warm {POOL5},C,{DPBB}"),
    ("E_in10", f"sdp --model E --set in10 --time-limit 1800 --warm {POOL10},C,{SDP}/SDP_E_in5_bb-expectation/prices.json"),
    ("CC_budget_in10", f"sweep --model CC --param epsilon --values 0,0.3 --set in10 --time-limit 1800 --warm {POOL10},C,{SDP}/SDP_E_in10_bb-expectation/prices.json"),
    ("CVaR_in10", f"sdp --model CVaR --set in10 --time-limit 1200 --warm {POOL10},{SDP}/SDP_E_in10_bb-expectation/prices.json"),
    ("E_pen3_cap_only", f"sdp --model E --penalty 3 --bb none --time-limit 900 --rules optimistic --warm C,{POOL5}"),
    # the cap-only solution at penalty 3 has a large budget surplus, hence is feasible with budget balance: first start
    ("E_pen3", f"sdp --model E --penalty 3 --time-limit 900 --start-time-limit 300 --rules optimistic "
               f"--warm {PEN3_CAP},C"),
    ("CVaR_pen3", f"sdp --model CVaR --penalty 3 --time-limit 900 --start-time-limit 300 --rules optimistic "
                  f"--warm {PEN3_CAP},{SDP}/SDP_E_pen3_in5_bb-expectation/prices.json,C"),
    ("IR_DP_BB", "sdp --model E --set expected --ir expectation --time-limit 900 --rules optimistic --warm C"),
    ("IR_E_in5", f"sdp --model E --set in5 --ir expectation --time-limit 1800 --rules optimistic --warm {POOL5},C,{SDP}/SDP_E_expected_bb-expectation_ir-exp/prices.json"),
    ("N_study", "nstudy --values 1,2,5,10,20 --time-limit 1800"),
    ("summary", "summary"),
    # Section 3.4: choice between the near-optimal N = 10 vectors (and the N = 5 and DP^BB vectors for reference) on an
    # independent validation draw (seed 500, 100 scenarios); appended last so that the step numbers 1-21 are unchanged
    ("select_validation", f"select --inner in10 --val-seed 500 --val-size 100 --oos --candidates "
                          f"{SDP}/SDP_E_in10_bb-expectation/prices.json,{NSTUDY}/N10/prices.json,"
                          f"{SDP}/SDP_E_in5_bb-expectation/prices.json,{DPBB}"),
    ("CC_budget_eps0_in5", f"sdp --model CC --epsilon 0 --set in5 --time-limit 1200 --start-time-limit 300 "
                           f"--warm {SDP}/SDP_CC_eps0_in10_bb-expectation/prices.json,{SDP}/SDP_CC_eps0_in5_bb-expectation/prices.json,C"),
    # every report figure and the deviation table of Section 3.5 from the saved results (no solve)
    ("figures", "figures"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Print each reproducible command.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--from", dest="first", type=int, choices=range(1, len(EXPERIMENTS) + 1), default=1)
    parser.add_argument("--to", dest="last", type=int, choices=range(1, len(EXPERIMENTS) + 1), default=len(EXPERIMENTS),
                        help="last experiment to run (with --from)")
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

    chosen = range(args.first, args.last + 1) if args.only is None else (args.only,)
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
