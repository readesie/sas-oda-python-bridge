/* ============================================================
   01_data_exchange/export_sas_dataset.sas
   
   PURPOSE : Export a SAS dataset to CSV and Excel formats
             so Python (pandas) can read it downstream.
   
   USAGE   : Run in SAS OnDemand for Academics (ODA).
             Output lands in your ODA home directory.
             Download via the ODA Files panel, then use
             read_sas_exports.py or the roundtrip notebook.
   ============================================================ */


/* ----------------------------------------------------------
   1. Create a sample dataset (substitute your own libref)
   ---------------------------------------------------------- */
data work.sales_data;
    input Region    $ Quarter $ Product $
          Units_Sold Revenue Discount_Pct;
    datalines;
North  Q1 WidgetA  120  14400.00 5.0
North  Q1 WidgetB   85   9350.00 3.5
North  Q2 WidgetA  134  16080.00 5.0
North  Q2 WidgetB   92  10120.00 3.5
South  Q1 WidgetA   98  11760.00 7.0
South  Q1 WidgetB  110  12100.00 4.0
South  Q2 WidgetA  115  13800.00 7.0
South  Q2 WidgetB  103  11330.00 4.0
East   Q1 WidgetA  145  17400.00 5.5
East   Q1 WidgetB   78   8580.00 2.0
East   Q2 WidgetA  158  18960.00 5.5
East   Q2 WidgetB   89   9790.00 2.0
West   Q1 WidgetA  101  12120.00 6.0
West   Q1 WidgetB   95  10450.00 3.0
West   Q2 WidgetA  118  14160.00 6.0
West   Q2 WidgetB  107  11770.00 3.0
;
run;

proc print data=work.sales_data (obs=5); run;


/* ----------------------------------------------------------
   2. Export to CSV (ODS CSV output)
   ---------------------------------------------------------- */
proc export
    data    = work.sales_data
    outfile = "~/sas_exports/sales_data.csv"
    dbms    = csv
    replace;
run;

%put NOTE: CSV written to ~/sas_exports/sales_data.csv;


/* ----------------------------------------------------------
   3. Export to Excel (.xlsx) via ODS ExcelXP / XLSX
   ---------------------------------------------------------- */
ods excel
    file    = "~/sas_exports/sales_data.xlsx"
    options (sheet_name="Sales Data"
             row_heights="15"
             frozen_headers="yes");

proc print data=work.sales_data noobs; run;

ods excel close;
%put NOTE: Excel written to ~/sas_exports/sales_data.xlsx;


/* ----------------------------------------------------------
   4. Export as a permanent SAS dataset (.sas7bdat)
      so pyreadstat can read it without a live SAS session
   ---------------------------------------------------------- */
libname exports "~/sas_exports";

data exports.sales_data;
    set work.sales_data;
run;

%put NOTE: .sas7bdat written to ~/sas_exports/sales_data.sas7bdat;


/* ----------------------------------------------------------
   5. Quick summary — confirm the data looks right
   ---------------------------------------------------------- */
proc means data=work.sales_data n mean sum min max maxdec=2;
    var Units_Sold Revenue Discount_Pct;
    class Region;
run;
