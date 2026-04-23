"""
01_data_exchange/read_sas7bdat_pandas.py

PURPOSE : Read SAS-exported files into pandas DataFrames.
          Works WITHOUT a live SAS session — uses pyreadstat
          for .sas7bdat and standard pandas for CSV/Excel.

REQUIRES: pip install pandas pyreadstat openpyxl
"""

import pandas as pd
import pyreadstat
from pathlib import Path

# ── Paths ────────────────────────────────────────────────────
# Adjust to wherever you downloaded your ODA exports
DATA_DIR = Path(__file__).parent / "sample_data"


# ─────────────────────────────────────────────────────────────
# 1. Read a .sas7bdat file (no SAS license needed)
# ─────────────────────────────────────────────────────────────
def read_sas7bdat(filepath: str | Path) -> pd.DataFrame:
    """
    Read a SAS dataset (.sas7bdat) into a DataFrame.
    Preserves SAS variable labels as df.attrs['column_labels'].
    """
    df, meta = pyreadstat.read_sas7bdat(filepath)

    print(f"Shape       : {df.shape}")
    print(f"Columns     : {list(df.columns)}")
    print(f"SAS labels  : {meta.column_labels}")
    print(f"File label  : {meta.file_label or '(none)'}\n")

    # Attach SAS variable labels as metadata — handy for Power BI / reporting
    df.attrs["column_labels"] = dict(zip(meta.column_names, meta.column_labels))
    df.attrs["file_label"]    = meta.file_label

    return df


# ─────────────────────────────────────────────────────────────
# 2. Read a CSV exported by SAS PROC EXPORT
# ─────────────────────────────────────────────────────────────
def read_sas_csv(filepath: str | Path) -> pd.DataFrame:
    """
    Read a CSV that was exported from SAS.
    Handles common SAS CSV quirks: trailing spaces, mixed case headers.
    """
    df = pd.read_csv(
        filepath,
        skipinitialspace=True,  # SAS sometimes pads values
        encoding="utf-8",
    )
    # Normalise column names: strip whitespace, lower case
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df


# ─────────────────────────────────────────────────────────────
# 3. Read an Excel file exported by SAS ODS EXCEL
# ─────────────────────────────────────────────────────────────
def read_sas_excel(filepath: str | Path, sheet_name: str = 0) -> pd.DataFrame:
    """
    Read an Excel file produced by SAS ODS EXCEL.
    ODS Excel adds a header row — pandas handles it automatically.
    """
    df = pd.read_excel(filepath, sheet_name=sheet_name, engine="openpyxl")
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df


# ─────────────────────────────────────────────────────────────
# 4. Demo — run all three readers against sample data
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    # ── .sas7bdat ───────────────────────────────────────────
    sas_file = DATA_DIR / "sales_data.sas7bdat"
    if sas_file.exists():
        print("=" * 50)
        print("Reading .sas7bdat with pyreadstat")
        print("=" * 50)
        df_sas = read_sas7bdat(sas_file)
        print(df_sas.head())
        print(f"\nSAS variable labels:\n{df_sas.attrs['column_labels']}\n")
    else:
        print(f"[SKIP] {sas_file} not found — run export_sas_dataset.sas first\n")

    # ── CSV ─────────────────────────────────────────────────
    csv_file = DATA_DIR / "sales_data.csv"
    if csv_file.exists():
        print("=" * 50)
        print("Reading CSV exported by SAS PROC EXPORT")
        print("=" * 50)
        df_csv = read_sas_csv(csv_file)
        print(df_csv.dtypes)
        print(df_csv.head())
        print()
    else:
        print(f"[SKIP] {csv_file} not found\n")

    # ── Excel ───────────────────────────────────────────────
    xlsx_file = DATA_DIR / "sales_data.xlsx"
    if xlsx_file.exists():
        print("=" * 50)
        print("Reading Excel exported by SAS ODS EXCEL")
        print("=" * 50)
        df_xl = read_sas_excel(xlsx_file, sheet_name="Sales Data")
        print(df_xl.head())
    else:
        print(f"[SKIP] {xlsx_file} not found\n")

    # ── Quick sanity check: all three should match ─────────
    if sas_file.exists() and csv_file.exists():
        mismatch = (
            df_sas.shape[0] != df_csv.shape[0]
        )
        print(f"\nRow counts match (sas7bdat vs CSV): {not mismatch}")
