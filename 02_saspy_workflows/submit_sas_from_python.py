"""
02_saspy_workflows/submit_sas_from_python.py

PURPOSE : Submit SAS code from Python using saspy, retrieve
          results as pandas DataFrames, and work with them
          in Python — all in one script.

REQUIRES: pip install saspy pandas
          See SETUP.md for connection config.
"""

import saspy
import pandas as pd


# ─────────────────────────────────────────────────────────────
# 1. Upload a pandas DataFrame to SAS as a work dataset
# ─────────────────────────────────────────────────────────────
def df_to_sas(sas: saspy.SASsession,
              df: pd.DataFrame,
              table: str,
              libref: str = "WORK") -> None:
    """
    Send a pandas DataFrame to SAS as a dataset.
    saspy handles type mapping automatically.
    """
    sas_ds = sas.df2sd(df, table=table, libref=libref)
    print(f"Uploaded DataFrame → {libref}.{table}")
    print(f"  Rows: {sas_ds.obs()}")
    print(f"  Cols: {list(sas_ds.columnInfo()['Column'])}\n")


# ─────────────────────────────────────────────────────────────
# 2. Submit raw SAS code and capture the log + listing
# ─────────────────────────────────────────────────────────────
def run_sas_code(sas: saspy.SASsession, code: str) -> dict:
    """
    Submit a SAS code string. Returns {'LOG': ..., 'LST': ...}.
    Always check LOG for ERRORs and WARNINGs.
    """
    result = sas.submit(code)

    # Surface any errors or warnings from the log
    log = result["LOG"]
    for line in log.splitlines():
        if line.strip().startswith(("ERROR", "WARNING")):
            print(f"  ⚠  {line.strip()}")

    return result


# ─────────────────────────────────────────────────────────────
# 3. Pull a SAS dataset back into Python as a DataFrame
# ─────────────────────────────────────────────────────────────
def sas_to_df(sas: saspy.SASsession,
              table: str,
              libref: str = "WORK") -> pd.DataFrame:
    """Retrieve a SAS dataset as a pandas DataFrame."""
    sas_ds = sas.sasdata(table, libref=libref)
    df = sas_ds.to_df()
    print(f"Retrieved {libref}.{table} → DataFrame {df.shape}")
    return df


# ─────────────────────────────────────────────────────────────
# 4. End-to-end demo
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    # -- Build sample data in Python -------------------------
    import numpy as np
    rng = np.random.default_rng(0)

    df_sales = pd.DataFrame({
        "Region"      : np.repeat(["North","South","East","West"], 8),
        "Quarter"     : np.tile(np.repeat(["Q1","Q2"], 4), 4),
        "Product"     : np.tile(["WidgetA","WidgetB"]*2, 8),
        "Units_Sold"  : rng.integers(70, 170, 32),
        "Revenue"     : rng.uniform(8000, 20000, 32).round(2),
        "Discount_Pct": rng.uniform(2, 8, 32).round(1),
    })
    print(f"Python DataFrame ready: {df_sales.shape}\n")

    # -- Connect ---------------------------------------------
    sas = saspy.SASsession(cfgname="oda")

    try:
        # -- Upload to SAS -----------------------------------
        df_to_sas(sas, df_sales, table="py_sales", libref="WORK")

        # -- Run PROC MEANS on the uploaded data -------------
        sas_code = """
            proc means data=work.py_sales n mean sum std maxdec=2;
                var Units_Sold Revenue Discount_Pct;
                class Region;
                output out=work.py_summary
                    mean=Mean_Units Mean_Revenue Mean_Disc
                    sum =Sum_Units  Sum_Revenue  Sum_Disc;
            run;
        """
        print("Submitting PROC MEANS to SAS ODA...")
        result = run_sas_code(sas, sas_code)
        print("SAS Log (tail):")
        print(result["LOG"][-600:])

        # -- Pull results back to Python ---------------------
        df_summary = sas_to_df(sas, table="py_summary", libref="WORK")
        print("\nSummary from SAS PROC MEANS → Python:")
        print(df_summary.to_string(index=False))

        # -- Continue analysis in Python ---------------------
        top_regions = (
            df_summary
            .dropna(subset=["Region"])
            .nlargest(2, "Sum_Revenue")[["Region","Sum_Revenue","Mean_Disc"]]
        )
        print("\nTop 2 regions by total revenue (Python post-processing):")
        print(top_regions.to_string(index=False))

    finally:
        sas.endsas()
        print("\nSAS session closed.")
