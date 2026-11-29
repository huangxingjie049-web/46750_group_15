# Assignment 2 – Q1 code

All Q1 code is in `Q1/`. Three models of the same 16-member community for one day (24 hours):

- **R** – no contract (reference case)
- **I** – every member has its own DSO capacity contract
- **C** – the community signs one shared contract

## 1. Install

Python 3.10 or newer. The model scripts need a working Gurobi licence. Run the following command from the project root.

```powershell
python -m pip install -r requirements.txt
```

## 2. Run

Run everything in the right order from the project root:

```powershell
python Q1/run_all.py
```

No Gurobi licence? This reuses the saved results in `results/q1/` and only redoes the steps that do not solve a model:

```powershell
python Q1/run_all.py --no-solve
```

You can also run each script by itself from the project root, in the order of the table below. Some steps read the outputs of earlier steps.

## 3. What each script takes and gives

| Order | Script | Needs Gurobi | Input | Output |
|---|---|---|---|---|
| – | `Q1/main.py` | – | – | The R, I and C model code. Imported by the other scripts. |
| 1 | `Q1/base_case.py` | yes | `data/*.json` | `results/q1/base_case/`: comparison table, member costs, manager budget, figures, and `R/`, `I/`, `C/` folders with hourly dispatch, member results, duals and checks |
| 2 | `Q1/main.py --variant all` | yes | `data/*.json` | `results/q1/minimum/`: the same three models run on their own, plus `shares.json` and `summary.json` |
| 3 | `Q1/audit_reference_ties.py` | yes | `data/*.json` | `results/q1/minimum/reference_tie_audit.json`: finds two equally cheap R schedules and shows that their feeder exceedance differs slightly |
| 4 | `Q1/contract_metrics.py` | no | `results/q1/base_case/` | `results/q1/contract_metrics/contract_value_metrics.csv`: metrics per model: cost, saving vs R, C vs I saving, exceedance, peak, hours above cap, DSO revenue, and DSO revenue lost per kWh of exceedance removed |
| 5 | `Q1/sensitivity.py` | yes | `data/*.json`, step 4 CSV | `results/q1/sensitivity/`: sweeps over tariff discount β, cap factor f and penalty α (CSV, thresholds, figures) |
| 5b | `Q1/plot_results.py` | no | `results/q1/sensitivity/sensitivity_metrics.csv` | Redraws the sensitivity figures without solving |
| 6 | `Q1/settlement_analysis.py` | no | `data/*.json`, `results/q1/base_case/` | `results/q1/settlement/`: member bills with dual prices, hourly cash flows, budget balance, individual rationality (IR) and minimum rebates (CSV and JSON tables) |

Other files and commands:

- `Q1/consistency_checks.py` – extra model checks, used by `Q1/base_case.py`.
- `python Q1/base_case.py --plots-only` redraws the base-case figures from saved results.

## 4. Input data (`data/`)

| File | Contents |
|---|---|
| `params_community_base.json` | The 16 members and what each one owns |
| `appliance_params.json` | Loads, PV and batteries |
| `bus_params.json` | Hourly day-ahead price, import and export tariffs |
| `dso_contract_params.json` | Contract: hourly capacity cap, tariff discount β, penalty α, reference values for R |

The input files are never changed by the scripts.