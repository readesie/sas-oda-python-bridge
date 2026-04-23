"""
03_proc_to_pandas/equivalent_pandas_stats.py

PURPOSE : Python equivalents of SAS PROC MEANS, PROC FREQ,
          and PROC REG — using the same dataset so you can
          compare outputs side by side.

REQUIRES: pip install pandas scikit-learn statsmodels tabulate
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import statsmodels.formula.api as smf


# ─────────────────────────────────────────────────────────────
# Sample data (mirrors proc_means_template.sas)
# ─────────────────────────────────────────────────────────────
data = {
    "Make"      : ["Toyota","Toyota","Toyota","Honda","Honda","Honda",
                   "Ford","Ford","Ford","BMW","BMW","BMW"],
    "Model"     : ["Camry","Corolla","RAV4","Civic","Accord","CR-V",
                   "F-150","Explorer","Mustang","3Series","5Series","X5"],
    "Type"      : ["Sedan","Sedan","SUV","Sedan","Sedan","SUV",
                   "Truck","SUV","Sports","Sedan","Sedan","SUV"],
    "MSRP"      : [24995,19395,28295,21350,27295,29050,
                   32765,36455,36120,42000,56000,65000],
    "MPG_City"  : [28,30,27,31,30,28,17,20,15,22,21,20],
    "MPG_Hwy"   : [39,41,35,40,38,34,23,28,25,32,30,26],
    "Weight"    : [3190,2590,3735,2877,3359,3337,5000,4460,3530,3307,3758,4762],
    "Cylinders" : [4,4,4,4,4,4,8,6,8,6,6,6],
}
df = pd.DataFrame(data)


# ═════════════════════════════════════════════════════════════
# A. PROC MEANS equivalent — descriptive statistics
#    SAS: proc means n mean std min max median; class Type;
# ═════════════════════════════════════════════════════════════
print("=" * 60)
print("A. Descriptive Statistics (PROC MEANS equivalent)")
print("=" * 60)

numeric_cols = ["MSRP", "MPG_City", "MPG_Hwy", "Weight"]

# Overall summary — equivalent to PROC MEANS without CLASS
print("\nOverall:")
print(df[numeric_cols].describe().round(2).T)

# By group — equivalent to CLASS Type
print("\nBy Type:")
by_type = (
    df.groupby("Type")[numeric_cols]
    .agg(["count","mean","std","min","max",
          lambda x: x.quantile(0.5)])
    .round(2)
)
by_type.columns = ["_".join(c) for c in by_type.columns]
# Rename the lambda column
by_type.columns = [c.replace("<lambda_0>", "median") for c in by_type.columns]
print(by_type.to_string())


# ═════════════════════════════════════════════════════════════
# B. PROC FREQ equivalent — frequency tables
#    SAS: tables Type / nocum; and tables Make * Type;
# ═════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("B. Frequency Tables (PROC FREQ equivalent)")
print("=" * 60)

# B1. One-way frequency — equivalent to: tables Type / nocum;
print("\nB1. Vehicle Type frequencies:")
freq_type = (
    df["Type"]
    .value_counts()
    .rename_axis("Type")
    .reset_index(name="Count")
)
freq_type["Percent"] = (freq_type["Count"] / len(df) * 100).round(1)
print(freq_type.to_string(index=False))

# B2. Cross-tab — equivalent to: tables Make * Type;
print("\nB2. Make × Type cross-tabulation:")
crosstab = pd.crosstab(df["Make"], df["Type"])
print(crosstab)


# ═════════════════════════════════════════════════════════════
# C1. PROC REG equivalent with statsmodels
#     SAS: model MSRP = MPG_City Weight Cylinders / clb;
# ═════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("C1. Linear Regression via statsmodels (PROC REG equivalent)")
print("=" * 60)

model_sm = smf.ols("MSRP ~ MPG_City + Weight + Cylinders", data=df).fit()
print(model_sm.summary())

print(f"\nR²     : {model_sm.rsquared:.4f}")
print(f"Adj R² : {model_sm.rsquared_adj:.4f}")
print(f"F-stat : {model_sm.fvalue:.2f}  (p={model_sm.f_pvalue:.4f})")

print("\nCoefficient table (mirrors SAS ParameterEstimates output):")
coef_df = pd.DataFrame({
    "Estimate"   : model_sm.params,
    "Std Error"  : model_sm.bse,
    "t Value"    : model_sm.tvalues,
    "Pr > |t|"   : model_sm.pvalues,
    "Lower 95%"  : model_sm.conf_int()[0],
    "Upper 95%"  : model_sm.conf_int()[1],
}).round(4)
print(coef_df.to_string())


# ═════════════════════════════════════════════════════════════
# C2. Same model with sklearn (prediction-focused)
# ═════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("C2. Linear Regression via sklearn")
print("=" * 60)

X = df[["MPG_City", "Weight", "Cylinders"]]
y = df["MSRP"]

lr = LinearRegression()
lr.fit(X, y)

print(f"Intercept  : {lr.intercept_:,.2f}")
for feat, coef in zip(X.columns, lr.coef_):
    print(f"  {feat:<12}: {coef:,.4f}")
print(f"R²         : {r2_score(y, lr.predict(X)):.4f}")

y_pred = lr.predict(X)
residuals = y - y_pred
print(f"\nResiduals — mean: {residuals.mean():.2f}  std: {residuals.std():.2f}")
