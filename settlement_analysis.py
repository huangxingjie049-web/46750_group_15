"""Assignment 2, Question 1, step 6.

Run: python settlement_analysis.py
Reads the saved R, I and C base-case dispatch and duals from the model
used in Sections 1.1--1.4. Reconstructs costs, checks price and budget
identities, and generates the seven-paragraph Overleaf section.
Requires Python 3.10 or later and the standard library only.
"""

import argparse
import os
import csv
import json
import re
from math import isclose
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT
TOL = 2e-6
MODELS = ("R", "I", "C")
BENCHMARKS = ("R", "I")
COMPONENTS = (
    "purchase_DKK", "sale_revenue_DKK", "penalty_DKK",
    "pv_cost_DKK", "load_deviation_cost_DKK",
)


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def check_close(label, actual, expected):
    if not isclose(actual, expected, rel_tol=0.0, abs_tol=TOL):
        raise ValueError(f"{label}: calculated {actual:.9f}, expected {expected:.9f}")


def member_parameters(folder):
    """Use the input catalogue to identify assets and cost coefficients."""
    catalogue = read_json(folder / "appliance_params.json")
    community = read_json(folder / "params_community_base.json")
    loads = {row["load_id"]: row for row in catalogue["loads"]}
    pv_units = {row["DER_id"]: row for row in catalogue["DERs"]}
    batteries = {row["storage_id"] for row in catalogue["storages"]}
    members = {}
    for row in community["consumers"]:
        assets = row["list_appliances"]
        load = next(loads[key] for key in assets if key in loads)
        pv = next((pv_units[key] for key in assets if key in pv_units), None)
        category = ["Load"]
        if pv is not None:
            category.append("PV")
        if batteries.intersection(assets):
            category.append("battery")
        members[row["consumer_id"]] = (
            " + ".join(category),
            pv["marginal_cost_DKK_per_kWh"] if pv is not None else 0.0,
            load["linear_disutility_DKK_per_kWh"],
        )
    return members


def member_costs(base, members, tariffs, internal_price, prices, alpha):
    """Settle each model's own dispatch and retain its cost components."""
    costs = {}
    hourly_net = dict.fromkeys(internal_price, 0.0)
    member_hourly = []
    for model in MODELS:
        accounts = {i: dict.fromkeys(COMPONENTS, 0.0) for i in members}
        dispatch = read_csv(base / model / "members.csv")
        keys = {(row["member"], int(row["hour"])) for row in dispatch}
        expected = {(i, t) for i in members for t in internal_price}
        if keys != expected or len(keys) != len(dispatch):
            raise ValueError(f"{model}: incomplete or duplicate member-hour dispatch")
        for row in dispatch:
            i, t = row["member"], int(row["hour"])
            _, pv_rate, deviation_rate = members[i]
            account = accounts[i]
            physical_net = (float(row["L_kWh"]) - float(row["PV_kWh"])
                            + float(row["charge_kW"]) - float(row["discharge_kW"]))
            check_close(f"{model} physical net load {i}, hour {t}",
                        float(row["net_kWh"]), physical_net)
            account["pv_cost_DKK"] += pv_rate * float(row["PV_kWh"])
            deviation = float(row["d_plus_kWh"]) + float(row["d_minus_kWh"])
            account["load_deviation_cost_DKK"] += deviation_rate * deviation
            if model == "C":
                net = float(row["net_kWh"])
                hourly_net[t] += net
                buy_price = sell_price = internal_price[t]
                imports, exports = max(net, 0.0), max(-net, 0.0)
                member_hourly.append({
                    "member": i,
                    "hour": t,
                    "net_import_kWh": net,
                    "internal_price_DKK_per_kWh": internal_price[t],
                    "net_payment_DKK": internal_price[t] * net,
                })
            else:
                buy_price, sell_price = tariffs[model][t]
                imports = float(row["import_kWh"])
                exports = float(row["export_kWh"])
                check_close(f"{model} meter balance {i}, hour {t}",
                            imports - exports, float(row["net_kWh"]))
                if model == "I":
                    within = float(row["import_within_cap_kWh"])
                    excess = float(row["charged_exceedance_kWh"])
                    check_close(f"I import split {i}, hour {t}", within + excess, imports)
                    account["purchase_DKK"] += prices[t] * excess
                    account["penalty_DKK"] += alpha * excess
                    imports = within
            account["purchase_DKK"] += buy_price * imports
            account["sale_revenue_DKK"] += sell_price * exports

        for account in accounts.values():
            account["net_electricity_bill_DKK"] = (
                account["purchase_DKK"] - account["sale_revenue_DKK"]
                + account["penalty_DKK"]
            )
            account["total_cost_DKK"] = (
                account["net_electricity_bill_DKK"] + account["pv_cost_DKK"]
                + account["load_deviation_cost_DKK"]
            )
        costs[model] = accounts
    return costs, hourly_net, member_hourly


