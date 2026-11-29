# Q1 · Contract value and settlement

Run from the project root. See the [main README](../README.md) for setup and prerequisites.

| Experiment | Command | Main output |
| --- | --- | --- |
| §§1.1–1.2 · R/I/C base case, validation, Tables 4–5 and Fig. 1 | `python Q1/base_case.py` | results/q1/base_case/ |
| §1.3 · Contract value metrics | `python Q1/contract_metrics.py` | results/q1/contract_metrics/contract_value_metrics.csv |
| §§1.4, 1.6 · Discount, cap and penalty sweeps, Table 6 and Figs. 2–3 | `python Q1/sensitivity.py` | results/q1/sensitivity/ |
| §1.5 · Settlement, budget balance and IR, Table 7 | `python Q1/settlement_analysis.py` | results/q1/settlement/ |
| §1.2 · Standalone R/I/C dispatch diagnostic | `python Q1/main.py --variant all` | results/q1/minimum/ |
| §1.2 · Reference dispatch tie audit | `python Q1/audit_reference_ties.py` | results/q1/minimum/reference_tie_audit.json |
| Redraw Fig. 1 from saved dispatch | `python Q1/base_case.py --plots-only` | results/q1/base_case/ |
| Redraw Figs. 2–3 from saved sweep data | `python Q1/plot_results.py` | results/q1/sensitivity/ |
