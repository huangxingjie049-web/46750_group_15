# DTU 46750 · Assignment 2 · Group 15

The package contains the three energy-community studies, their inputs and the recorded results. Run commands from the folder containing `main.py` and `requirements.txt`. For a question-specific command list, see [Q1](Q1/README.md), [Q2](Q2/README.md) or [Q3](Q3/README.md).

## Install and run

Use Python 3.10 or newer. Full community and stochastic solves require a Gurobi licence that supports the model size. The reference Gurobi version is 13.0.3. [Gurobi academic licence setup](https://support.gurobi.com/hc/en-us/articles/13207658935185-How-do-I-retrieve-an-Academic-Named-User-license)

**Python virtual environment**

| Shell | Create | Activate |
| --- | --- | --- |
| Windows PowerShell | `py -3 -m venv .venv` | `.\.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `py -3 -m venv .venv` | `.venv\Scripts\activate.bat` |
| macOS/Linux Bash or Zsh | `python3 -m venv .venv` | `source .venv/bin/activate` |

If PowerShell blocks activation, use `.venv\Scripts\python.exe` in place of `python`. On macOS/Linux the direct interpreter path is `.venv/bin/python`.

**Anaconda or Miniconda**

On Windows use Anaconda Prompt. On macOS or Linux open a terminal with Conda available.

```sh
conda create -n dtu46750-a2 python=3.12 pip
conda activate dtu46750-a2
```

**In either environment**

```sh
python -m pip install -r requirements.txt
python main.py
```

`python main.py` runs the Q1–Q3 checks in order. Use `python main.py validate q1` or `python main.py validate q2` to stop earlier. For a quick review using recorded outputs, run Q1 with `python Q1/run_all.py --no-solve`, the Q2 figure command, or Q3 step 24 (`python Q3/experiments.py --only 24`, figures from the saved results without solving).

## Code, inputs and results

![Assignment 2 code and data flow](docs/code_structure.png)

| Code | Entry points and responsibilities |
| --- | --- |
| `Q1/` | `main.py` loads the common case and builds the R, I and C models. `base_case.py` solves and validates them. Separate scripts compute contract metrics, run sensitivities, perform settlement and redraw figures. |
| `Q2/` | `Q2_1/data_interface.py` adapts the Q1 case for the follower LP and KKT checks. `Q2_2/` contains the KKT builder, manager experiments and plots. `run_experiment.py` selects a case and saves its console output. |
| `Q3/` | `q3/` contains the scenario generator, member bridge, stochastic model, evaluator and figure code. It reads Q1's C benchmark and reuses Q2's KKT builder and recorded DP prices. `experiments.py` runs the numbered experiments. |
| `main.py` | Runs validation across the three questions in dependency order. |

| Location | Contents |
| --- | --- |
| `data/` | Shared d1 case: community and member assets, appliance parameters, bus prices and tariffs, and the DSO contract. |
| `data/q3/` | Preference uncertainty rules. `n5_vectors/` archives four November 2026 candidate price vectors (not used in the report). |
| `results/q1/` | Base dispatch and duals, R/I/C diagnostics, contract value, sensitivities, settlement and figures. |
| `results/q2/` | Outside-option JSONs, experiment logs, figures, feasible IR solutions when available, and the recorded DP price source in `recorded/`. |
| `results/q3/` | Generated scenarios, logs, solver results, evaluation tables and figures. `recorded/` archives the November 2026 run (formative assessment) and is not used in the report; its redraw command writes to `recorded_review/`. |

Q3 uses seed 1 for the in-sample scenarios, seed 1000 for 100 out-of-sample scenarios and seed 500 for 100 validation scenarios (step 22). The nested N study takes prefixes of the N=20 draw. Its N=1 draw differs from the deterministic benchmark, which fixes θ=1.

### When you change something

| Change | Update or rerun |
| --- | --- |
| Shared inputs or Q1 dispatch formulation | Rebuild Q1 and regenerate Q2 outside options. Rerun affected Q2 experiments and the Q3 scenarios and runs. |
| Q1 member fields or C CSV columns | Update the Q2 adapter and C comparison, and the Q3 bridge and price reader as needed. Run the validation chain. |
| Follower formulation or Q2 KKT builder | Check the Q2 follower LP and KKT system together. Update the separate Q3 fixed-price evaluator if member behavior changes, then rerun affected Q2/Q3 experiments. |
| Q2 manager settings or historical DP prices | Rerun the affected Q2 case. Change the recorded DP input only if the Q3 benchmark or fallback start should also change. |
| Q3 uncertainty rules or seeds | Regenerate Q3 scenarios, then rerun the affected solves and evaluations on consistent sets. |
| Figure styling | Redraw from the corresponding results. Q2's report plots use Q1's C CSV and recorded Q2 series. Refresh those series before plotting new Q2 runs. |

## Report experiments

### Q1 · Contract value and settlement

Run the base case before computing metrics or settlement, and compute the metrics before the sensitivity sweep. `python Q1/run_all.py` runs the complete sequence.

| Experiment | Command | Main output |
| --- | --- | --- |
| §§1.1–1.2 · R/I/C base case, validation, Tables 4–5 and Fig. 1 | `python Q1/base_case.py` | results/q1/base_case/ |
| §1.3 · Contract value metrics | `python Q1/contract_metrics.py` | results/q1/contract_metrics/contract_value_metrics.csv |
| §§1.4, 1.6 · Discount, cap and penalty sweeps, Table 6 and Figs. 2–3 | `python Q1/sensitivity.py` | results/q1/sensitivity/ |
| §1.5 · Settlement, budget balance and IR, Tables 7–8 | `python Q1/settlement_analysis.py` | results/q1/settlement/ |
| §1.2 · Standalone R/I/C dispatch diagnostic | `python Q1/main.py --variant all` | results/q1/minimum/ |
| §1.2 · Reference dispatch tie audit | `python Q1/audit_reference_ties.py` | results/q1/minimum/reference_tie_audit.json |
| Redraw Fig. 1 from saved dispatch | `python Q1/base_case.py --plots-only` | results/q1/base_case/ |
| Redraw Figs. 2–3 from saved sweep data | `python Q1/plot_results.py` | results/q1/sensitivity/ |

### Q2 · Uniform dynamic pricing

All commands write a log to `results/q2/logs/`. The C price check and feeder figure read `results/q1/base_case/C/`. Run `outside-options` before the manager experiments if the required R/I reference files are missing, and regenerate them after changing Q1 inputs. The supported capacity factors are 0.90, 1.00, 1.02, 1.04, 1.05 and 1.10. Manager runs use a 180-second time limit and a 2% MIP-gap target. IR relaxation uses a 300-second limit and prioritizes total IR slack before social cost. A time limit without an incumbent leaves feasibility unresolved. See [Q2](Q2/README.md) for the recorded numerical results.

| Experiment | Command | Main output |
| --- | --- | --- |
| §2.1 · Follower LP KKT validation | `python Q2/run_experiment.py follower-kkt` | Log `follower-kkt.log` |
| §2.1 · Independent stationarity check | `python Q2/run_experiment.py stationarity` | Log `stationarity.log` |
| §2.3 · C dual prices and response selection | `python Q2/run_experiment.py c-prices` | Log `c-prices.log` |
| §§2.4–2.5 · R/I outside options for all six cap factors | `python Q2/run_experiment.py outside-options` | Log `outside-options.log` + `results/q2/outside_options/` |
| §§2.2, 2.4 · DP at the base cap | `python Q2/run_experiment.py dp` | Log `dp.log` |
| §§2.4–2.5 · Budget balance at the base cap | `python Q2/run_experiment.py bb` | Log `bb.log` |
| §2.4 · Fixed transfers on the base-cap BB dispatch | `python Q2/run_experiment.py transfer` | Log `transfer.log` |
| §2.4 · Strict IR at the base cap | `python Q2/run_experiment.py strict-ir` | Log `strict-ir.log` |
| §2.5 · Strict IR at 110% capacity | `python Q2/run_experiment.py strict-ir-110` | Log `strict-ir-110.log` |
| §2.5 · BB at 90% capacity | `python Q2/run_experiment.py bb-090` | Log `bb-090.log` |
| §2.5 · BB at 102% capacity | `python -u Q2/Q2_2/run_manager_parameterized.py --mode BB --cap 1.02 > results/q2/logs/q2_bb_cap_1p02.log 2>&1` | Log `q2_bb_cap_1p02.log` |
| §2.5 · BB at 104% capacity | `python -u Q2/Q2_2/run_manager_parameterized.py --mode BB --cap 1.04 > results/q2/logs/q2_bb_cap_1p04.log 2>&1` | Log `q2_bb_cap_1p04.log` |
| §2.5 · BB at 105% capacity | `python -u Q2/Q2_2/run_manager_parameterized.py --mode BB --cap 1.05 > results/q2/logs/q2_bb_cap_1p05.log 2>&1` | Log `q2_bb_cap_1p05.log` |
| §2.5 · BB at 110% capacity | `python Q2/run_experiment.py bb-110` | Log `bb-110.log` |
| §2.5 · Strict IR at 102% capacity | `python -u Q2/Q2_2/run_manager_parameterized.py --mode STRICT_IR --cap 1.02 > results/q2/logs/q2_strict_ir_cap_1p02.log 2>&1` | Log `q2_strict_ir_cap_1p02.log` |
| §2.5 · Strict IR at 104% capacity | `python -u Q2/Q2_2/run_manager_parameterized.py --mode STRICT_IR --cap 1.04 > results/q2/logs/q2_strict_ir_cap_1p04.log 2>&1` | Log `q2_strict_ir_cap_1p04.log` |
| §2.5 · Strict IR at 105% capacity | `python -u Q2/Q2_2/run_manager_parameterized.py --mode STRICT_IR --cap 1.05 > results/q2/logs/q2_strict_ir_cap_1p05.log 2>&1` | Log `q2_strict_ir_cap_1p05.log` |
| §2.4 · Lexicographic IR relaxation | `python Q2/run_experiment.py ir-relaxation` | Log `ir-relaxation.log` + `results/q2/solutions/` if feasible |
| §§2.3, 2.5 · Redraw figures from the plotting script's input series | `python Q2/run_experiment.py figures` | Log `figures.log` + `results/q2/figures/` |
| Fixed-price accounting diagnostic | `python Q2/run_experiment.py accounting` | Log `accounting.log` |

### Q3 · Pricing under preference uncertainty

If the saved Q1 outputs are missing, run `python Q1/base_case.py`
to generate the C benchmark and `python Q1/main.py --variant all`
to generate `results/q1/minimum/shares.json` before running Q3. `python Q3/experiments.py` runs steps 01–24 in order and took around 9 hours on the reference 16-thread laptop. Use `--dry-run` to list the underlying commands. Use `--from N` to resume or `--only N` once the prerequisite outputs exist. Warm starts reuse the price vectors of earlier steps, so keep the order. Some runs stop at their time limits (ε = 0 in steps 13 and 23, steps 16–19, N = 20 in step 20); the report gives their objectives as upper bounds with the MILP gap. Step 22 needs steps 04, 07, 12 and 20; step 24 redraws figures from available saved results and refreshes the summary CSV without solving. Details are in [Q3/README.md](Q3/README.md).

| Experiment | Command | Main output |
| --- | --- | --- |
| 01 · §3.1 · Scenario sets and checks | `python Q3/experiments.py --only 1` | results/q3/scenarios/ and results/q3/scenario_checks.json |
| 02 · §3.1, Appendix · C and historical DP prices out of sample | `python Q3/experiments.py --only 2` | results/q3/E1_baseline_summary.csv and eval_*/ |
| 03 · §3.1 · Deterministic DP, cap only | `python Q3/experiments.py --only 3` | results/q3/sdp/SDP_E_expected_bb-none/ |
| 04 · §3.1 · Deterministic DP^BB | `python Q3/experiments.py --only 4` | results/q3/sdp/SDP_E_expected_bb-expectation/ |
| 05 · §3.2 · Risk-neutral N=5, cap only | `python Q3/experiments.py --only 5` | results/q3/sdp/SDP_E_in5_bb-none/ |
| 06 · §3.2 · Risk-neutral N=10, cap only | `python Q3/experiments.py --only 6` | results/q3/sdp/SDP_E_in10_bb-none/ |
| 07 · §3.2 · Risk-neutral N=5, BB in expectation | `python Q3/experiments.py --only 7` | results/q3/sdp/SDP_E_in5_bb-expectation/ |
| 08 · §3.3 · CVaR N=5 (α=0.9, w=0.5) | `python Q3/experiments.py --only 8` | results/q3/sdp/SDP_CVaR_a0.9_w0.5_in5_bb-expectation/ |
| 09 · §3.3, Appendix · CVaR weight sweep | `python Q3/experiments.py --only 9` | results/q3/sdp/SDP_CVaR_a0.9_w*_in5_*/ |
| 10 · §3.3, Appendix · CVaR confidence-level sweep | `python Q3/experiments.py --only 10` | results/q3/sdp/SDP_CVaR_a0.[468]_*/ |
| 11 · §3.3, Appendix · Budget chance constraint, ε=0.2, 0.4, 0.6, N=5 | `python Q3/experiments.py --only 11` | results/q3/sdp/SDP_CC_eps0.[246]_in5_*/ |
| 12 · §§3.2, 3.4 · Risk-neutral N=10, BB in expectation | `python Q3/experiments.py --only 12` | results/q3/sdp/SDP_E_in10_bb-expectation/ |
| 13 · §3.3 · Budget chance constraint, ε=0 and 0.3, N=10 | `python Q3/experiments.py --only 13` | results/q3/sdp/SDP_CC_eps0*_in10_*/ |
| 14 · §3.3 · CVaR N=10 | `python Q3/experiments.py --only 14` | results/q3/sdp/SDP_CVaR_a0.9_w0.5_in10_bb-expectation/ |
| 15 · §3.3 · Penalty 3 DKK/kWh, cap only | `python Q3/experiments.py --only 15` | results/q3/sdp/SDP_E_pen3_in5_bb-none/ |
| 16 · §3.3 · Penalty 3 DKK/kWh, BB in expectation | `python Q3/experiments.py --only 16` | results/q3/sdp/SDP_E_pen3_in5_bb-expectation/ |
| 17 · §3.3 · Penalty 3 DKK/kWh, CVaR | `python Q3/experiments.py --only 17` | results/q3/sdp/SDP_CVaR_a0.9_w0.5_pen3_in5_bb-expectation/ |
| 18 · §3.5 · IR in the model, deterministic (extra) | `python Q3/experiments.py --only 18` | results/q3/sdp/SDP_E_expected_bb-expectation_ir-exp/ |
| 19 · §3.5 · IR in the model, N=5 (extra) | `python Q3/experiments.py --only 19` | results/q3/sdp/SDP_E_in5_bb-expectation_ir-exp/ |
| 20 · §3.4 · Nested scenario-count study, N=1, 2, 5, 10, 20 | `python Q3/experiments.py --only 20` | results/q3/nstudy/summary.csv and nstudy/N*/ |
| 21 · Appendix · Summary of all solved runs | `python Q3/experiments.py --only 21` | results/q3/q3_summary.csv |
| 22 · §3.4 · Selection among near-optimal vectors on 100 validation scenarios (seed 500) | `python Q3/experiments.py --only 22` | results/q3/selection_in10_on_val100_seed500.csv |
| 23 · §3.3 · Budget chance constraint, ε=0, N=5 (after step 13) | `python Q3/experiments.py --only 23` | results/q3/sdp/SDP_CC_eps0_in5_bb-expectation/ |
| 24 · §§3.1–3.5 · Report figures and deviation table (no solve) | `python Q3/experiments.py --only 24` | results/q3/figures/ and results/q3/regret_by_deviation.csv |
| Deterministic evaluator validation at θ = 1 | `python Q3/run_q3.py validate` | results/q3/validation_theta1.json |
| One-scenario and identical-scenario SDP limits | `python Q3/run_q3.py sdp-validate` | results/q3/validation_sdp.json |
| Q3 regression tests | `python -m pytest Q3/tests/test_q3.py -q` | Console |
| Redraw figures from the November 2026 archive | `python Q3/experiments.py --recorded-figures` | results/q3/recorded_review/figures/ |