def manager_budget(dispatch, dual, internal_price, hourly_net, tariffs, prices, alpha):
    """Check the manager's hourly cash balance and capacity rent."""
    hourly = []
    for t, row in sorted(dispatch.items()):
        price = internal_price[t]
        within = float(row["import_within_cap_kWh"])
        excess = float(row["charged_exceedance_kWh"])
        exports = float(row["export_kWh"])
        cap = float(row["cap_kW"])
        chi = -dual[f"cap[{t}]"]
        buy_price, sell_price = tariffs["I"][t]
        if min(within, excess, exports, chi) < -TOL or within > cap + TOL:
            raise ValueError(f"Infeasible community trading or cap multiplier in hour {t}")
        if within + excess > TOL and exports > TOL:
            raise ValueError(f"Simultaneous community import and export in hour {t}")
        check_close(f"C total import, hour {t}", within + excess, float(row["import_kWh"]))
        check_close(f"C community balance, hour {t}", hourly_net[t], within + excess - exports)
        check_close(f"Physical community exceedance, hour {t}", excess,
                    max(within + excess - cap, 0.0))
        check_close(f"Cap complementarity, hour {t}", chi * (cap - within), 0.0)
        if price < sell_price - TOL or price > prices[t] + alpha + TOL:
            raise ValueError(f"Community price violates trading bounds in hour {t}")
        if within > TOL:
            check_close(f"Within-cap import price, hour {t}", price, buy_price + chi)
        if excess > TOL:
            check_close(f"Excess import price, hour {t}", price, prices[t] + alpha)
        if exports > TOL:
            check_close(f"Export price, hour {t}", price, sell_price)
        if within + excess <= TOL and exports <= TOL and price > buy_price + TOL:
            raise ValueError(f"No-trade community price exceeds the import price in hour {t}")

        internal = price * hourly_net[t]
        purchase = buy_price * within + prices[t] * excess
        sale = sell_price * exports
        penalty = alpha * excess
        external = purchase - sale + penalty
        surplus = internal - external
        rent = chi * cap  # One-hour intervals, as in the model.
        check_close(f"Manager surplus equals capacity rent, hour {t}", surplus, rent)
        hourly.append({
            "hour": t,
            "day_ahead_price_DKK_per_kWh": prices[t],
            "within_cap_import_price_DKK_per_kWh": buy_price,
            "export_price_DKK_per_kWh": sell_price,
            "excess_import_price_DKK_per_kWh": prices[t] + alpha,
            "internal_price_DKK_per_kWh": price,
            "capacity_dual_DKK_per_kW": chi,
            "cap_kW": cap,
            "import_within_cap_kWh": within,
            "exceedance_kWh": excess,
            "export_kWh": exports,
            "member_net_payments_DKK": internal,
            "external_purchase_DKK": purchase,
            "external_sale_revenue_DKK": sale,
            "exceedance_penalty_DKK": penalty,
            "external_net_cost_DKK": external,
            "manager_surplus_DKK": surplus,
            "capacity_rent_DKK": rent,
        })

    keys = (
        "member_net_payments_DKK", "external_purchase_DKK", "external_sale_revenue_DKK",
        "exceedance_penalty_DKK", "external_net_cost_DKK",
        "manager_surplus_DKK", "capacity_rent_DKK",
    )
    summary = {key: sum(row[key] for row in hourly) for key in keys}
    surplus = summary["manager_surplus_DKK"]
    summary["strictly_budget_balanced"] = abs(surplus) <= TOL
    summary["external_cost_covered"] = surplus >= -TOL
    return hourly, summary


