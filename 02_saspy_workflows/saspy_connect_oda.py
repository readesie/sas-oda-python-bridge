"""
02_saspy_workflows/saspy_connect_oda.py

PURPOSE : Establish a saspy connection to SAS OnDemand for
          Academics (ODA) and verify it's working.

REQUIRES: pip install saspy
          See SETUP.md for .authinfo and sascfg_personal.py config.
"""

import saspy
from pathlib import Path


# ─────────────────────────────────────────────────────────────
# Optional: point to your personal config if it's not already
# set via the SASPY_CONFIG environment variable.
# ─────────────────────────────────────────────────────────────
# import os
# os.environ["SASPY_CONFIG"] = str(Path.home() / ".sascfg_personal.py")


def connect_oda(cfgname: str = "oda") -> saspy.SASsession:
    """
    Open a saspy session using the named config entry.
    Returns the SASsession object on success.
    """
    print(f"Connecting to SAS ODA (config: '{cfgname}')...")
    sas = saspy.SASsession(cfgname=cfgname)
    print("Connection established.\n")
    return sas


def verify_connection(sas: saspy.SASsession) -> None:
    """Run a few quick checks to confirm the session is healthy."""

    # SAS version info
    ver = sas.sasver()
    print("SAS Version Info:")
    print(ver)

    # Submit a trivial SAS program
    result = sas.submit("""
        data _null_;
            x = 2 + 2;
            put "Python-triggered SAS says: " x;
        run;
    """)
    print("\nLOG snippet:")
    print(result["LOG"][:500])

    # List available libraries
    libs = sas.assigned_librefs()
    print(f"\nAssigned librefs: {libs}")


def list_oda_datasets(sas: saspy.SASsession, libref: str = "SASHELP") -> None:
    """List datasets in a libref — handy for exploring SASHELP examples."""
    datasets = sas.list_tables(libref)
    print(f"\nDatasets in {libref}:")
    for ds in datasets[:10]:      # show first 10
        print(f"  {libref}.{ds['TABLE']}")
    if len(datasets) > 10:
        print(f"  ... and {len(datasets) - 10} more")


if __name__ == "__main__":
    sas = connect_oda(cfgname="oda")

    try:
        verify_connection(sas)
        list_oda_datasets(sas, libref="SASHELP")
    finally:
        sas.endsas()
        print("\nSAS session closed.")
