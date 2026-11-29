# Question 3 — Steering consumers whose response is uncertain

**DTU 46750 · Assignment 2 · Group 15**

`Q3/` sits at the repository root next to `Q1/` and `Q2/`. It reads the following code, inputs and outputs:

| Used from | What |
|---|---|
| `Q1/main.py` → `load_data` | The 16 members of the base case (d1) |
| `data/` | The supplied JSON inputs (identical to the starter package) |
| `results/q1/base_case/C/` | C dual prices (`hourly.csv`) and C cost (`metrics.json`) |
| `results/q2/recorded/dp_bb_start.sol` | The price vector reported for DP / DP+BB in Section 2 |
| `Q2/Q2_2/kkt_member_builder.py` | `add_member_kkt`: one member's KKT system (SOS1, strong-duality payment) |
| `Q2/Q2_1/data_interface.py` | `convert_member`: Q1 member → KKT builder input |

**Folder detection.** Q3 uses `Q1/` and `Q2/` by default. Override the code folders with `Q3_Q1_DIR` and `Q3_Q2_DIR`. Override the shared input folder or the Q1 C output folder with `Q3_Q1_DATA_DIR` or `Q3_Q1_C_DIR`.

Contract accounting follows the updated Q1. The discounted tariff applies to imports within the cap. Imports above the cap pay the day-ahead price plus the penalty `alpha` (in the models: `a_d` import + (alpha - (1-beta) tau_imp) excess).

## Layout

```text
Repository root
├── Q3/
│   ├── experiments.py          run the full suite or a selected experiment
│   ├── run_q3.py               individual experiment commands
│   ├── q3/
│   │   ├── scenario_generation.py   starter-package scenario generator
│   │   ├── scenarios.py             draw, check and save the scenario sets
│   │   ├── q1_bridge.py             scenario → Q1 member data (ref, E_min, hourly bounds)
│   │   ├── follower_lp.py           fixed-price best responses (HiGHS), selection and central dispatch
│   │   ├── evaluate.py              settlement, DSO metrics and regret
│   │   ├── sdp.py                   parametrized Gurobi model, warm starts and KKT residuals
│   │   ├── settlement.py            individual rationality and zero-sum fixed transfers
│   │   ├── figures.py               report figures from saved results
│   │   ├── prices.py                C and DP price vectors
│   │   └── paths.py
│   └── tests/test_q3.py
├── data/q3/
│   ├── preference_uncertainty_params.json
│   └── n5_vectors/
└── results/q3/
    ├── scenarios/              generated scenario sets (part of the deliverable)
    ├── sdp/                    model runs and evaluations
    ├── nstudy/                 scenario-count study
    ├── figures/                report figures (PDF + PNG)
    ├── logs/                   one log per experiment
    ├── recorded/               archived outputs used for the report
    └── q3_summary.csv          all models in one table
```

## Reproduce everything with one command

`Q3/experiments.py` runs the numbered experiments in order (about 9–10 h on a 16-thread laptop), writes one log per step to `results/q3/logs/`, and stops at the first failing step. Run the commands from the repository root. The full run uses the Q1 base-case outputs in `results/q1/base_case/C/`.

```powershell
python Q3/experiments.py --dry-run           # print the plan
python Q3/experiments.py                     # run the full suite
python Q3/experiments.py --from 12            # resume at step 12
python Q3/experiments.py --only 12            # run step 12 only
python Q3/experiments.py --recorded-figures   # redraw from archived outputs
```

Warm-start candidates that do not exist yet are skipped. The N = 5 and N = 10 models can use `--warm pool:in5` or `--warm pool:in10`. The pool includes existing price vectors in `results/q3/sdp/` and, for N = 5, the archived vectors in `data/q3/n5_vectors/`. The candidates are evaluated at fixed prices, and the best complete solution starts the MILP (pooled multi-start). `Q3/experiments.py --dry-run` prints the exact commands. When running a single step, make sure its prerequisite outputs are available.

