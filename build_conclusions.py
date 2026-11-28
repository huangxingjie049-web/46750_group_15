"""Verify the saved Q1 experiments and generate the six-paragraph Section 1.6.

Run with Python 3.10 or later: python build_conclusions.py
All inputs are the existing results in 001, 003 and 004.
"""

import csv
import json
import math
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BASE = ROOT / "results" / "base_case"
SENSITIVITY = ROOT / "results" / "sensitivity"
SETTLEMENT = ROOT / "results" / "settlement"
TOL = 2e-6


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def check_close(name, actual, expected):
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=TOL):
        raise ValueError(f"{name}: {actual} differs from {expected}")


def main():
    comparison = {row["variant"]: row for row in read_csv(BASE / "comparison.csv")}
    thresholds = read_json(SENSITIVITY / "thresholds.json")
    sweep = read_csv(SENSITIVITY / "all_evaluations.csv")
    budget = read_json(SETTLEMENT / "budget_summary.json")
    rebates = read_json(SETTLEMENT / "redistribution_summary.json")
    members = read_csv(SETTLEMENT / "member_settlement.csv")
    assets = {row["group"]: row for row in read_csv(SETTLEMENT / "consumer_type_results.csv")}
    slopes = {float(row["group"]): row for row in read_csv(SETTLEMENT / "slope_class_results.csv")}

    objectives = {model: float(row["J_DKK"]) for model, row in comparison.items()}
    cap = {int(row["hour"]): float(row["cap_kW"]) for row in read_csv(BASE / "C" / "hourly.csv")}
    physical = {}
    for model in ("R", "I", "C"):
        net = dict.fromkeys(cap, 0.0)
        for row in read_csv(BASE / model / "members.csv"):
            net[int(row["hour"])] += float(row["net_kWh"])
        imports = {hour: max(value, 0.0) for hour, value in net.items()}
        physical[model] = {
            "peak": max(imports.values()),
            "exceedance": sum(max(imports[hour] - cap[hour], 0.0) for hour in cap),
        }
        # These base-case figures also match the metrics in the preceding sections.
        check_close(f"{model} peak", physical[model]["peak"], float(comparison[model]["peak_import_kW"]))
        check_close(f"{model} exceedance", physical[model]["exceedance"],
                    float(comparison[model]["feeder_exceedance_kWh"]))
        total_member_cost = sum(float(row[f"{model}_total_cost_DKK"]) for row in members)
        expected = objectives[model] + (budget["manager_surplus_DKK"] if model == "C" else 0.0)
        check_close(f"{model} member costs", total_member_cost, expected)

    revenues = {
        model: float(row["tariff_cost_DKK"]) + float(row["penalty_DKK"])
        for model, row in comparison.items()
    }
    relief_cost = {
        model: (revenues["R"] - revenues[model])
        / (physical["R"]["exceedance"] - physical[model]["exceedance"])
        for model in ("I", "C")
    }
    signing = {
        (row["parameter"], row["model"]): row["value"]
        for row in thresholds if row["kind"] == "signing"
    }
    alpha_critical = next(row["value"] for row in thresholds
                          if row["model"] == "C" and row["kind"] == "minimum_exceedance_plateau")
    alpha_45 = next(row for row in sweep if row["parameter"] == "alpha"
                    and row["model"] == "C" and abs(float(row["value"]) - 4.5) < 1e-9)
    check_close("C at penalty 4.5, exceedance", float(alpha_45["V"]), 0.0)
    check_close("C at penalty 4.5, cost", float(alpha_45["J"]), objectives["C"])
    for field in ("V", "peak", "H"):
        values = [float(row[field]) for row in sweep if row["parameter"] == "beta" and row["model"] == "C"]
        check_close(f"C discount-sweep invariance, {field}", max(values), min(values))
    if any(float(row["pooling_gain"]) < -TOL for row in sweep if row["pooling_gain"]):
        raise ValueError("A saved experiment has C costing more than I")
    for benchmark in ("R", "best"):
        minimum = sum(max(0.0, -float(row[f"gain_vs_{benchmark}_DKK"])) for row in members)
        check_close(f"Minimum rebates vs {benchmark}", minimum,
                    rebates[f"minimum_total_rebate_vs_{benchmark}_DKK"])
        if minimum > budget["manager_surplus_DKK"] + TOL:
            raise ValueError(f"Capacity rent cannot fund minimum rebates against {benchmark}")

    values = {
        "PEAK_R": f"{physical['R']['peak']:.2f}",
        "PEAK_I": f"{physical['I']['peak']:.2f}",
        "PEAK_C": f"{physical['C']['peak']:.2f}",
        "V_R": f"{physical['R']['exceedance']:.2f}",
        "V_I": f"{physical['I']['exceedance']:.2f}",
        "SAVE_R": f"{objectives['R'] - objectives['C']:.2f}",
        "SAVE_I": f"{objectives['I'] - objectives['C']:.2f}",
        "F_C": f"{math.ceil(signing['f', 'C'] * 1000) / 1000:.3f}",
        "F_I": f"{math.ceil(signing['f', 'I'] * 1000) / 1000:.3f}",
        "BETA_CRIT": f"{100 * signing['beta', 'C']:.2f}",
        "CAP_CRIT": f"{cap[0] * signing['f', 'C'] / 1.3:.2f}",
        "ALPHA_CRIT": f"{alpha_critical:.2f}",
        "RENT": f"{budget['manager_surplus_DKK']:.3f}",
        "REBATE_R": f"{rebates['minimum_total_rebate_vs_R_DKK']:.2f}",
        "REBATE_BEST": f"{rebates['minimum_total_rebate_vs_best_DKK']:.2f}",
        "REVENUE_R": f"{revenues['R']:.2f}",
        "REVENUE_I": f"{revenues['I']:.2f}",
        "REVENUE_C": f"{revenues['C']:.2f}",
        "PENALTY_I": f"{float(comparison['I']['penalty_DKK']):.2f}",
        "RELIEF_I": f"{relief_cost['I']:.2f}",
        "RELIEF_C": f"{relief_cost['C']:.2f}",
        "BATTERY_R": f"{float(assets['Load + battery']['mean_gain_vs_R_DKK']):.2f}",
        "BATTERY_I": f"{float(assets['Load + battery']['mean_gain_vs_I_DKK']):.3f}",
        "LOAD_R": f"{float(assets['Load']['mean_gain_vs_R_DKK']):.2f}",
        "HIGH_SLOPE_I": f"{float(slopes[2.0]['mean_gain_vs_I_DKK']):.2f}",
    }
    section = (ROOT / "section_1_6_template.tex").read_text(encoding="utf-8")
    for name, value in values.items():
        section = section.replace("@@" + name + "@@", value)
    if "@@" in section or section.count(r"\paragraph{") != 5:
        raise ValueError("The section must contain an opening paragraph and five labelled paragraphs")
    output = ROOT / "results" / "conclusions"
    output.mkdir(parents=True, exist_ok=True)
    (output / "q1_section_1_6.tex").write_text(section, encoding="utf-8")
    summary = {
        "source_objectives_DKK": objectives,
        "common_physical_feeder_metrics": physical,
        "DSO_revenue_DKK": revenues,
        "DSO_revenue_forgone_per_kWh": relief_cost,
        "verified_penalty_4_5_C_cost_DKK": float(alpha_45["J"]),
        "thresholds": thresholds,
        "conservative_capacity_threshold_rounding": "upward to three decimals",
        "numeric_replacements": values,
        "word_count_approximate": len(re.findall(r"\b[A-Za-z]+\b", section)),
        "all_checks_passed": True,
    }
    (output / "verification_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Saved {output / 'q1_section_1_6.tex'}")
    print(f"All checks passed. DSO relief costs I/C: {relief_cost['I']:.3f}/{relief_cost['C']:.3f} DKK/kWh")


if __name__ == "__main__":
    main()
