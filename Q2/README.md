# Q2 · Uniform dynamic pricing

Run from the project root. See the [main README](../README.md) for setup and prerequisites. All Q2 logs are in `results/q2/logs/`.

| Experiment | Command | Main output |
| --- | --- | --- |
| §2.1 · Follower LP KKT validation | `python Q2/run_experiment.py follower-kkt` | Log `follower-kkt.log` |
| §2.1 · Independent stationarity check | `python Q2/run_experiment.py stationarity` | Log `stationarity.log` |
| §2.3 · C dual prices, response selection and Table 9 | `python Q2/run_experiment.py c-prices` | Log `c-prices.log` |
| §§2.4–2.5 · R/I outside options for all three cap factors | `python Q2/run_experiment.py outside-options` | Log `outside-options.log` + `results/q2/outside_options/` |
| §§2.2, 2.4 · DP, Tables 8 and 10 | `python Q2/run_experiment.py dp` | Log `dp.log` |
| §§2.4–2.5 · Budget balance (BB), Tables 10–11 | `python Q2/run_experiment.py bb` | Log `bb.log` |
| §2.4 · Fixed transfers on the BB dispatch, Table 10 | `python Q2/run_experiment.py transfer` | Log `transfer.log` |
| §2.4 · Strict IR at the base cap, Table 10 | `python Q2/run_experiment.py strict-ir` | Log `strict-ir.log` |
| §2.4 · Strict IR at the relaxed cap | `python Q2/run_experiment.py strict-ir-110` | Log `strict-ir-110.log` |
| §2.5 · BB at a tighter cap, Table 11 | `python Q2/run_experiment.py bb-090` | Log `bb-090.log` |
| §2.5 · BB at a wider cap, Table 11 | `python Q2/run_experiment.py bb-110` | Log `bb-110.log` |
| §2.4 · Lexicographic IR relaxation, Table 10 | `python Q2/run_experiment.py ir-relaxation` | Log `ir-relaxation.log` + `results/q2/solutions/` if feasible |
| §§2.3, 2.5 · Redraw Figs. 4–6 from the report series | `python Q2/run_experiment.py figures` | Log `figures.log` + `results/q2/figures/` |
| Fixed-price accounting diagnostic | `python Q2/run_experiment.py accounting` | Log `accounting.log` |


-------------------------

## Recorded numerical results

The following results are taken from the final Q2 numerical experiments and are consistent with the submitted report. The manager results are the feasible solutions recorded during the original runs. A non-zero MIP gap means that global optimality has not been fully proven.

### 1. Base-case benchmarks

The base-case contract uses an import capacity of 9.39 kW, a grid tariff discount of 75% and a capacity exceedance penalty of 10 DKK/kWh.

| Model | Social cost (DKK) | Saving vs R (DKK) |
| --- | ---: | ---: |
| Q1 R (no contract) | 398.241694 | 0.000000 |
| Q1 I (individual contracts) | 480.133426 | -81.891731 |
| Q1 C (centralized dispatch) | 372.162434 | 26.079260 |
| Q2 DP (uniform pricing) | 373.357334 | 24.884360 |

The DP feasible solution has a MIP gap of 0.3200%. Its social cost is approximately 1.195 DKK higher than Q1 C, but this difference is not a proven efficiency loss from uniform pricing.

The Q1 C dual-price validation confirms that all 16 centralized member schedules are follower-optimal. All 16 independently solved followers select different but equally optimal schedules. For one such response selection, the feeder peak reaches 26.000 kW, the total capacity exceedance is 33.881053 kWh and the social cost increases to 756.793059 DKK. This is not a globally worst-case response.

### 2. Manager experiments at the base capacity

| Configuration | Social cost (DKK) | MIP gap | BB satisfied | Members satisfying original IR |
| --- | ---: | ---: | --- | ---: |
| DP | 373.357334 | 0.3200% | No | 3/16 |
| DP + BB | 379.353689 | 1.8957% | Yes | 8/16 |
| DP + BB + transfers | 379.353689 | 1.8957% | Yes | 16/16 after transfers |
| DP + BB + strict IR | No feasible solution found | Not available | Required | Not resolved |
| DP + BB + relaxed IR | 382.638108 | 100% (slack objective) | Yes | 9/16 |