`data/q3/n5_vectors/{A,B,C,D}.json` archives four N = 5 price vectors returned by different runs (12–14 Nov). A, B and C have the same in-sample cost in every scenario (370.626 DKK) but very different out-of-sample regret. D (370.385 DKK) is the best solution found. `python Q3/run_q3.py select --oos` evaluates them in sample, on the validation scenarios (the N = 10 set without the N = 5 set), and out of sample (Section 3.4).

## Where each number of the report comes from

| Report (Section 3) | Content | File (written by the commands below) |
|---|---|---|
| 3.1, Table `tab:q3_baseline`, Figure `fig:q3_baseline` | DP and DP^BB out of sample | `results/q3/sdp/SDP_E_expected_bb-{none,expectation}/`, `results/q3/figures/q3_baseline_imports.pdf` |
| 3.2, Table `tab:q3_sdp`, Figures `fig:q3_prices`, `fig:q3_regret` | SDP^E, N = 5 and 10 | `results/q3/q3_summary.csv`, `results/q3/figures/q3_prices.pdf`, `results/q3/figures/q3_regret_ecdf.pdf` |
| 3.3, Table `tab:q3_risk` (and appendix `tab:q3_risk_sweep`) | SDP^CVaR, SDP^CC, penalty 10 and 3 | `results/q3/q3_summary.csv`, `results/q3/sdp/<run>/` |
| 3.4, Figure `fig:q3_n` | Accuracy against performance over N | `results/q3/nstudy/summary.csv`, `results/q3/figures/q3_n_timing.pdf` |
| 3.4, Table `tab:q3_n5` | Near-optimal N = 5 vectors x^(1)–x^(4) in `data/q3/n5_vectors/{A,B,C,D}.json` | `results/q3/selection_in5_on_in10.csv` |
| 3.5, Table `tab:q3_deviation` | Regret grouped by the deviation of the daily reference energy | `results/q3/regret_by_deviation.csv` |
| Appendix, `tab:q3_indifference`, `tab:q3_size` | Selection rules, model size | `results/q3/sdp/<run>/eval_oos/metrics_{rule}.csv`, `results/q3/sdp/<run>/solve.json` |

`q3_n_study.pdf`, `q3_penalty.pdf` and `q3_prices_cap_only.pdf` are also produced in `results/q3/figures/`. The archived outputs from the final run (15 Nov, pooled multi-start, with the N study on 16 Nov) are under `results/q3/recorded/`. The archived-figure command writes to `results/q3/recorded_review/figures/`.

## Experiments — one command each (run from the repository root)

Later runs can use earlier price vectors as warm starts (`--warm`). Step 19 uses the DP^BB prices from step 04. Steps 20 and 21 use saved solve outputs. Times below are estimates from a 16-thread laptop with Gurobi 13.

