# sas-oda-python-bridge

> **SAS has worked seamlessly with external tools since the early 90s — this repo proves it still does.**

Each example pairs a SAS OnDemand for Academics (ODA) snippet with its Python counterpart, running the same data, so you can modernize analytics workflows without abandoning SAS's statistical horsepower.

**No SAS background required** to follow the Python side. **No Python background required** to follow the SAS side. Beginners and veterans both welcome.

---

## Why this repo exists

Modern data teams increasingly need SAS and Python to coexist — not compete. Whether you're migrating legacy SAS pipelines, bridging to Power BI, or onboarding Python-native teammates into a SAS shop, the connection points are simpler than most people think.

This repo documents those connection points with working, runnable examples.

---

## Modules

| Folder | What it covers |
|---|---|
| [`01_data_exchange`](./01_data_exchange/) | Read `.sas7bdat` files with pandas, export SAS datasets, round-trip demos |
| [`02_saspy_workflows`](./02_saspy_workflows/) | Connect Python directly to your ODA session via `saspy`, submit code, retrieve DataFrames |
| [`03_proc_to_pandas`](./03_proc_to_pandas/) | Side-by-side: PROC MEANS vs `describe()`, PROC FREQ vs `value_counts()`, PROC REG vs sklearn |
| [`04_ods_output_parsing`](./04_ods_output_parsing/) | Capture ODS-generated CSV/Excel from SAS, parse and reshape in Python |
| [`05_powerbi_ready`](./05_powerbi_ready/) | SAS output → Python reshape → Power BI-friendly flat files |

---

## Quick start

1. **Get SAS ODA access** — free at [odamid.oda.sas.com](https://odamid.oda.sas.com) (university email required)
2. **Clone this repo**
   ```bash
   git clone https://github.com/readesie/sas-oda-python-bridge.git
   cd sas-oda-python-bridge
   ```
3. **Install Python dependencies**
   ```bash
   pip install saspy pandas pyreadstat openpyxl jupyter
   ```
4. **Configure saspy** — see [`SETUP.md`](./SETUP.md) for the ODA-specific config
5. **Open any notebook** — start with `01_data_exchange/demo_roundtrip.ipynb`

---

## Requirements

- Python 3.8+
- SAS OnDemand for Academics account (free)
- `saspy >= 4.0`
- `pandas >= 1.5`
- `pyreadstat` (for reading `.sas7bdat` files without a SAS license)
- `openpyxl` (for Excel output parsing)
- Jupyter (for `.ipynb` notebooks)

---

## Author

**Kedren Reade Sitton** — Data Engineer | SAS Architect & Administrator | MIT xPRO Certified

- GitHub: [@readesie](https://github.com/readesie)
- LinkedIn: [Kedren Reade Sitton](https://www.linkedin.com/in/kedren-reade-sitton)

---

## License

MIT — use freely, attribution appreciated.
