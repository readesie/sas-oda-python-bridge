"""
04_ods_output_parsing/parse_ods_csv_python.py

PURPOSE : Read and reshape the CSV / Excel files produced by
          SAS ODS (output_to_csv.sas) into clean pandas
          DataFrames ready for analysis or reporting.

ODS CSV files have extra header rows and formatting that
requires special handling — this script takes care of all of it.

REQUIRES: pip install pandas openpyxl
"""

import pandas as pd
from pathlib import Path
import re

DATA_DIR = Path(__file__).parent / "sample_data"


# ─────────────────────────────────────────────────────────────
# Helper: detect and skip SAS ODS header rows
# ─────────────────────────────────────────────────────────────
def _is_ods_header(row: pd.Series) -> bool:
    """
    SAS ODS CSV output often starts with 1-2 lines like:
      "The MEANS Procedure", or blank lines.
    Skip these before the real column headers.
    """
    values = [str(v).strip() for v in row if str(v).strip()]
    if not values:
        return True
    if any(kw in " ".join(values) for kw in
           ["Procedure", "SAS System", "The FREQ", "The MEANS", "The REG"]):
        return True
    return False


# ─────────────────────────────────────────────────────────────
# A. Parse an ODS PROC MEANS CSV
# ─────────────────────────────────────────────────────────────
def parse_means_csv(filepath: str | Path) -> pd.DataFrame:
    """
    Parse a CSV written by: ods csv; proc means ...; ods csv close;

    ODS MEANS CSV quirks:
    - May start with a title row ("The MEANS Procedure")
    - Column headers on the second non-blank row
    - Numeric columns may have extra spaces
    """
    # Read everything as strings first to find real headers
    raw = pd.read_csv(filepath, header=None, dtype=str)

    # Find the first row that looks like a real header
    header_row_idx = None
    for i, row in raw.iterrows():
        if not _is_ods_header(row):
            header_row_idx = i
            break

    if header_row_idx is None:
        raise ValueError(f"Could not locate column headers in {filepath}")

    # Re-read with proper header
    df = pd.read_csv(
        filepath,
        skiprows=header_row_idx,
        dtype=str,
    )

    # Normalise column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
        .str.replace(r"[^a-z0-9_]", "", regex=True)
    )

    # Drop rows that are all NaN (ODS sometimes adds blank separator lines)
    df = df.dropna(how="all").reset_index(drop=True)

    # Convert numeric columns
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col].str.strip())
        except (ValueError, AttributeError):
            df[col] = df[col].str.strip()

    return df


# ─────────────────────────────────────────────────────────────
# B. Parse an ODS PROC FREQ CSV
# ─────────────────────────────────────────────────────────────
def parse_freq_csv(filepath: str | Path) -> pd.DataFrame:
    """
    Parse a cross-tabulation CSV from ODS PROC FREQ.
    Returns a tidy (long) DataFrame with columns:
    row_var, col_var, frequency.
    """
    df = parse_means_csv(filepath)   # reuse header-detection logic

    # Try to identify the frequency column
    freq_candidates = [c for c in df.columns if "freq" in c or "count" in c]
    if not freq_candidates:
        # ODS sometimes names it just by its ordinal position
        freq_candidates = [df.columns[-1]]

    return df


# ─────────────────────────────────────────────────────────────
# C. Parse regression parameter estimates CSV
# ─────────────────────────────────────────────────────────────
def parse_reg_params(filepath: str | Path) -> pd.DataFrame:
    """
    Parse a PROC EXPORT of work.reg_params (ParameterEstimates).
    This is a clean PROC EXPORT CSV — no special handling needed,
    just normalise column names.
    """
    df = pd.read_csv(filepath)
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )
    return df


# ─────────────────────────────────────────────────────────────
# D. Parse a multi-sheet Excel from ODS EXCEL
# ─────────────────────────────────────────────────────────────
def parse_ods_excel(filepath: str | Path) -> dict[str, pd.DataFrame]:
    """
    Read every sheet from an ODS EXCEL workbook.
    Returns a dict of {sheet_name: DataFrame}.
    """
    xl = pd.ExcelFile(filepath, engine="openpyxl")
    sheets = {}
    for name in xl.sheet_names:
        df = xl.parse(name, dtype=str)
        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", "_", regex=True)
        )
        df = df.dropna(how="all").reset_index(drop=True)
        sheets[name] = df
    return sheets


# ─────────────────────────────────────────────────────────────
# Demo
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    # A. PROC MEANS output
    means_file = DATA_DIR / "hospital_means.csv"
    if means_file.exists():
        print("=" * 55)
        print("A. PROC MEANS output (parsed)")
        df_means = parse_means_csv(means_file)
        print(df_means.to_string(index=False))
    else:
        print(f"[SKIP] {means_file} — run output_to_csv.sas first")

    # B. PROC FREQ output
    freq_file = DATA_DIR / "hospital_freq.csv"
    if freq_file.exists():
        print("\n" + "=" * 55)
        print("B. PROC FREQ cross-tab (parsed)")
        df_freq = parse_freq_csv(freq_file)
        print(df_freq.to_string(index=False))
    else:
        print(f"\n[SKIP] {freq_file}")

    # C. Regression parameters
    reg_file = DATA_DIR / "hospital_reg_params.csv"
    if reg_file.exists():
        print("\n" + "=" * 55)
        print("C. PROC REG ParameterEstimates (parsed)")
        df_reg = parse_reg_params(reg_file)
        print(df_reg.to_string(index=False))
    else:
        print(f"\n[SKIP] {reg_file}")

    # D. Multi-sheet Excel
    xl_file = DATA_DIR / "hospital_report.xlsx"
    if xl_file.exists():
        print("\n" + "=" * 55)
        print("D. ODS Excel workbook sheets")
        sheets = parse_ods_excel(xl_file)
        for sheet_name, df_sheet in sheets.items():
            print(f"\n  Sheet: '{sheet_name}' — {df_sheet.shape}")
            print(df_sheet.head(4).to_string(index=False))
    else:
        print(f"\n[SKIP] {xl_file}")