def individual_rationality(members, costs):
    individual, by_type = [], {}
    for i, (category, _, deviation_rate) in members.items():
        row = {"member": i, "consumer_type": category, "load_deviation_rate_DKK_per_kWh": deviation_rate}
        for model in MODELS:
            row.update({f"{model}_{key}": value for key, value in costs[model][i].items()})
        for model in BENCHMARKS:
            gain = row[f"{model}_total_cost_DKK"] - row["C_total_cost_DKK"]
            row[f"gain_vs_{model}_DKK"] = gain
            row[f"IR_vs_{model}"] = gain >= -TOL
        row["best_alternative_cost_DKK"] = min(
            row[f"{model}_total_cost_DKK"] for model in BENCHMARKS
        )
        row["gain_vs_best_DKK"] = row["best_alternative_cost_DKK"] - row["C_total_cost_DKK"]
        row["IR_vs_best_alternative"] = row["gain_vs_best_DKK"] >= -TOL
        individual.append(row)
        by_type.setdefault(category, []).append(row)

    groups = [group_summary(category, rows) for category, rows in by_type.items()]
    return individual, groups


def group_summary(name, rows):
    """Summarise gains, IR tests and every term in the C-versus-I cost identity."""
    group = {"group": name, "member_count": len(rows)}
    for model in BENCHMARKS:
        group[f"IR_vs_{model}_count"] = sum(row[f"IR_vs_{model}"] for row in rows)
        group[f"mean_gain_vs_{model}_DKK"] = mean(row[f"gain_vs_{model}_DKK"] for row in rows)
    group["IR_vs_best_alternative_count"] = sum(row["IR_vs_best_alternative"] for row in rows)
    group["mean_gain_vs_best_DKK"] = mean(row["gain_vs_best_DKK"] for row in rows)
    group["net_bill_increase_C_minus_I_DKK"] = mean(
        row["C_net_electricity_bill_DKK"] - row["I_net_electricity_bill_DKK"] for row in rows
    )
    group["deviation_cost_saving_I_minus_C_DKK"] = mean(
        row["I_load_deviation_cost_DKK"] - row["C_load_deviation_cost_DKK"] for row in rows
    )
    group["pv_cost_saving_I_minus_C_DKK"] = mean(
        row["I_pv_cost_DKK"] - row["C_pv_cost_DKK"] for row in rows
    )
    group["sale_revenue_increase_C_minus_I_DKK"] = mean(
        row["C_sale_revenue_DKK"] - row["I_sale_revenue_DKK"] for row in rows
    )
    group["mean_absolute_load_deviation_C_kWh"] = mean(
        row["C_load_deviation_cost_DKK"] / row["load_deviation_rate_DKK_per_kWh"]
        for row in rows
    )
    reconstructed_gain = (-group["net_bill_increase_C_minus_I_DKK"]
                          + group["deviation_cost_saving_I_minus_C_DKK"]
                          + group["pv_cost_saving_I_minus_C_DKK"])
    check_close(f"Cost decomposition for {name}", reconstructed_gain, group["mean_gain_vs_I_DKK"])
    return group


