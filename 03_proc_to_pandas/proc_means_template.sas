/* ============================================================
   03_proc_to_pandas/proc_means_template.sas

   PURPOSE : Demonstrate PROC MEANS, PROC FREQ, and PROC REG
             on a common dataset so results can be compared
             side-by-side with the Python equivalents in
             equivalent_pandas_stats.py.

   Run in SAS OnDemand for Academics (ODA).
   ============================================================ */


/* ----------------------------------------------------------
   0. Sample data (same structure as the Python script)
   ---------------------------------------------------------- */
data work.cars_sample;
    input Make $ Model $ Type $ MSRP MPG_City MPG_Hwy Weight Cylinders;
    datalines;
Toyota Camry    Sedan  24995 28 39 3190 4
Toyota Corolla  Sedan  19395 30 41 2590 4
Toyota RAV4     SUV    28295 27 35 3735 4
Honda  Civic    Sedan  21350 31 40 2877 4
Honda  Accord   Sedan  27295 30 38 3359 4
Honda  CR-V     SUV    29050 28 34 3337 4
Ford   F-150    Truck  32765 17 23 5000 8
Ford   Explorer SUV    36455 20 28 4460 6
Ford   Mustang  Sports 36120 15 25 3530 8
BMW    3Series  Sedan  42000 22 32 3307 6
BMW    5Series  Sedan  56000 21 30 3758 6
BMW    X5       SUV    65000 20 26 4762 6
;
run;


/* ----------------------------------------------------------
   A. PROC MEANS — descriptive statistics
      Python equivalent: df.describe() and df.groupby().agg()
   ---------------------------------------------------------- */
title "A. Descriptive Statistics by Vehicle Type";

proc means data=work.cars_sample
    n mean std min max median maxdec=2;
    var MSRP MPG_City MPG_Hwy Weight;
    class Type;
    output out=work.means_out
        mean  = Mean_MSRP  Mean_MPG_City  Mean_MPG_Hwy  Mean_Weight
        std   = Std_MSRP   Std_MPG_City   Std_MPG_Hwy   Std_Weight
        / autoname;
run;

proc print data=work.means_out noobs; run;


/* ----------------------------------------------------------
   B. PROC FREQ — frequency tables and cross-tabs
      Python equivalent: df['col'].value_counts() and
                         pd.crosstab()
   ---------------------------------------------------------- */
title "B1. Frequency table — Vehicle Type";

proc freq data=work.cars_sample;
    tables Type / nocum;
run;

title "B2. Cross-tab — Make × Type";

proc freq data=work.cars_sample;
    tables Make * Type / norow nocol nopercent;
run;


/* ----------------------------------------------------------
   C. PROC REG — simple linear regression
      Python equivalent: sklearn LinearRegression and
                         statsmodels OLS
      Model: MSRP ~ MPG_City + Weight + Cylinders
   ---------------------------------------------------------- */
title "C. Linear Regression: MSRP ~ MPG_City + Weight + Cylinders";

proc reg data=work.cars_sample;
    model MSRP = MPG_City Weight Cylinders / clb;
    ods output ParameterEstimates = work.reg_coef
               FitStatistics      = work.reg_fit;
run;
quit;

proc print data=work.reg_coef noobs; run;
proc print data=work.reg_fit  noobs; run;

title;
