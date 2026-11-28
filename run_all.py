"""Run every Q1 step in order.

    python run_all.py              # solve all models (needs Gurobi), then post-process
    python run_all.py --no-solve   # only the steps that read saved results (no Gurobi)
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SOLVE_STEPS = [
    ["base_case.py"],                 # R, I, C base case
    ["main.py", "--variant", "all"],  # results/minimum
    ["audit_reference_ties.py"],
]
POST_STEPS = [
    ["contract_metrics.py"],
    ["sensitivity.py"],               # needs Gurobi; replaced by plot_results.py with --no-solve
    ["settlement_analysis.py"],
    ["build_conclusions.py"],
]


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-solve", action="store_true",
                        help="skip every Gurobi solve and reuse the saved results")
    args = parser.parse_args()
    steps = [] if args.no_solve else list(SOLVE_STEPS)
    for step in POST_STEPS:
        if args.no_solve and step == ["sensitivity.py"]:
            step = ["plot_results.py"]
        steps.append(step)
    for step in steps:
        print(f"\n=== python {' '.join(step)}", flush=True)
        subprocess.run([sys.executable, *step], cwd=ROOT, check=True)
    print("\nAll steps finished. Outputs are in results/.")


if __name__ == "__main__":
    main()
