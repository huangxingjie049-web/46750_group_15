
from pathlib import Path
import sys

# Project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
Q1_C_DIR = PROJECT_ROOT / "results" / "q1" / "base_case" / "C"
Q2_RESULTS_DIR = PROJECT_ROOT / "results" / "q2"
OUTSIDE_OPTIONS_DIR = Q2_RESULTS_DIR / "outside_options"

# Keep direct script execution compatible with the package-qualified import.
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from Q1.main import DATA_DIR, load_data


def load_q1_data():
    """Load the original 16-member community data."""
    return load_data(DATA_DIR)


def convert_member(q1_member):
    """
    Convert a Q1 member into the input format
    required by Q2 follower.py.
    """

    battery = None

    if q1_member.capacity > 0:
        battery = {
            "capacity": q1_member.capacity,
            "p_charge_max": q1_member.charge,
            "p_discharge_max": q1_member.discharge,
            "eta_charge": q1_member.rho_ch,
            "eta_discharge": q1_member.rho_dis,
            "initial_energy": q1_member.initial,
        }

    return {
        "reference": list(q1_member.ref),
        "load_min": list(q1_member.lower),
        "load_max": list(q1_member.upper),
        "pv_available": list(q1_member.pv),
        "min_daily_energy": q1_member.minimum,
        "pv_cost": q1_member.c,
        "disutility_rate": q1_member.cL,
        "battery": battery,
    }
