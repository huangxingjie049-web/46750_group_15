# Assignment 2 – Q1 code

All Q1 code in one folder. Three models of the same 16-member community for one day (24 hours):

- **R** – no contract (reference case)
- **I** – every member has its own DSO capacity contract
- **C** – the community signs one shared contract

## 1. Install

Python 3.10 or newer. The model scripts need a working Gurobi licence.

```powershell
python -m pip install -r requirements.txt
```

## 2. Run

Run everything in the right order:

```powershell
python run_all.py
```

No Gurobi licence? This reuses the saved results in `results/` and only redoes the steps that do not solve a model:

```powershell
python run_all.py --no-solve
```

You can also run each script by itself from this folder, in the order of the table below. Each step reads the outputs of the steps above it.

## 3. What each script takes and gives

| Order | Script | Needs Gurobi | Input | Output |
|---|---|---|---|---|
| – | `main.py` | – | – | The R, I and C model code. Imported by the other scripts. |
| 1 | `base_case.py` | yes | `data/*.json` | `results/base_case/`: comparison table, member costs, manager budget, figures, and `R/`, `I/`, `C/` folders with hourly dispatch, member results, duals and checks |
| 2 | `main.py --variant all` | yes | `data/*.json` | `results/minimum/`: the same three models run on their own, plus `shares.json` and `summary.json` |
| 3 | `audit_reference_ties.py` | yes | `data/*.json` | `results/minimum/reference_tie_audit.json`: finds two equally cheap R schedules and shows that their feeder exceedance differs slightly |
| 4 | `contract_metrics.py` | no | `results/base_case/` | `results/contract_metrics/contract_value_metrics.csv`: six metrics per model (cost, saving vs R, exceedance, peak, hours above cap, C vs I saving) |
| 5 | `sensitivity.py` | yes | `data/*.json`, step 4 CSV | `results/sensitivity/`: sweeps over tariff discount β, cap factor f and penalty α (CSV, thresholds, figures) |
| 5b | `plot_results.py` | no | `results/sensitivity/sensitivity_metrics.csv` | Redraws the sensitivity figures without solving |
| 6 | `settlement_analysis.py` | no | `data/*.json`, `results/base_case/` | `results/settlement/`: member bills with dual prices, hourly cash flows, budget balance, individual rationality (IR), minimum rebates, and the LaTeX text of Section 1.5 |
| 7 | `build_conclusions.py` | no | `results/base_case/`, `results/sensitivity/`, `results/settlement/` | `results/conclusions/`: checked numbers and the LaTeX text of Section 1.6 |

Other files:

- `consistency_checks.py` – extra model checks, used by `base_case.py`.
- `section_1_5_template.tex`, `section_1_6_template.tex` – text templates filled in by steps 6 and 7.
- `Assignment2_Q1_base_case.ipynb` – notebook that runs the base case and shows the tables and figures. Open it in this folder. `build_notebook.py` rebuilds it.
- `python base_case.py --plots-only` redraws the base-case figures from saved results.

## 4. Input data (`data/`)

| File | Contents |
|---|---|
| `params_community_base.json` | The 16 members and what each one owns |
| `appliance_params.json` | Loads, PV and batteries |
| `bus_params.json` | Hourly day-ahead price, import and export tariffs |
| `dso_contract_params.json` | Contract: hourly capacity cap, tariff discount β, penalty α, reference values for R |

The input files are never changed by the scripts.
