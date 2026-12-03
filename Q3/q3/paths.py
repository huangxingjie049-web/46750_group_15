"""Folder layout of the repository, as seen from Question 3.

Q3/ sits next to Q1/ and Q2/ at the repository root. Question 3 READS the Q1 and Q2 code and
outputs (it never modifies them):

    Q1/main.py                       load_data(): the 16 members of the base case (d1)
    data/                         the supplied JSON inputs (identical to the starter package)
    results/q1/base_case/C/          central dispatch C: hourly.csv (dual prices), metrics.json
    Q2/Q2_2/kkt_member_builder.py     add_member_kkt(): one member's KKT system inside a Gurobi model
    results/q2/recorded/dp_bb_start.sol           the reported DP / DP+BB price vector (Gurobi solution file)
"""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path

Q3_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = Q3_DIR.parent


def _pick(env: str, *candidates: Path) -> Path:
    """Folder of a teammate's part: the environment variable ``env`` if set, else the first existing candidate."""
    if os.environ.get(env):
        return Path(os.environ[env]).resolve()
    return next((c for c in candidates if c.exists()), candidates[-1])


# Override the adjacent Assignment 2 folders with Q3_Q1_DIR / Q3_Q2_DIR.
Q1_DIR = _pick("Q3_Q1_DIR", REPO_ROOT / "Q1")
Q1_DATA_DIR = _pick("Q3_Q1_DATA_DIR", REPO_ROOT / "data")
Q1_C_DIR = _pick("Q3_Q1_C_DIR", REPO_ROOT / "results" / "q1" / "base_case" / "C")
Q2_DIR = _pick("Q3_Q2_DIR", REPO_ROOT / "Q2")


def describe() -> str:
    rel = lambda p: p.relative_to(REPO_ROOT) if p.is_relative_to(REPO_ROOT) else p
    return f"Q1: {rel(Q1_DIR)}   Q2: {rel(Q2_DIR)}"
Q3_DATA_DIR = REPO_ROOT / "data" / "q3"
Q2_DP_START = REPO_ROOT / "results" / "q2" / "recorded" / "dp_bb_start.sol"
Q1_SHARES = _pick("Q3_Q1_SHARES", REPO_ROOT / "results" / "q1" / "minimum" / "shares.json")   # kappa_i of model I
RESULTS_DIR = _pick("Q3_RESULTS_DIR", REPO_ROOT / "results" / "q3")
SCENARIO_DIR = RESULTS_DIR / "scenarios"
FIGURES_DIR = _pick("Q3_FIGURES_DIR", RESULTS_DIR / "figures")


def load_module(name: str, path: Path):
    """Import a module from an explicit file path under a unique name.

    The Q1 and Q2 folders both use generic module names (``main``, ``follower``); loading them by path avoids
    collisions with the repository-root ``main.py``.
    """
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
