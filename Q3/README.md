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
│   │   ├── outside.py               outside options min(R, I) per member and scenario
│   │   ├── settlement.py            individual rationality and zero-sum fixed transfers
│   │   ├── figures.py               report figures from saved results
│   │   ├── prices.py                C and DP price vectors
│   │   └── paths.py
│   └── tests/test_q3.py
├── data/q3/
│   ├── preference_uncertainty_params.json
│   └── n5_vectors/             November 2026 archive (not used in the report)
└── results/q3/
    ├── scenarios/              generated scenario sets (part of the deliverable)
    ├── sdp/                    model runs and evaluations
    ├── nstudy/                 scenario-count study
    ├── figures/                report figures (PDF + PNG)
    ├── logs/                   one log per experiment
    ├── recorded/               November 2026 archive (not used in the report)
    ├── selection_in10_on_val100_seed500.csv   selection by validation (step 22)
    ├── regret_by_deviation.csv               Table tab:q3_deviation (step 24)
    └── q3_summary.csv          all models in one table
```

## Reproduce everything with one command

`Q3/experiments.py` runs the 24 numbered experiments in order (about 9 h on a 16-thread laptop with Gurobi 13; the time limits dominate), writes one log per step to `results/q3/logs/`, and stops at the first failing step. Run the commands from the repository root after the Q1 base case (`results/q1/base_case/C/` and `results/q1/minimum/shares.json`).

```powershell
python Q3/experiments.py --dry-run           # print the plan with the exact commands
python Q3/experiments.py                     # run the full suite
python Q3/experiments.py --from 12           # resume at step 12
python Q3/experiments.py --only 12           # run step 12 only
```

Warm starts: `--warm pool:in5` / `pool:in10` pools every price vector already saved for the in-sample sets (`results/q3/sdp/*_in5_bb-*`, `*_in10_bb-*` and `results/q3/nstudy/N*/`). Each candidate is clipped to the price bounds, duplicates are removed, the prices are fixed and the members' responses solved (phase 1); the best complete solution starts the full MILP (phase 2). Candidates that do not exist yet are skipped, so the order of the steps matters. A candidate that phase 1 declares infeasible under its tight tolerances (1e-9) is retried once with the default tolerances.

## Check the results without solving

All outputs of the 24 steps are saved in `results/q3/` (about 40 MB), so the report can be checked without rerunning the models. These commands only read the saved results and run in seconds without Gurobi:

```powershell
python Q3/run_q3.py summary      # rebuild results/q3/q3_summary.csv from every solve.json and evaluation
python Q3/run_q3.py figures      # redraw every report figure and results/q3/regret_by_deviation.csv
```

The price vector of each run is in `results/q3/sdp/<run>/prices.json`; its solver status, objective, bound and gap are in `solve.json`; its out-of-sample results are in `eval_oos/summary.csv`.

## Where each number of the report comes from

| Report (Section 3) | Content | Files (written by the steps below) |
|---|---|---|
| 3.1, Tables `tab:q3_baseline`, `tab:q3_members`, Figure `fig:q3_baseline` | DP and DP^BB out of sample, IR by member type | `results/q3/sdp/SDP_E_expected_bb-{none,expectation}/` (`eval_oos/`, `ir_oos_members.csv`), `results/q3/figures/q3_baseline_imports.pdf` |
| 3.2, Table `tab:q3_sdp`, Figures `fig:q3_prices`, `fig:q3_regret` | SDP^E, N = 5 and 10, cost components, IR | `results/q3/q3_summary.csv`, `results/q3/sdp/SDP_E_in{5,10}_bb-*/`, `results/q3/figures/q3_prices.pdf`, `q3_regret_ecdf.pdf` |
| 3.3, Table `tab:q3_risk` | CVaR, chance constraint on the daily budget, penalty 3 | `results/q3/q3_summary.csv`, `results/q3/sdp/SDP_{CVaR,CC}_*`, `SDP_E_pen3_*` |
| 3.4, Table `tab:q3_n`, Figure `fig:q3_n` | Nested N study, near-optimal N = 10 vectors | `results/q3/nstudy/summary.csv`, `results/q3/nstudy/N*/`, `results/q3/figures/q3_n_timing.pdf` |
| 3.4, selection by validation | Four candidates on an independent validation set (seed 500) | `results/q3/selection_in10_on_val100_seed500.csv`, `results/q3/scenarios/val100_seed500.json` |
| 3.5, Table `tab:q3_deviation`; IR in the model | Regret by demand deviation; extra IR experiment | `results/q3/regret_by_deviation.csv`; `results/q3/sdp/*_ir-exp/` |
| Appendix, `tab:q3_indifference`, `tab:q3_size`, `tab:q3_risk_sweep` | Selection rules, model size, all stochastic runs | `results/q3/sdp/<run>/eval_oos/metrics_{rule}.csv`, `results/q3/sdp/<run>/solve.json`, `results/q3/q3_summary.csv` |

`results/q3/recorded/` and `data/q3/n5_vectors/` archive the November 2026 run (formative assessment, price bounds [-15, 15]); they are superseded by the December results above and are not used in the report.

## Experiments — one command each (run from the repository root)

| # | Experiment (report section) | Command | Time |
|---|---|---|---|
| 01 | Scenario sets and checks (3.1) | `python Q3/experiments.py --only 1` | s |
| 02 | C and historical DP prices out of sample (3.1, appendix) | `python Q3/experiments.py --only 2` | ~2 min |
| 03 | Deterministic DP, cap only (3.1) | `python Q3/experiments.py --only 3` | ~2 min |
| 04 | Deterministic DP^BB (3.1) | `python Q3/experiments.py --only 4` | ~7 min |
| 05 | SDP^E, N = 5, cap only (3.2, warm start) | `python Q3/experiments.py --only 5` | ~4 min |
| 06 | SDP^E, N = 10, cap only (3.2) | `python Q3/experiments.py --only 6` | ~6 min |
| 07 | SDP^E, N = 5, BB in expectation (3.2) | `python Q3/experiments.py --only 7` | ~17 min |
| 08 | SDP^CVaR, α = 0.9, w = 0.5, N = 5 (3.3) | `python Q3/experiments.py --only 8` | ~20 min |
| 09 | SDP^CVaR sweep over w (3.3, appendix) | `python Q3/experiments.py --only 9` | ~55 min |
| 10 | SDP^CVaR sweep over α (3.3, appendix) | `python Q3/experiments.py --only 10` | ~40 min |
| 11 | Budget chance constraint, ε = 0.2, 0.4, 0.6, N = 5 (3.3) | `python Q3/experiments.py --only 11` | ~70 min |
| 12 | SDP^E, N = 10, BB in expectation (3.2, 3.4) | `python Q3/experiments.py --only 12` | ~17 min |
| 13 | Budget chance constraint, ε = 0 and 0.3, N = 10 (3.3) | `python Q3/experiments.py --only 13` | ~45 min |
| 14 | SDP^CVaR, N = 10 (3.3) | `python Q3/experiments.py --only 14` | ~5 min |
| 15 | Penalty 3 DKK/kWh, cap only (3.3) | `python Q3/experiments.py --only 15` | ~5 min |
| 16 | Penalty 3 DKK/kWh, BB in expectation (3.3) | `python Q3/experiments.py --only 16` | ~25 min |
| 17 | Penalty 3 DKK/kWh, SDP^CVaR (3.3) | `python Q3/experiments.py --only 17` | ~30 min |
| 18 | IR in expectation in the model, θ = 1 (3.5, extra) | `python Q3/experiments.py --only 18` | ~17 min |
| 19 | IR in expectation in the model, N = 5 (3.5, extra) | `python Q3/experiments.py --only 19` | ~50 min |
| 20 | Nested N study, N = 1, 2, 5, 10, 20 (3.4) | `python Q3/experiments.py --only 20` | ~50 min |
| 21 | Summary table of all runs | `python Q3/experiments.py --only 21` | s |
| 22 | Selection among near-optimal vectors on 100 validation scenarios, seed 500 (3.4) | `python Q3/experiments.py --only 22` | ~2 min |
| 23 | Budget chance constraint, ε = 0, N = 5 (3.3; after step 13) | `python Q3/experiments.py --only 23` | ~26 min |
| 24 | All report figures and the deviation table (3.1–3.5) | `python Q3/experiments.py --only 24` | s |
| – | Evaluator validation at θ = 1 (3.1) | `python Q3/run_q3.py validate` | s |
| – | SDP validation: DP = C, identical copies (3.1) | `python Q3/run_q3.py sdp-validate` | s |
| T | Tests | `python -m pytest Q3/tests -q` | ~15 s |

Some runs stop at their time limits: ε = 0 in steps 13 and 23, steps 16 and 17 (penalty 3), N = 20 in step 20, and the IR experiments 18–19. `solve.json` stores the status, objective, bound and gap; the report gives these objectives as upper bounds with the MILP gap (`tab:q3_risk_sweep`). `python Q3/run_q3.py <command> --help` lists the options (time limit, gap, threads, warm-start candidates and phase-1 time limit `--start-time-limit`, evaluation rules, `--ir`, `--ir-penalty`, `--penalty`, `--val-seed`).

Each `sdp` run writes to `results/q3/sdp/<run>/`: `solve.json` (configuration, status, objective, bound, gap, runtime, model size, phase-1 candidates, KKT residuals, meter checks), `prices.json`, `in_sample.csv`, `eval_<set>/` (in-sample re-evaluation with the optimistic rule), `eval_oos/` (100 out-of-sample scenarios, optimistic, independent and pessimistic rules) and `ir_oos.csv`, `ir_oos_members.csv` (individual rationality against min(R, I) per scenario, member by member, and zero-sum transfers).

Python packages are listed in the root `requirements.txt`. Evaluation and figures use `numpy`, `pandas`, `scipy` and `matplotlib` (HiGHS through SciPy). The pricing models require `gurobipy` with an academic licence that supports their model size.

## Pricing model

`Q3/q3/sdp.py` builds one Gurobi model per configuration: one shared price vector, N copies of the 16 KKT systems of Q2 (complementarity as SOS1 pairs, payments by strong duality), and per scenario the community balance, the cap with exceedance, and the meter logic of Q2 (SOS1 on import/export and on within-cap/excess import). Prices are bounded by 0 ≤ x_t ≤ max p_t + (1 − β) τ_imp + α (12.625 DKK/kWh; 5.625 at α = 3), as in Q2. Switches:

- `risk`: `neutral` (expected cost) or `cvar` (`(1 − w) E + w CVaR_α`, Rockafellar–Uryasev)
- `bb`: `expectation` (base, elastic residual penalised at 100 DKK/DKK, reported as `bb_residual`, zero in every run), `scenario` or `none` (cap only)
- `chance_on = budget` with `epsilon`: indicator constraints `y_s = 0 ⇒ budget_s ≥ 0`, Σ π_s y_s ≤ ε (no big-M)
- `ir`: `none` (base; IR measured out of sample) or `expectation` (extra experiment, penalised slack per member)

## Scenarios and seeds

Each member's reference profile is `rho_t ** theta`, `theta ~ Uniform[0.8, 1.2]` (scaled Beta, kappa = 2, mean 1), drawn independently per member and merged by aligned index; the daily minimum and the hourly bounds follow the profile; `cL` is fixed.

| Set | Size | Seed | Note |
|---|---|---|---|
| `in5`, `in10` | 5, 10 | 1 | `in5` = first 5 scenarios of `in10` |
| `in1`, `in2`, `in20` | 1, 2, 20 | 1 | N study; prefixes of the draw of 20 (`results/q3/nstudy/scenario_checks.json`) |
| `oos` | 100 | 1000 | Same set for every model (common random numbers) |
| `val100_seed500` | 100 | 500 | Independent validation set for the selection step 22 |
| `expected` | 1 | – | θ = 1, the deterministic baseline |

`results/q3/scenario_checks.json` records that θ is within bounds, the sample mean matches the set mean, each scenario's daily minimum equals its reference energy, the stored indices recover the independent draws and the probabilities sum to one.

## Evaluation of a price vector

For each scenario, the members respond to the fixed prices. The manager settles as in `Q2/Q2_2/manager_accounting.py`. Because the best response of a linear-disutility member is a set, three selection rules are reported:

- `optimistic` — the cheapest profile for the community among all members' optimal responses (LP, the solution concept of the bilevel models and the main metric)
- `independent` — each member solves alone (an arbitrary vertex, as in Section 2.3 of the report)
- `pessimistic` — the most expensive profile for the community (MILP, 48 binaries)

A member's cost in a joint selection may exceed its own optimum by at most `value_tol`. The default is 1e-6 DKK, relaxed to 1e-5 or 1e-4 when HiGHS declares the joint MILP infeasible for tolerance reasons. The value used is stored per scenario.

Metrics per scenario include community cost `J` and its components, `J_C` (central dispatch with perfect information on the same scenario), `regret = J - J_C`, exceedance (kWh), hours above the cap, peak import, penalty and manager budget surplus. Summaries include the mean, quantiles, upper-tail CVaR at 90%, and the share of scenarios with any exceedance.

## Model size

Every (member, scenario) pair adds one Q2 KKT system, so the size is linear in N and in the number of members: 26 + 8,016 N variables, 1 + 4,488 N constraints and 3,528 N SOS1 pairs (N = 10: 80,186 variables, 44,881 constraints, 35,280 SOS1 pairs). Without the budget-balance constraint (cap only) there are 2 variables and 1 constraint fewer. CVaR adds N + 1 continuous variables and N constraints; the budget chance constraint adds N binaries, N indicator constraints and one linear constraint.

## Validation

- The bridge reproduces the Q1 members exactly at θ = 1, and the Q1 outside options R and I (`tests/test_q3.py`).
- Central dispatch on the expected scenario and the optimistic response at the C dual prices both give `J = 372.162434 DKK`, equal to Q1 C (`validate`).
- SDP with N = 1, θ = 1 and cap only reproduces the C cost and is proven optimal; three identical copies give the same result (`sdp-validate`).
- The IR experiment at θ = 1 reproduces the relaxed IR solution of Q2 (382.638 DKK, total slack 11.043 DKK).
- After every solve, `solve.json` reports the largest complementarity product, strong-duality gap and member suboptimality against its own LP solved with HiGHS, simultaneous import/export (`max_simultaneous_kWh`) and the exceedance mismatch.
- `sdp-validate` reproduced the Q1 C objective of 372.162434 DKK
  in both the single-scenario case and the case with three identical
  scenario copies. The solver reported MIP gaps of 0.0000% and
  0.0900%, respectively, both within the configured 0.1% tolerance.