Additional results:

- DP manager budget surplus: approximately 149.6 DKK.
- DP members violating IR: 13; total compensation required: 139.943776 DKK.
- BB members violating IR: 8; total compensation required: 57.420845 DKK.
- BB positive member gains: 70.517558 DKK.
- BB saving relative to the total R/I outside-option costs: 13.096712 DKK.
- Transfers are calculated after solving the BB model. They sum to approximately zero and do not change the dispatch or social cost.
- Strict IR at the base capacity: no feasible solution was found within 180 seconds. This does not prove infeasibility.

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

The solver reached the time limit during the first objective. Therefore, 11.04281167 DKK is a feasible upper bound on the minimum total IR slack, not a proven optimal value. The second objective was not reached.

The matching Gurobi solution file is:

`results/q2/solutions/ir_relax_RI_Q1new.sol`

Its recorded objective value is `11.042811666227573`, consistent with the final total IR slack above. The social cost is reported from the final experiment log rather than from the solution-file objective header.

### 4. Import capacity sensitivity

The capacity multipliers are applied to the base capacity of 9.39 kW. The tariff discount and exceedance penalty remain unchanged.

All values below are from the recorded DP + BB feasible solutions.

| Capacity factor | Capacity (kW) | Social cost (DKK) | Penalty (DKK) | Peak import (kW) | IR compensation (DKK) | MIP gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.90 | 8.451 | 398.027213 | 11.490 | 9.600 | 88.784323 | 1.5005% |
| 1.00 | 9.390 | 379.353689 | 10.000 | 10.180 | 57.420845 | 1.8957% |
| 1.10 | 10.329 | 363.835787 | 2.710 | 10.600 | 48.714523 | 0.6164% |

The total R/I outside-option reference costs are:

| Capacity factor | R/I reference total (DKK) | Positive member gains (DKK) | Saving relative to R/I (DKK) |
| --- | ---: | ---: | ---: |
| 0.90 | 394.328928 | 85.086039 | -3.698285 |
| 1.00 | 392.450402 | 70.517558 | 13.096712 |
| 1.10 | 390.835702 | 75.714438 | 26.999915 |

Eight members violate the original IR constraints in each of these three BB feasible solutions.

At capacity factor 0.90, the available positive gains are insufficient to cover the required compensation. Thus, zero-sum transfers cannot make all members individually rational for this particular BB solution. This does not establish that all BB-feasible solutions at this capacity must violate IR.

At capacity factors 1.00 and 1.10, the positive gains are sufficient to cover the compensation requirements for the reported BB solutions.

### 5. Strict IR at 110% capacity

The strict IR model was also solved at a capacity factor of 1.10.

| Metric | Value |
| --- | ---: |
| Social cost (DKK) | 361.59306474 |
| MIP gap | 0.0000% |
| Members satisfying IR | 16/16 |
| BB residual | Approximately zero |
| Capacity penalty (DKK) | 0 |
| Peak import (kW) | 10.329 |

This solution satisfies both BB and all individual IR constraints without fixed transfers. Its objective also matches the BB-only model's lower bound at this capacity, confirming optimality within numerical tolerance.

### 6. Reproduction notes

- The recorded DP, BB and IR results should be compared with the final Q2 report before replacing them with new solver outputs.
- The manager MILP solutions may differ between runs when the solver stops with a non-zero MIP gap. A different feasible solution can change the reported cost, transfers and figures.
- If the BB cases are rerun, check the data series used for Figures 4–6 before regenerating or replacing the figures.
- The capacity-sensitivity results are feasible solutions, not all proven global optima.
- A time-limited run with no feasible solution found must not be reported as proof of model infeasibility.
- The historical results above are reference outputs from the final recorded experiments, not a claim that every integrated manager configuration has been re-solved.
