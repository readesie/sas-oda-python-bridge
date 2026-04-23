/* ============================================================
   04_ods_output_parsing/output_to_csv.sas

   PURPOSE : Use ODS to capture procedure output (PROC MEANS,
             PROC REG, PROC FREQ, etc.) as structured CSV and
             Excel files that Python can parse cleanly.

   Run in SAS OnDemand for Academics (ODA).
   Download output files from the ODA Files panel.
   ============================================================ */


/* ----------------------------------------------------------
   0. Sample data
   ---------------------------------------------------------- */
data work.hospital;
    input PatientID Age LOS_Days Readmit $ Department $;
    datalines;
1001 45 3 No  Cardiology
1002 67 7 Yes Cardiology
1003 55 2 No  Neurology
1004 72 5 No  Cardiology
1005 38 1 No  Orthopedics
1006 81 9 Yes Cardiology
1007 50 4 No  Neurology
1008 63 6 Yes Orthopedics
1009 44 2 No  Neurology
1010 77 8 Yes Cardiology
1011 29 1 No  Orthopedics
1012 58 5 No  Neurology
1013 70 7 Yes Cardiology
1014 41 3 No  Orthopedics
1015 65 6 No  Neurology
;
run;


/* ----------------------------------------------------------
   A. Capture PROC MEANS output as CSV using ODS
      → parse_ods_csv_python.py reads this directly
   ---------------------------------------------------------- */

%let outdir = ~/sas_exports;

ods listing close;   /* suppress the printed listing */

ods csv file="&outdir/hospital_means.csv";
proc means data=work.hospital n mean std min max maxdec=2;
    var Age LOS_Days;
    class Department;
run;
ods csv close;

%put NOTE: Means → &outdir/hospital_means.csv;


/* ----------------------------------------------------------
   B. Capture PROC FREQ as CSV
   ---------------------------------------------------------- */
ods csv file="&outdir/hospital_freq.csv";
proc freq data=work.hospital;
    tables Department * Readmit / nocum nopercent;
run;
ods csv close;

%put NOTE: Freq → &outdir/hospital_freq.csv;


/* ----------------------------------------------------------
   C. Output to Excel — multiple sheets in one workbook
   ---------------------------------------------------------- */
ods excel
    file    = "&outdir/hospital_report.xlsx"
    options (embedded_titles = "yes"
             sheet_interval  = "bygroup"
             frozen_headers  = "yes");

proc means data=work.hospital n mean std min max maxdec=2;
    title "Summary Statistics by Department";
    var Age LOS_Days;
    class Department;
run;

proc freq data=work.hospital;
    title "Readmission by Department";
    tables Department * Readmit / nocum nopercent;
run;

ods excel close;
%put NOTE: Excel → &outdir/hospital_report.xlsx;
title;


/* ----------------------------------------------------------
   D. Capture PROC REG parameter estimates as a dataset
      then export — the cleanest way to get model output
      into Python without parsing formatted text
   ---------------------------------------------------------- */
proc reg data=work.hospital noprint;
    model LOS_Days = Age;
    ods output ParameterEstimates = work.reg_params;
run;
quit;

proc export
    data    = work.reg_params
    outfile = "&outdir/hospital_reg_params.csv"
    dbms    = csv
    replace;
run;

%put NOTE: Regression params → &outdir/hospital_reg_params.csv;
ods listing;
