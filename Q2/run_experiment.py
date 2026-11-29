"""Run one Q2 experiment and save its console output under results/q2/logs/."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

Q2_DIR = Path(__file__).resolve().parent
ROOT = Q2_DIR.parent
LOGS = ROOT / "results" / "q2" / "logs"
MANAGER = "Q2_2/run_manager_parameterized.py"
EXPERIMENTS = {
    "follower-kkt": ("Q2_1/run_kkt_validation.py",),
    "stationarity": ("Q2_1/verify_manual_kkt.py",),
    "c-prices": ("Q2_2/check_q2_step3_c_prices.py",),
    "outside-options": ("Q2_2/generate_cap_outside_costs.py",),
    "dp": (MANAGER, "--mode", "DP", "--cap", "1.00"),
    "bb": (MANAGER, "--mode", "BB", "--cap", "1.00"),
    "transfer": (MANAGER, "--mode", "TRANSFER", "--cap", "1.00"),
    "strict-ir": (MANAGER, "--mode", "STRICT_IR", "--cap", "1.00"),
    "strict-ir-110": (MANAGER, "--mode", "STRICT_IR", "--cap", "1.10"),
    "bb-090": (MANAGER, "--mode", "BB", "--cap", "0.90"),
    "bb-110": (MANAGER, "--mode", "BB", "--cap", "1.10"),
    "ir-relaxation": ("Q2_2/run_manager_ir_relaxation.py",),
    "figures": ("Q2_2/plot_q2_figures.py",),
    "accounting": ("Q2_2/manager_accounting.py",),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", choices=EXPERIMENTS)
    args = parser.parse_args()

    script, *options = EXPERIMENTS[args.experiment]
    entry = (Q2_DIR / script).relative_to(ROOT)
    LOGS.mkdir(parents=True, exist_ok=True)
    log = LOGS / f"{args.experiment}.log"
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    with log.open("w", encoding="utf-8") as file:
        print(f"python {entry.as_posix()} {' '.join(options)}".rstrip(), file=file)
        with subprocess.Popen(
            [sys.executable, "-u", str(entry), *options],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        ) as process:
            for line in process.stdout:
                print(line, end="", flush=True)
                file.write(line)
                file.flush()
            status = process.wait()
        print(f"Exit status: {status}", file=file)
    print(f"Log: {log.relative_to(ROOT)}")
    return status


if __name__ == "__main__":
    sys.exit(main())
