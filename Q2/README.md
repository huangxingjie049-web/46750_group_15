# Q2 · Uniform dynamic pricing

The tables below list the solutions used in the report. Some logs under
`results/q2/recorded/logs/` are later reruns and report different feasible
solutions. The report's IR relaxation solution is saved separately in
`results/q2/recorded/ir_relax_RI_Q1new_report.sol`.

Run from the project root. See the [main README](../README.md) for setup and prerequisites. Q2 experiment logs are stored in `results/q2/logs/`. The C-price check and feeder comparison use the Q1 C outputs in `results/q1/base_case/C/`. Run `outside-options` before the manager experiments if the required R/I reference files are missing.

| Experiment | Command | Main output |
| --- | --- | --- |
| §2.1 · Follower LP KKT validation | `python Q2/run_experiment.py follower-kkt` | Log `follower-kkt.log` |
| §2.1 · Independent stationarity check | `python Q2/run_experiment.py stationarity` | Log `stationarity.log` |
| §2.3 · C dual prices and response selection, Table 10 and Fig. 4 | `python Q2/run_experiment.py c-prices` | Log `c-prices.log` |
| §§2.4–2.5 · R/I outside options for all six cap factors | `python Q2/run_experiment.py outside-options` | Log `outside-options.log` + `results/q2/outside_options/` |
| §§2.2, 2.4 · DP, Tables 9 and 11 | `python Q2/run_experiment.py dp` | Log `dp.log` |
| §§2.4–2.5 · Budget balance (BB) at the base cap, Tables 11–13 | `python Q2/run_experiment.py bb` | Log `bb.log` |
| §2.4 · Fixed transfers on the BB dispatch, Table 11 | `python Q2/run_experiment.py transfer` | Log `transfer.log` |
| §2.4 · Strict IR at the base cap, Table 11 | `python Q2/run_experiment.py strict-ir` | Log `strict-ir.log` |
| §2.5 · Strict IR at 110% capacity, Table 13 | `python Q2/run_experiment.py strict-ir-110` | Log `strict-ir-110.log` |
| §2.5 · BB at 90% capacity, Table 13 | `python Q2/run_experiment.py bb-090` | Log `bb-090.log` |
| §2.5 · BB at 102% capacity, Table 13 | `python -u Q2/Q2_2/run_manager_parameterized.py --mode BB --cap 1.02 > results/q2/logs/q2_bb_cap_1p02.log 2>&1` | Log `q2_bb_cap_1p02.log` |
| §2.5 · BB at 104% capacity, Table 13 | `python -u Q2/Q2_2/run_manager_parameterized.py --mode BB --cap 1.04 > results/q2/logs/q2_bb_cap_1p04.log 2>&1` | Log `q2_bb_cap_1p04.log` |
| §2.5 · BB at 105% capacity, Table 13 | `python -u Q2/Q2_2/run_manager_parameterized.py --mode BB --cap 1.05 > results/q2/logs/q2_bb_cap_1p05.log 2>&1` | Log `q2_bb_cap_1p05.log` |
| §2.5 · BB at 110% capacity, Table 13 | `python Q2/run_experiment.py bb-110` | Log `bb-110.log` |
| §2.5 · Strict IR at 102% capacity, Table 13 | `python -u Q2/Q2_2/run_manager_parameterized.py --mode STRICT_IR --cap 1.02 > results/q2/logs/q2_strict_ir_cap_1p02.log 2>&1` | Log `q2_strict_ir_cap_1p02.log` |
| §2.5 · Strict IR at 104% capacity, Table 13 | `python -u Q2/Q2_2/run_manager_parameterized.py --mode STRICT_IR --cap 1.04 > results/q2/logs/q2_strict_ir_cap_1p04.log 2>&1` | Log `q2_strict_ir_cap_1p04.log` |
| §2.5 · Strict IR at 105% capacity, Table 13 | `python -u Q2/Q2_2/run_manager_parameterized.py --mode STRICT_IR --cap 1.05 > results/q2/logs/q2_strict_ir_cap_1p05.log 2>&1` | Log `q2_strict_ir_cap_1p05.log` |
| §2.4 · Lexicographic IR relaxation, Tables 11–12 | `python Q2/run_experiment.py ir-relaxation` | Log `ir-relaxation.log` + `results/q2/solutions/` if feasible |
| §§2.3, 2.5 · Redraw Figs. 4–6 from the saved Q1 C dispatch and reported Q2 series | `python Q2/run_experiment.py figures` | Log `figures.log` + `results/q2/figures/` |
| Fixed-price accounting diagnostic | `python Q2/run_experiment.py accounting` | Log `accounting.log` |


