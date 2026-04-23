/* ============================================================
   05_powerbi_ready/prepare_export.sas

   PURPOSE : Shape and export data from SAS ODA in the flat,
             denormalised format that Power BI Desktop and
             the Power BI Service consume most efficiently.

   Best practices applied:
     - Single flat export (no joins needed in Power BI)
     - Clean column names (no spaces, consistent case)
     - Dates formatted as ISO 8601 (YYYY-MM-DD)
     - Numeric precision locked before export
     - A separate dimension table for Power BI relationships

   Run in SAS OnDemand for Academics (ODA).
   ============================================================ */

%let outdir = ~/sas_exports;


/* ----------------------------------------------------------
   0. Source data — simulate a multi-table scenario
   ---------------------------------------------------------- */
data work.orders;
    input OrderID CustomerID ProductID OrderDate :yymmdd10.
          Quantity UnitPrice DiscountPct;
    format OrderDate yymmdd10.;
    datalines;
1001 C01 P01 2024-01-05 10 29.99 5.0
1002 C02 P02 2024-01-12  5 49.99 0.0
1003 C01 P03 2024-02-03 20 12.50 10.0
1004 C03 P01 2024-02-14  3 29.99 5.0
1005 C04 P02 2024-03-01  8 49.99 0.0
1006 C02 P04 2024-03-18 15 8.75  0.0
1007 C05 P01 2024-04-02  6 29.99 5.0
1008 C03 P03 2024-04-22 12 12.50 10.0
1009 C01 P04 2024-05-07 25 8.75  0.0
1010 C05 P02 2024-05-19  2 49.99 0.0
;
run;

data work.customers;
    input CustomerID $ Name $ Region $ Segment $;
    datalines;
C01 AcmeCorp    East   Enterprise
C02 BlueSky     West   SMB
C03 Cornerstone South  Enterprise
C04 DigiFlow    North  Startup
C05 EdgeTech    West   SMB
;
run;

data work.products;
    input ProductID $ ProductName $ Category $;
    datalines;
P01 WidgetAlpha  Hardware
P02 WidgetBeta   Hardware
P03 ServiceBasic Software
P04 ServicePro   Software
;
run;


/* ----------------------------------------------------------
   1. Build flat fact table (denormalise for Power BI)
      Power BI star schema: one clean fact table,
      separate dimension tables for slicers/filters.
   ---------------------------------------------------------- */
proc sql;
    create table work.fact_orders as
    select
        o.OrderID,
        o.CustomerID,
        c.Name          as CustomerName,
        c.Region,
        c.Segment,
        o.ProductID,
        p.ProductName,
        p.Category      as ProductCategory,

        /* ISO 8601 date string — Power BI auto-detects this */
        put(o.OrderDate, yymmddd10.) as OrderDate length=10,

        /* Derived date parts for Power BI time intelligence */
        year(o.OrderDate)            as OrderYear,
        month(o.OrderDate)           as OrderMonth,
        qtr(o.OrderDate)             as OrderQuarter,

        o.Quantity,
        o.UnitPrice,
        o.DiscountPct,

        /* Pre-calculated measures */
        round(o.Quantity * o.UnitPrice, 0.01)                      as GrossRevenue,
        round(o.Quantity * o.UnitPrice * (1 - o.DiscountPct/100), 0.01)
                                                                    as NetRevenue,
        round(o.Quantity * o.UnitPrice * (o.DiscountPct/100), 0.01) as DiscountAmount

    from work.orders     as o
    left join work.customers as c on o.CustomerID = c.CustomerID
    left join work.products  as p on o.ProductID  = p.ProductID
    order by o.OrderDate, o.OrderID;
quit;

proc print data=work.fact_orders noobs; run;


/* ----------------------------------------------------------
   2. Export fact table → Power BI can load this directly
   ---------------------------------------------------------- */
proc export
    data    = work.fact_orders
    outfile = "&outdir/fact_orders_powerbi.csv"
    dbms    = csv
    replace;
run;
%put NOTE: Fact table → &outdir/fact_orders_powerbi.csv;


/* ----------------------------------------------------------
   3. Export dimension tables (optional — for star schema)
   ---------------------------------------------------------- */
%macro export_dim(ds, outfile);
    proc export
        data    = work.&ds
        outfile = "&outdir/&outfile"
        dbms    = csv replace;
    run;
    %put NOTE: Dim table → &outdir/&outfile;
%mend;

%export_dim(customers, dim_customers.csv);
%export_dim(products,  dim_products.csv);


/* ----------------------------------------------------------
   4. Date dimension — Power BI time intelligence
      requires a dedicated date table
   ---------------------------------------------------------- */
data work.dim_date;
    do d = '01JAN2024'd to '31DEC2024'd;
        DateKey    = put(d, yymmddd10.);   /* YYYY-MM-DD */
        Year       = year(d);
        Quarter    = qtr(d);
        Month      = month(d);
        MonthName  = put(d, monname3.);
        WeekDay    = put(d, downame3.);
        IsWeekend  = (weekday(d) in (1,7));
        output;
    end;
    format d yymmddd10.;
    drop d;
run;

proc export
    data    = work.dim_date
    outfile = "&outdir/dim_date.csv"
    dbms    = csv replace;
run;
%put NOTE: Date dim → &outdir/dim_date.csv;
