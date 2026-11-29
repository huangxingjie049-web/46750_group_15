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