-------------------------

## Recorded numerical results

The following results are taken from the recorded Q2 numerical experiments used in the report. The manager costs are the costs of the feasible solutions found during the corresponding runs. A non-zero MIP gap leaves a gap between the feasible objective and the solver's bound.

### 1. Base-case benchmarks

The base-case contract uses an import capacity of 9.39 kW, a grid tariff discount of 75% and a capacity exceedance penalty of 10 DKK/kWh.

| Model | Social cost (DKK) | Saving vs R (DKK) |
| --- | ---: | ---: |
| Q1 R (no contract) | 398.241694 | 0.000000 |
| Q1 I (individual contracts) | 480.133426 | -81.891731 |
| Q1 C (centralized dispatch) | 372.162434 | 26.079260 |
| Q2 DP (uniform pricing) | 373.357334 | 24.884360 |

The DP feasible solution has a MIP gap of 0.3200%. Its social cost is approximately 1.195 DKK higher than Q1 C. The exact efficiency loss from uniform pricing remains unresolved.

The Q1 C dual-price validation confirms that all 16 centralized member schedules are follower-optimal. All 16 independently solved followers select different but equally optimal schedules. For one such response selection, the feeder peak reaches 26.000 kW, the total capacity exceedance is 33.881053 kWh and the social cost increases to 756.793059 DKK. The worst-case response was not established by this test.

### 2. Manager experiments at the base capacity

| Configuration | Social cost (DKK) | MIP gap | BB satisfied | Members satisfying original IR |
| --- | ---: | ---: | --- | ---: |
| DP | 373.357334 | 0.3200% | No | 3/16 |
| DP + BB | 379.664898 | 1.9761% | Yes | 8/16 |
| DP + BB + transfers | 379.664898 | 1.9761% (underlying BB solve) | Yes | 16/16 after transfers |
| DP + BB + strict IR | No feasible solution found | Not available | Required | Unresolved |
| DP + BB + relaxed IR | 382.638108 | 100% (slack objective) | Yes | 9/16 |

Additional results:

- DP manager budget surplus: approximately 149.6 DKK.
- DP members violating IR: 13; total compensation required: 139.943776 DKK.
- BB members violating IR: 8; total compensation required: 60.467734 DKK.
- BB positive member gains: 73.253238 DKK.
- BB saving relative to the total of the members' best R/I outside-option costs: 12.785504 DKK.
- The report’s base-case BB run is recorded in `results/q2/recorded/logs/q2_bb_cap_1p00_member_ir.log`. It includes the IR margin and shortfall for all 16 members and a BB residual of `2.990e-11 DKK`.
- Transfers are calculated after solving the BB model. They sum to zero within numerical tolerance and leave the selected dispatch and social cost unchanged.
- Strict IR at the base capacity: the solver reached the 180-second time limit without finding a feasible solution. Feasibility remains unresolved.

Individual rationality uses each member's better outside option from Q1 models R and I:

`outside_i = min(R_i, I_i)`

The total R/I outside-option reference cost at the base capacity is 392.450402 DKK.

### 3. IR relaxation experiment

The IR relaxation model introduces a separate non-negative slack for each of the 16 members. The first objective minimizes the sum of these slacks. The second objective minimizes community social cost after the first objective has been optimized.

Recorded final result:

| Metric | Value |
| --- | ---: |
| Total IR slack (DKK) | 11.04281167 |
| Community social cost (DKK) | 382.63810821 |
| Members violating original IR | 7 |
| Members satisfying original IR | 9 |
| First-objective MIP gap | 100% |
| First-objective best lower bound | 0 |
| Approximate solve time | 300.67 s |

The solver reached the time limit during the first objective. The minimum total IR slack is bounded between zero and the feasible upper bound of 11.04281167 DKK. The second objective was not reached.

The report’s Gurobi solution is archived as `results/q2/recorded/ir_relax_RI_Q1new_report.sol`. Its objective is `11.042811666227573`, and the 16 individual `IR_slack` values support Table 12. New runs write their solutions to `results/q2/solutions/ir_relax_RI_Q1new.sol`.

The bundled rerun log, `results/q2/recorded/logs/ir-relaxation.log`, records a feasible total slack of 42.988737 DKK and a social cost of 413.603393 DKK. The 382.638108 DKK social cost above is the figure cited in the report. The original solver log for that run is unavailable in this archive.

### 4. Import capacity sensitivity

The capacity multipliers are applied to the base capacity of 9.39 kW. The tariff discount and exceedance penalty remain unchanged. The IR comparison at each capacity uses the matching R/I outside-option file.