def redistribution(individual, budget, objectives):
    """Compute minimum nonnegative rebates at the fixed central dispatch."""
    surplus = budget["manager_surplus_DKK"]
    records = []
    for row in individual:
        result = {"member": row["member"]}
        for benchmark in ("R", "I", "best"):
            result[f"minimum_rebate_vs_{benchmark}_DKK"] = max(0.0, -row[f"gain_vs_{benchmark}_DKK"])
        records.append(result)
    totals = {}
    for benchmark in ("R", "I", "best"):
        required = sum(row[f"minimum_rebate_vs_{benchmark}_DKK"] for row in records)
        totals[f"minimum_total_rebate_vs_{benchmark}_DKK"] = required
        totals[f"surplus_after_minimum_rebates_vs_{benchmark}_DKK"] = surplus - required
    totals["sum_best_alternative_cost_DKK"] = sum(row["best_alternative_cost_DKK"] for row in individual)
    totals["best_alternative_cost_minus_C_objective_DKK"] = (
        totals["sum_best_alternative_cost_DKK"] - objectives["C"]
    )
    totals["minimum_best_option_rebates_funded_by_rent"] = (
        totals["surplus_after_minimum_rebates_vs_best_DKK"] >= -TOL
    )
    return records, totals


def overleaf_section(asset_groups, slope_groups, budget, redistribution_summary, objectives, hourly):
    """Insert computed values into the seven-paragraph LaTeX template."""
    def ir_row(name, group):
        size = group["member_count"]
        return (f"{name} & {group['mean_gain_vs_R_DKK']:+.3f} & "
                f"{group['IR_vs_R_count']}/{size} & {group['mean_gain_vs_I_DKK']:+.3f} & "
                f"{group['IR_vs_I_count']}/{size} & "
                f"{group['IR_vs_best_alternative_count']}/{size} " + r"\\")

    asset_rows = "\n".join(
        ir_row("Load only" if group["group"] == "Load" else group["group"], group)
        for group in asset_groups
    )
    slope_rows = "\n".join(
        ir_row(f"$c^L={group['group']:.2f}$", group) for group in slope_groups
    )
    decomposition_rows = "\n".join(
        f"{group['group']:.2f} & {group['net_bill_increase_C_minus_I_DKK']:+.3f} & "
        f"{group['deviation_cost_saving_I_minus_C_DKK']:+.3f} & "
        f"{group['pv_cost_saving_I_minus_C_DKK']:+.3f} & "
        f"{group['mean_gain_vs_I_DKK']:+.3f} " + r"\\"
        for group in slope_groups
    )
    battery = next(group for group in asset_groups if group["group"] == "Load + battery")
    pv_battery = next(group for group in asset_groups if group["group"] == "Load + PV + battery")
    by_hour = {row["hour"]: row for row in hourly}
    values = {
        "ASSET_ROWS": asset_rows,
        "SLOPE_ROWS": slope_rows,
        "DECOMPOSITION_ROWS": decomposition_rows,
        "JC": f"{objectives['C']:.3f}",
        "JR": f"{objectives['R']:.3f}",
        "SAVING": f"{objectives['R'] - objectives['C']:.2f}",
        "RECEIPTS": f"{budget['member_net_payments_DKK']:.3f}",
        "EXTERNAL_COST": f"{budget['external_net_cost_DKK']:.3f}",
        "SURPLUS": f"{budget['manager_surplus_DKK']:.3f}",
        "MEMBER_COST_SUM_EXACT": f"{objectives['C'] + budget['manager_surplus_DKK']:.6f}",
        "SURPLUS_EXACT": f"{budget['manager_surplus_DKK']:.6f}",
        "JC_EXACT": f"{objectives['C']:.6f}",
        "REBATE_R": f"{redistribution_summary['minimum_total_rebate_vs_R_DKK']:.2f}",
        "REBATE_BEST": f"{redistribution_summary['minimum_total_rebate_vs_best_DKK']:.2f}",
        "BATTERY_BILL_INCREASE": f"{battery['net_bill_increase_C_minus_I_DKK']:.3f}",
        "BATTERY_DEVIATION_SAVING": f"{battery['deviation_cost_saving_I_minus_C_DKK']:.3f}",
        "BATTERY_TOTAL_INCREASE": f"{-battery['mean_gain_vs_I_DKK']:.3f}",
        "PV_BATTERY_SALES_INCREASE": f"{pv_battery['sale_revenue_increase_C_minus_I_DKK']:.2f}",
        "PV_BATTERY_GAIN": f"{pv_battery['mean_gain_vs_I_DKK']:.2f}",
        "PRICE_17": f"{by_hour[17]['internal_price_DKK_per_kWh']:.3f}",
        "IMPORT_PRICE_11": f"{by_hour[11]['within_cap_import_price_DKK_per_kWh']:.3f}",
        "CAP_MULTIPLIER_11": f"{by_hour[11]['capacity_dual_DKK_per_kW']:.3f}",
        "PRICE_11": f"{by_hour[11]['internal_price_DKK_per_kWh']:.3f}",
        "RENT_11": f"{by_hour[11]['capacity_rent_DKK']:.3f}",
        "POSITIVE_CAP_HOURS": str(budget["positive_capacity_multiplier_hours"]),
        "IR_R": str(budget["IR_vs_R_count"]),
        "IR_I": str(budget["IR_vs_I_count"]),
        "IR_BEST": str(budget["IR_vs_best_alternative_count"]),
    }
    section = (ROOT / "section_1_5_template.tex").read_text(encoding="utf-8")
    for key, value in values.items():
        section = section.replace("@@" + key + "@@", value)
    missing = re.findall(r"@@[A-Z_]+@@", section)
    if missing:
        raise ValueError(f"Unfilled LaTeX values: {missing}")
    if section.count(r"\paragraph{") != 7:
        raise ValueError("Section 1.5 must contain exactly seven paragraphs")
    return section


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, default=MODEL_DIR,
                        help="Q1 model directory containing data and results/base_case")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "settlement")
    args = parser.parse_args()
    inputs = args.model_dir / "data"
    base = args.model_dir / "results" / "base_case"

    bus = read_json(inputs / "bus_params.json")[0]
    contract = read_json(inputs / "dso_contract_params.json")
    alpha = contract["penalty_DKK_per_kWh"]
    discounted_import_tariff = (1 - contract["tariff_discount_ratio"]) * bus["import_tariff_DKK_per_kWh"]
    if alpha <= discounted_import_tariff:
        raise ValueError("The two-tier import LP requires alpha > (1-beta)*tau_imp for exact exceedance")
    members = member_parameters(inputs)
    prices = bus["energy_price_DKK_per_kWh"]
    fractions = {"R": 1.0, "I": 1.0 - contract["tariff_discount_ratio"]}
    tariffs = {
        model: [(p + fraction * bus["import_tariff_DKK_per_kWh"],
                 p - fraction * bus["export_tariff_DKK_per_kWh"]) for p in prices]
        for model, fraction in fractions.items()
    }
    dispatch = read_csv(base / "C" / "hourly.csv")
    community = {int(row["hour"]): row for row in dispatch}
    if set(community) != set(range(len(prices))) or len(community) != len(dispatch):
        raise ValueError("Incomplete or duplicate community hourly dispatch")
    dual_records = read_csv(base / "C" / "duals.csv")
    dual = {row["name"]: float(row["Pi"]) for row in dual_records}
    cap_rhs = {row["name"]: float(row["RHS"]) for row in dual_records}
    internal_price = {t: -dual[f"community_balance[{t}]"] for t in community}
    for t, price in internal_price.items():
        check_close(f"Internal price from (18c), hour {t}", price,
                    float(community[t]["internal_price_DKK_per_kWh"]))
        check_close(f"Capacity data and saved dual RHS, hour {t}", cap_rhs[f"cap[{t}]"],
                    contract["capacity_limit_kW"][t])
        check_close(f"Capacity data and saved dispatch, hour {t}", float(community[t]["cap_kW"]),
                    contract["capacity_limit_kW"][t])

    costs, hourly_net, member_hourly = member_costs(
        base, members, tariffs, internal_price, prices, alpha
    )
    hourly, budget = manager_budget(
        community, dual, internal_price, hourly_net, tariffs, prices, alpha
    )
    individual, groups = individual_rationality(members, costs)
    objectives = {row["variant"]: float(row["J_DKK"]) for row in read_csv(base / "comparison.csv")}
    saved_certificates = {}
    for model in MODELS:
        saved_certificates[model] = read_json(base / model / "validation.json")
        if max(saved_certificates[model].values()) > TOL:
            raise ValueError(f"Saved optimality certificate fails for {model}")
    check_close("Manager net external cost matches the community dispatch",
                budget["external_net_cost_DKK"], read_json(base / "C" / "metrics.json")["grid_cost_DKK"])
    for model in MODELS:
        total = sum(row["total_cost_DKK"] for row in costs[model].values())
        expected = objectives[model]
        if model == "C":
            expected += budget["manager_surplus_DKK"]
        check_close(f"{model} member costs reconcile to the objective", total, expected)
    check_close("Manager receipts equal total member bills",
                budget["member_net_payments_DKK"],
                sum(row["net_electricity_bill_DKK"] for row in costs["C"].values()))
    for model in BENCHMARKS:
        budget[f"IR_vs_{model}_count"] = sum(row[f"IR_vs_{model}"] for row in individual)
    budget["IR_vs_best_alternative_count"] = sum(row["IR_vs_best_alternative"] for row in individual)
    budget["positive_capacity_multiplier_hours"] = sum(
        row["capacity_dual_DKK_per_kW"] > TOL for row in hourly
    )
    budget["largest_hourly_rent_hour"] = max(hourly, key=lambda row: row["capacity_rent_DKK"])["hour"]
    budget["maximum_hourly_budget_rent_residual_DKK"] = max(
        abs(row["manager_surplus_DKK"] - row["capacity_rent_DKK"]) for row in hourly
    )
    slopes = sorted({rate for _, _, rate in members.values()})
    slope_groups = [
        group_summary(rate, [row for row in individual if row["load_deviation_rate_DKK_per_kWh"] == rate])
        for rate in slopes
    ]
    for row in individual:
        row["capacity_price_component_DKK"] = sum(
            -dual[f"cap[{record['hour']}]"] * record["net_import_kWh"]
            for record in member_hourly if record["member"] == row["member"]
        )
    rebate_rows, rebate_summary = redistribution(individual, budget, objectives)
    section = overleaf_section(groups, slope_groups, budget, rebate_summary, objectives, hourly)

    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "hourly_settlement.csv", hourly)
    write_csv(out / "member_hourly_settlement.csv", member_hourly)
    write_csv(out / "member_settlement.csv", individual)
    write_csv(out / "consumer_type_results.csv", groups)
    write_csv(out / "slope_class_results.csv", slope_groups)
    write_csv(out / "minimum_rebates.csv", rebate_rows)
    (out / "budget_summary.json").write_text(json.dumps(budget, indent=2) + "\n", encoding="utf-8")
    (out / "redistribution_summary.json").write_text(
        json.dumps(rebate_summary, indent=2) + "\n", encoding="utf-8"
    )
    validation = {
        "tolerance": TOL,
        "source_model_directory": os.path.relpath(args.model_dir.resolve(), ROOT),
        "source_objectives_DKK": objectives,
        "saved_solver_certificates": saved_certificates,
        "maximum_budget_rent_residual_DKK": budget["maximum_hourly_budget_rent_residual_DKK"],
        "member_cost_objective_residuals_DKK": {
            model: sum(row["total_cost_DKK"] for row in costs[model].values())
            - objectives[model] - (budget["manager_surplus_DKK"] if model == "C" else 0.0)
            for model in MODELS
        },
        "all_accounting_and_price_checks_passed": True,
    }
    (out / "validation_summary.json").write_text(json.dumps(validation, indent=2) + "\n", encoding="utf-8")
    (out / "q1_section_1_5.tex").write_text(section, encoding="utf-8")

    print(f"Manager surplus: {budget['manager_surplus_DKK']:.3f} DKK/day")
    for model in BENCHMARKS:
        print(f"Individual rationality vs {model}: {budget[f'IR_vs_{model}_count']}/{len(members)}")
    print(f"Individual rationality vs best: {budget['IR_vs_best_alternative_count']}/{len(members)}")
    print(f"Minimum rebates vs best: {rebate_summary['minimum_total_rebate_vs_best_DKK']:.3f} DKK/day")
    print(f"Results saved to {out.resolve()}")


if __name__ == "__main__":
    main()
