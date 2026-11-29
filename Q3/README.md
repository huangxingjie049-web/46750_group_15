# Q3 · Pricing under preference uncertainty

Run from the project root. See the [main README](../README.md) for setup and prerequisites.

| Experiment | Command | Main output |
| --- | --- | --- |
| 01 · §§3.1, 3.4 · Scenario generation and checks | `python Q3/experiments.py --only 1` | results/q3/scenarios/ and results/q3/scenario_checks.json |
| 02 · §3.1 · Fixed-price C and historical DP diagnostics | `python Q3/experiments.py --only 2` | results/q3/E1_baseline_summary.csv and eval_*/ |
| 03 · §3.1 · Deterministic DP, cap only | `python Q3/experiments.py --only 3` | results/q3/sdp/SDP_E_expected_bb-none/ |
| 04 · §3.1 · Deterministic DP with BB | `python Q3/experiments.py --only 4` | results/q3/sdp/SDP_E_expected_bb-expectation/ |
| 05 · §3.2 · Risk-neutral N=5, cap only | `python Q3/experiments.py --only 5` | results/q3/sdp/SDP_E_in5_bb-none/ |
| 06 · §3.2 · Risk-neutral N=10, cap only | `python Q3/experiments.py --only 6` | results/q3/sdp/SDP_E_in10_bb-none/ |
| 07 · §3.2 · Risk-neutral N=5 with BB | `python Q3/experiments.py --only 7` | results/q3/sdp/SDP_E_in5_bb-expectation/ |
| 08 · §3.3 · CVaR N=5 with BB | `python Q3/experiments.py --only 8` | results/q3/sdp/SDP_CVaR_a0.9_w0.5_in5_bb-expectation/ |
| 09 · §§3.3–3.4 · CVaR weight sweep | `python Q3/experiments.py --only 9` | results/q3/sdp/SDP_CVaR_*/ |
| 10 · §§3.3–3.4 · CVaR confidence-level sweep | `python Q3/experiments.py --only 10` | results/q3/sdp/SDP_CVaR_*/ |
| 11 · §§3.3–3.4 · Chance-constraint sweep, N=5 | `python Q3/experiments.py --only 11` | results/q3/sdp/SDP_CC_*_in5_*/ |
| 12 · §§3.3–3.4 · Chance-constraint sweep, N=10 | `python Q3/experiments.py --only 12` | results/q3/sdp/SDP_CC_*_in10_*/ |
| 13 · §3.2 · Risk-neutral N=10 with BB | `python Q3/experiments.py --only 13` | results/q3/sdp/SDP_E_in10_bb-expectation/ |
| 14 · §3.3 · CVaR N=10 with BB | `python Q3/experiments.py --only 14` | results/q3/sdp/SDP_CVaR_a0.9_w0.5_in10_bb-expectation/ |
| 15 · §3.4 · Evaluate four recorded N=5 candidate price vectors | `python Q3/experiments.py --only 15` | results/q3/selection_in5_on_in10.csv |
| 16 · §§3.3–3.4 · Risk-neutral, penalty 3 DKK/kWh | `python Q3/experiments.py --only 16` | results/q3/sdp/SDP_E_pen3_*/ |
| 17 · §§3.3–3.4 · CVaR, penalty 3 DKK/kWh | `python Q3/experiments.py --only 17` | results/q3/sdp/SDP_CVaR_*pen3_*/ |
| 18 · §§3.3–3.4 · Chance-constraint sweep, penalty 3 DKK/kWh | `python Q3/experiments.py --only 18` | results/q3/sdp/SDP_CC_*pen3_*/ |
| 19 · §3.4 · Nested scenario-count study | `python Q3/experiments.py --only 19` | results/q3/nstudy/summary.csv and scenarios/in*.json |
| 20 · §3.5 and Appendix · Summarize solved runs | `python Q3/experiments.py --only 20` | results/q3/q3_summary.csv |
| 21 · §3.5 and Appendix · Redraw report figures and deviation table | `python Q3/experiments.py --only 21` | results/q3/figures/ and results/q3/regret_by_deviation.csv |
| Deterministic evaluator validation at θ = 1 | `python Q3/run_q3.py validate` | results/q3/validation_theta1.json |
| One-scenario and identical-scenario SDP limits | `python Q3/run_q3.py sdp-validate` | results/q3/validation_sdp.json |
| Q3 regression tests | `python -m pytest Q3/tests/test_q3.py -q` | Console |
| Redraw figures from archived report outputs | `python Q3/experiments.py --recorded-figures` | results/q3/recorded_review/figures/ |