| # | Experiment (report section) | Command | Time |
|---|---|---|---|
| E0 · 01 | Scenario sets and checks (3.1, 3.4) | `python Q3/experiments.py --only 1` | s |
| E0 | Evaluator validation at θ = 1 (3.1) | `python Q3/run_q3.py validate` | s |
| E0 | SDP validation: DP = C, identical copies (3.1) | `python Q3/run_q3.py sdp-validate` | s |
| E1 · 02 | Q1/Q2 price vectors out of sample (3.1, appendix) | `python Q3/experiments.py --only 2` | ~2 min |
| E2 · 03 | Deterministic baseline DP, cap only (3.1) | `python Q3/experiments.py --only 3` | ~1 min |
| E2 · 04 | Deterministic baseline DP^BB (3.1) | `python Q3/experiments.py --only 4` | ~15 min |
| E3 · 05 | SDP^E, N = 5, cap only (3.2, 3.4) | `python Q3/experiments.py --only 5` | ~5 min |
| E3 · 06 | SDP^E, N = 10, cap only (3.4) | `python Q3/experiments.py --only 6` | ~5 min |
| E3 · 07 | SDP^E, N = 5, BB in expectation (3.2) | `python Q3/experiments.py --only 7` | ~35 min |
| E4 · 08 | SDP^CVaR, α = 0.9, w = 0.5 (3.3) | `python Q3/experiments.py --only 8` | ~30 min |
| E4 · 09 | SDP^CVaR sweep over w at α = 0.9 (3.3, 3.4) | `python Q3/experiments.py --only 9` | ~50 min |
| E4 · 10 | SDP^CVaR sweep over α at w = 0.5 (3.4) | `python Q3/experiments.py --only 10` | ~40 min |
| E5 · 11 | SDP^CC sweep over ε, N = 5 (3.3, 3.4) | `python Q3/experiments.py --only 11` | ~50 min |
| E5 · 12 | SDP^CC sweep over ε, N = 10 (3.3, 3.4) | `python Q3/experiments.py --only 12` | ~2 h |
| E3 · 13 | SDP^E, N = 10, BB in expectation (3.2, 3.4) | `python Q3/experiments.py --only 13` | ~25 min |
| E4 · 14 | SDP^CVaR, N = 10 (3.4) | `python Q3/experiments.py --only 14` | ~25 min |
| E5 · 15 | Validation-based choice among the four archived N = 5 price vectors (3.4) | `python Q3/experiments.py --only 15` | ~1 min |
| E7 · 16 | Penalty α^DSO = 3 DKK/kWh, SDP^E, N = 5 (3.4) | `python Q3/experiments.py --only 16` | ~20 min |
| E7 · 17 | Penalty 3 DKK/kWh, SDP^CVaR, w = 0.5 | `python Q3/experiments.py --only 17` | ~20 min |
| E7 · 18 | Penalty 3 DKK/kWh, SDP^CC sweep over ε | `python Q3/experiments.py --only 18` | ~75 min |
| E7 | Re-evaluate SDP^CC runs with the cap-first tie-break of the optimistic rule | `python Q3/run_q3.py reeval --runs <run-folder-names>` | ~2 min per run |
| E8 · 19 | Nested N = 1, 2, 5, 10, 20 study with the same start, time limit and gap (3.4) | `python Q3/experiments.py --only 19` | ~1–2 h |
| E6 · 20 | Summary table of all models | `python Q3/experiments.py --only 20` | s |
| E6 · 21 | All report figures and regret grouped by demand deviation (3.5) | `python Q3/experiments.py --only 21` | s |
| T | Tests | `python -m pytest Q3/tests -q` | ~15 s |

`python Q3/run_q3.py <command> --help` lists the available options, including time limit, MIP gap, threads, warm-start candidates, evaluation rules and the budget-balance penalty. `python Q3/run_q3.py nstudy --dry-run` draws and checks the nested scenario sets without solving. With N = 5 equiprobable scenarios, CVaR at α ≥ 0.8 is the worst scenario and the chance constraint can only take ε ∈ {0, 0.2, 0.4, …}.

Each `sdp` run writes to `results/q3/sdp/<run>/`. Its outputs include `solve.json` (configuration, status, objective, bound, gap, runtime, model size, warm start and KKT residuals), `prices.json`, `in_sample.csv`, `eval_<set>/` (in-sample re-evaluation with the optimistic rule), `eval_oos/` (100 out-of-sample scenarios with the selected response rules), and `ir_oos.csv` (individual rationality in expectation and transfers).

Python packages are listed in the root `requirements.txt`. Evaluation and figures use `numpy`, `pandas`, `scipy` and `matplotlib` (HiGHS through SciPy). The pricing models require `gurobipy` with an academic licence that supports their model size.

## Pricing model and solution strategy

`Q3/q3/sdp.py` builds one Gurobi model per configuration. It contains one shared price vector, N copies of the 16 KKT systems of Q2, scenario-indexed community balance, cap and costs, and switches for risk (neutral / CVaR), cap (penalty / chance) and budget balance (expectation / scenario / none). Budget balance is elastic. The residual is penalised at 100 DKK/DKK, reported as `bb_residual`, and is 0 in every reported run.

