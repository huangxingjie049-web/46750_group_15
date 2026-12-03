"""Outside options of the members for individual rationality (Questions 1-3 use the same benchmark).

Member i compares the community with the better of its two outside options, model R (no contract) and model I
(individual contract), evaluated with ITS OWN preferences of the day (Request 1 of the second formative feedback:
only the manager is uncertain, every member knows its own day):

    O_i(s) = min( R_i(s), I_i(s) )                                                        DKK

    R_i(s)  member alone, full tariffs, own meter            (follower_lp.reference_cost, Q1 eq. 12)
    I_i(s)  member alone under an individual contract        (follower_lp.individual_cost, Q1 eq. 16)
            with the cap kappa_i * Pbar_t, discounted tariff within the cap, p_t + alpha above it.

The cap shares kappa_i are a term of the individual contracts and are FIXED at their base-case values (Q1 eqs. 13-14,
results/q1/minimum/shares.json), as the community cap Pbar_t is fixed in every scenario: the contract terms are set
before the day; only the members' preferences vary with the scenario. (Variant: kappa_i recomputed from the R
dispatch of each scenario; see ``scenario_shares``.)

At theta = 1 the values reproduce the member costs of Q1 (results/q1/base_case/member_costs.csv) and the outside
options of Q2 (results/q2/outside_options/outside_costs_RI_cap_1p00.json); see tests/test_q3.py.
"""
from __future__ import annotations

import json

import numpy as np

from .follower_lp import LP, T, _add, add_member, individual_cost, reference_cost
from .paths import Q1_SHARES


def base_shares() -> dict[str, float]:
    """kappa_i of the base case, as recorded by Q1 (``Q1/main.py: net_import_shares`` of the R dispatch)."""
    shares = json.loads(Q1_SHARES.read_text(encoding="utf-8"))
    assert abs(sum(shares.values()) - 1.0) < 1e-9, "cap shares must sum to one"
    return {k: float(v) for k, v in shares.items()}


def _reference_net(m, p, tau_imp: float, tau_exp: float) -> float:
    """Daily net import of a member in its R dispatch (kWh), for the scenario-share variant."""
    lp = LP()
    blk = add_member(lp, m)
    imp = lp.var(T); exp = lp.var(T)
    cost = dict(blk.physical)
    for t in range(T):
        row = {int(imp[t]): -1.0, int(exp[t]): 1.0}
        for j, v in blk.q[t].items():
            _add(row, j, v)
        lp.row(row, lo=0.0, hi=0.0)
        _add(cost, int(imp[t]), p[t] + tau_imp); _add(cost, int(exp[t]), -(p[t] - tau_exp))
    lp.add_cost(cost)
    x = lp.solve()
    return float(x[imp].sum() - x[exp].sum())


def scenario_shares(data) -> dict[str, float]:
    """Variant: kappa_i recomputed from the R dispatch of one scenario (Q1 eqs. 13-14 applied to that day)."""
    net = {m.id: max(0.0, _reference_net(m, data.prices, data.tau_imp, data.tau_exp)) for m in data.members}
    den = sum(net.values())
    return {i: v / den for i, v in net.items()}


def outside_options(data, terms: dict, shares: dict[str, float] | None = None) -> dict[str, dict]:
    """{member: {"R", "I", "best"}} in DKK for one scenario (Q1 namespace) and one contract (evaluate.contract_terms)."""
    shares = base_shares() if shares is None else shares
    cap = np.asarray(terms["cap"], dtype=float)
    out = {}
    for m in data.members:
        r = reference_cost(m, data.prices, data.tau_imp, data.tau_exp)
        i = individual_cost(m, data.prices, shares[m.id] * cap, data.tau_imp, data.tau_exp,
                            terms["beta"], terms["alpha"])
        out[m.id] = {"R": r, "I": i, "best": min(r, i)}
    return out
