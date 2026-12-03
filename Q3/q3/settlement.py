"""Individual rationality under uncertainty, member by member (out-of-sample metric (i) of Question 3).

For a price vector x and a scenario set, with the optimistic selection rule:

    V_i(s)   member i's private cost under x in scenario s (PV cost + disutility + payments), DKK
    O_i(s)   its best outside option min(R_i(s), I_i(s)) in the same scenario (q3/outside.py), DKK

Reported per member:
    margin          = E_s[O_i(s)] - E_s[V_i(s)]         >= 0: individually rational IN EXPECTATION (the model's
                                                         requirement, Section 3.2)
    share_violated  = share of scenarios with V_i(s) > O_i(s)       how OFTEN IR fails on a given day
    mean_shortfall  = E_s[ (V_i(s) - O_i(s))+ ],  max_shortfall     by HOW MUCH it fails
    margin_R, share_worse_R                              the same against R alone (sensitivity: what the individual
                                                         contracts change)
    transfer        zero-sum fixed transfers that would cover the expected shortfalls (paid by the members with a
                    positive margin, in proportion to it, as in Q2 eq. 52). A RECOMMENDATION reported after the
                    uniform-price study; transfers are not part of the pricing model.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .evaluate import contract_terms, evaluate
from .outside import outside_options

TOL = 1e-6   # DKK


def ir_report(prices, datasets: list, rule: str = "optimistic", contract_kw: dict | None = None,
              shares: dict | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(per-member summary, per-(scenario, member) table) of individual rationality; see the module docstring."""
    kw = dict(contract_kw or {})
    kw.pop("tie_alpha", None)
    _, _, members = evaluate(prices, datasets, rule=rule, contract_kw=contract_kw)
    rows = []
    for d in datasets:
        for i, o in outside_options(d, contract_terms(d, **kw), shares).items():
            rows.append({"scenario": d.scenario_id, "member": i, **o})
    df = members.merge(pd.DataFrame(rows), on=["scenario", "member"])
    df["shortfall"] = np.clip(df.private_cost - df.best, 0.0, None)
    g = df.groupby("member", sort=False)
    out = g.agg(E_V=("private_cost", "mean"), E_R=("R", "mean"), E_I=("I", "mean"), E_O=("best", "mean"),
                mean_shortfall=("shortfall", "mean"), max_shortfall=("shortfall", "max"))
    out["share_violated"] = (df.shortfall > TOL).groupby(df.member, sort=False).mean()
    out["share_I_better"] = (df.I < df.R - TOL).groupby(df.member, sort=False).mean()
    out["margin"] = out.E_O - out.E_V
    out["margin_R"] = out.E_R - out.E_V
    out["share_worse_R"] = ((df.private_cost - df.R) > TOL).groupby(df.member, sort=False).mean()
    deficit = float(np.clip(-out.margin, 0, None).sum())
    gains = float(np.clip(out.margin, 0, None).sum())
    if gains + 1e-9 >= deficit:
        out["transfer"] = np.where(out.margin < 0, out.margin, deficit * np.clip(out.margin, 0, None) / max(gains, 1e-12))
    else:
        out["transfer"] = np.nan
    out["margin_after_transfer"] = out.margin - out.transfer
    out = out.reset_index()
    out.attrs.update(deficit=deficit, gains=gains, feasible=bool(gains + 1e-9 >= deficit),
                     members_violated_in_expectation=int((out.margin < -TOL).sum()),
                     members_violated_any_day=int((out.share_violated > 0).sum()),
                     member_days_violated=float((df.shortfall > TOL).mean()))
    return out, df


def ir_in_expectation(prices, datasets: list, rule: str = "optimistic", contract_kw: dict | None = None,
                      shares: dict | None = None) -> pd.DataFrame:
    """Per-member summary of ``ir_report`` (kept for the callers of the first version)."""
    return ir_report(prices, datasets, rule, contract_kw, shares)[0]