The warm start works in two phases. First, the model fixes each candidate price vector and solves with tight tolerances. The KKT systems select the optimistic responses. Then the model frees the prices and passes the best complete phase-1 solution as a MIP start. Several candidates protect against poor incumbents. The first SDP^E run with N = 5 stopped at 371.14 DKK, and the CVaR run later exposed a feasible SDP^E solution with an expected cost of 370.63 DKK.

## Scenarios and seeds

In the base study, each member's reference profile is `rho_t ** theta`, where `theta ~ Uniform[0.8, 1.2]` (scaled Beta, kappa = 2, mean 1). Draws are independent per member and merged by aligned index. The daily minimum and the hourly bounds follow the profile. `cL` is fixed.

| Set | Size | Seed | Note |
|---|---|---|---|
| `in5` | 5 | 1 | First 5 scenarios of `in10` (nested and checked) |
| `in10` | 10 | 1 | |
| `oos` | 100 | 1000 | Same set for every model (common random numbers), disjoint from the in-sample sets |
| `expected` | 1 | – | θ = 1, the deterministic baseline |
| `in1`, `in2`, `in20` | 1, 2, 20 | 1 | N study only (`nstudy`). `in1`, `in2`, `in5` and `in10` are prefixes of `in20`, checked in `results/q3/nstudy/scenario_checks.json`. |

`results/q3/scenario_checks.json` records whether θ is within bounds, the sample mean matches the set mean, each scenario's daily minimum equals its reference energy, stored indices recover the independent draws, and probabilities sum to one.

## Evaluation of a price vector

For each scenario, the members respond to the fixed prices. The manager settles as in `Q2/Q2_2/manager_accounting.py`. Because the best response of a linear-disutility member is a set, three selection rules are reported:

- `optimistic` — the cheapest profile for the community among all members' optimal responses (LP, the solution concept of the bilevel models and the main metric)
- `independent` — each member solves alone (an arbitrary vertex, as in Section 2.3 of the report)
- `pessimistic` — the most expensive profile for the community (MILP, 48 binaries)

A member's cost in a joint selection may exceed its own optimum by at most `value_tol`. The default is 1e-6 DKK, relaxed to 1e-5 or 1e-4 when HiGHS declares the joint MILP infeasible for tolerance reasons. The value used is stored per scenario.

Metrics per scenario include community cost `J` and its components, `J_C` (central dispatch with perfect information on the same scenario), `regret = J - J_C`, exceedance (kWh), hours above the cap, peak import, penalty and manager budget surplus. Summaries include the mean, quantiles, upper-tail CVaR at 90%, and the share of scenarios with any exceedance.

## Model size

Every (member, scenario) pair adds one Q2 KKT system, so model size is linear in N and in the number of members.

| N | Variables | Constraints | SOS1 pairs |
|---|---|---|---|
| 1 | 8,016 | 4,488 | 3,480 |
| 5 | 39,984 | 22,440 | 17,400 |
| 10 | 79,944 | 44,880 | 34,800 |

Budget balance adds one constraint and two residual variables. CVaR adds N + 1 continuous variables and N constraints. The chance constraint adds N binaries and 24 N + 1 constraints.

## Validation

- The bridge reproduces the Q1 members exactly at θ = 1.
- Central dispatch on the expected scenario gives `J = 372.162434 DKK`, equal to Q1 C.
- The optimistic response at the C dual prices gives `J = 372.162434 DKK`, equal to Q1 C.
- SDP with N = 1, θ = 1, and cap only (`sdp-validate`) reproduces the C cost and is proven optimal. Three identical copies give the same result.
- After every solve, `solve.json` reports the largest complementarity product, the largest strong-duality gap and the largest suboptimality of any (member, scenario) against its own LP solved independently with HiGHS.
- The prices are re-evaluated on the in-sample set with the optimistic rule. The re-evaluated value can only be lower than or equal to the model's value, as printed after each solve.
- IR at the reported DP prices with θ = 1 gives 7 members worse off than R, compensation of 80.277 DKK and gains of 104.944 DKK (= Q2, Section 2.4).