Table 13 and Figs. 5–6 use the six reported DP + BB feasible solutions below. The plotting script retains the underlying precision and displays the figure labels to two decimal places.

| Capacity factor | Capacity (kW) | Social cost (DKK) | Penalty (DKK) | Peak import (kW) | IR compensation (DKK) | MIP gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.90 | 8.4510 | 398.027213 | 11.490 | 9.6000 | 88.784323 | 1.5005% |
| 1.00 | 9.3900 | 379.664898 | 10.000 | 10.1800 | 60.467734 | 1.9761% |
| 1.02 | 9.5778 | 369.068873 | 0.222 | 9.6000 | 55.000796 | 0.0484% |
| 1.04 | 9.7656 | 373.044033 | 8.344 | 10.6000 | 40.065812 | 1.7565% |
| 1.05 | 9.8595 | 365.741219 | 0.000 | 9.8595 | 51.214275 | 0.0481% |
| 1.10 | 10.3290 | 363.835787 | 2.710 | 10.6000 | 48.714523 | 0.6164% |

The total R/I outside-option reference costs are:

| Capacity factor | R/I reference total (DKK) | Positive member gains (DKK) | Saving relative to R/I (DKK) |
| --- | ---: | ---: | ---: |
| 0.90 | 394.328928 | 85.086039 | -3.698285 |
| 1.00 | 392.450402 | 73.253238 | 12.785504 |
| 1.02 | 392.130941 | 78.062864 | 23.062068 |
| 1.04 | 391.811479 | 58.833258 | 18.767447 |
| 1.05 | 391.651749 | 77.124804 | 25.910529 |
| 1.10 | 390.835702 | 75.714438 | 26.999915 |

Six members violate the original IR constraints at capacity factor 1.04. Eight members violate them in each of the other five reported BB solutions.

At capacity factor 0.90, the available positive gains are insufficient to cover the required compensation. Zero-sum transfers therefore cannot make all members individually rational at this particular BB solution.

In the other five reported BB solutions, the positive gains are sufficient to cover the compensation requirements. At 1.05, for example, the community gains 25.910529 DKK relative to the sum of the best R/I outside costs, yet eight members face a combined shortfall of 51.214275 DKK under the selected uniform prices. The community has enough aggregate gains to cover these losses. The strict IR run at the same capacity tests whether a different uniform price vector can satisfy every member directly.

### 5. Strict IR at higher capacities

Strict BB + IR solutions were found at capacity factors 1.05 and 1.10.

| Metric | 105% capacity | 110% capacity |
| --- | ---: | ---: |
| Social cost (DKK) | 365.75834275 | 361.59306474 |
| MIP gap | 0.0528% | 0.0000% |
| Members satisfying IR | 16/16 | 16/16 |
| BB residual (DKK) | `1.651e-11` | Approximately zero |
| Capacity penalty (DKK) | 0 | 0 |
| Peak import (kW) | 9.8595 | 10.3290 |

Both reported solutions satisfy BB and all individual IR constraints without fixed transfers. The bundled 110% rerun in `results/q2/recorded/logs/strict-ir-110.log` independently confirms feasibility (16/16 members satisfy IR). It reports a feasible social cost of 362.16835421 DKK, a best bound of 361.59306474 DKK and a MIP gap of 0.1588%. The original solver log for the report’s 110% run is unavailable in this archive. At 1.05, the strict run finds a different uniform hourly price vector from the BB-only run. Both solutions reach the same feeder peak and incur zero capacity penalty. The difference between their reported feasible social costs is approximately 0.017 DKK.

At capacity factors 1.00, 1.02 and 1.04, no strict BB + IR solution was found within 180 seconds. These cases remain unresolved. The lowest tested capacity at which a strict solution was found is 1.05, corresponding to 9.8595 kW. The minimum feasible capacity remains unknown.

### 6. Reproduction notes

- The recorded DP, BB and IR results should be compared with the final Q2 report before replacing them with new solver outputs.
- The manager MILP solutions may differ between runs when the solver stops with a non-zero MIP gap. A different feasible solution can change the reported cost, transfers and figures.
- If the BB cases are rerun, check the plotting script's input series before regenerating or replacing the figures. Any capacity-sensitivity figure used in the report should use the six-factor series above and the updated 1.00 result.
- Keep the capacity factor consistent between the manager run and its `outside_costs_RI_cap_*.json` file.
- A time-limited strict run with no feasible solution found is unresolved. The script may exit with `No feasible incumbent (status 9)` after writing the solver status to the log.
- Use the report values above when checking the report’s tables and figures. The bundled DP, BB at 90% and 110%, strict IR at 110%, and IR relaxation logs include reruns whose feasible objectives differ from the report values.