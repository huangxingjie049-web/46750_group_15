"""Run the Assignment 2 validation checks through the selected question."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHECKS = (
    ("Q1", (("Q1/base_case.py",),)),
    ("Q2", (
        ("Q2/run_experiment.py", "follower-kkt"),
        ("Q2/run_experiment.py", "stationarity"),
        ("Q2/run_experiment.py", "c-prices"),
        ("Q2/run_experiment.py", "accounting"),
    )),
    ("Q3", (
        ("Q3/run_q3.py", "validate"),
        ("Q3/run_q3.py", "sdp-validate"),
        ("-m", "pytest", "Q3/tests/test_q3.py", "-q"),
    )),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("validate",), nargs="?", default="validate")
    parser.add_argument("through", choices=("q1", "q2", "q3"), nargs="?", default="q3")
    args = parser.parse_args()
    selected = CHECKS[:int(args.through[1])]

    for index, (question, commands) in enumerate(selected):
        for command in commands:
            print(f"\n{question}  python {' '.join(command)}", flush=True)
            status = subprocess.run([sys.executable, *command], cwd=ROOT).returncode
            if status:
                print(f"{question}: FAIL (exit {status})", flush=True)
                for downstream, _ in selected[index + 1:]:
                    print(f"{downstream}: BLOCKED (requires {question})", flush=True)
                return status
        print(f"{question}: PASS", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
