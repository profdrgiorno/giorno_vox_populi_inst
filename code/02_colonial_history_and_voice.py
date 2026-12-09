"""Section 6: where is colonial history still binding?

Settler mortality (AJR 2001) against today's institutions in 76 former colonies,
split by Vox Populi (democratic experience 1950-2014), by institutional change
since 1900-1919, and by region.

Outputs:
  results/ajr_vdem_country_groups.csv  country-level data with every group flag
  results/ajr_slopes_by_group.csv      slopes by change group and region
  results/ajr_changers_interaction.csv four ways of defining "changers", with difference tests
  results/ajr_by_vox_populi.csv        Table 2: slopes by Vox Populi
"""
import numpy as np
import pandas as pd
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # find common.py
from common import load_panel, load_colonies, ols, period_mean, RESULTS

v = load_panel()
q = load_colonies().set_index("ccodealp")

d = pd.DataFrame({
    "prop0": period_mean(v, 1900, 1919, "v2xcl_prpty"), "prop1": period_mean(v, 2015, 2024, "v2xcl_prpty"),
    "rule0": period_mean(v, 1900, 1919, "v2x_rule"), "rule1": period_mean(v, 2015, 2024, "v2x_rule"),
})
d["dprop"], d["drule"] = d.prop1 - d.prop0, d.rule1 - d.rule0
A = q.join(d, how="left").dropna(subset=["ajr_settmort", "prop0", "prop1", "wbgi_rle"]).copy()
A["lgdp"] = np.log(A["wdi_gdpcappppcon2021"])
A["SSA"] = A.ht_region == 4                     # QoG region 4: Sub-Saharan Africa
print("former colonies:", len(A))

# change groups: raw rise above the median, and rise beyond what the 1900s level predicts
for c in ["prop", "rule"]:
    A["chg_" + c] = A["d" + c] > A["d" + c].median()
    t, _, _ = ols(A[c + "1"].values, [A[c + "0"].values], ["x0"])
    res = A[c + "1"] - (t.loc["const", "b"] + t.loc["x0", "b"] * A[c + "0"])
    A["rchg_" + c] = res > res.median()

# Vox Populi: democratic experience 1950-2014
w = v[(v.year >= 1950) & (v.year <= 2014)]
A["vox_mean"] = w.groupby("country_text_id").v2x_polyarchy.mean()
A["vox_years"] = w.assign(dm=w.v2x_polyarchy >= 0.5).groupby("country_text_id").dm.sum()


def slope(sub, yv):
    s = sub.dropna(subset=[yv])
    t, r2, n = ols(s[yv].values, [s.ajr_settmort.values], ["sm"])
    return n, t.loc["sm", "b"], t.loc["sm", "se"], r2


def diff_test(s, flag, yv):
    s = s.dropna(subset=[yv])
    G = s[flag].astype(float).values
    x = s.ajr_settmort.values - s.ajr_settmort.mean()
    t, _, _ = ols(s[yv].values, [x, G, x * G], ["sm", "g", "sxg"])
    return t.loc["sxg"]


# slopes by group
rows = []
groups = [("all", A), ("changers (property, above-median rise)", A[A.chg_prop]),
          ("non-changers (property)", A[~A.chg_prop]), ("changers (rule of law)", A[A.chg_rule]),
          ("non-changers (rule of law)", A[~A.chg_rule]), ("Sub-Saharan Africa", A[A.SSA]),
          ("rest of former colonies", A[~A.SSA])]
for yv in ["wbgi_rle", "lgdp", "prop1", "prop0"]:
    for lab, sub in groups:
        n, b, se, r2 = slope(sub, yv)
        rows.append(dict(sample=lab, outcome=yv, n=n, slope=b, se=se, r2=r2))
pd.DataFrame(rows).round(4).to_csv(RESULTS / "ajr_slopes_by_group.csv", index=False)

# four definitions of changers
rows = []
for g, lab in [("chg_prop", "raw rise, property rights"), ("chg_rule", "raw rise, rule of law"),
               ("rchg_prop", "rise beyond 1900s-level prediction, property"),
               ("rchg_rule", "rise beyond 1900s-level prediction, rule of law")]:
    for yv in ["wbgi_rle", "lgdp"]:
        n0, b0, se0, _ = slope(A[~A[g]], yv)
        dt = diff_test(A, g, yv)
        rows.append(dict(split=lab, outcome=yv, n=len(A.dropna(subset=[yv])), slope_nonchangers=b0, se_non=se0,
                         slope_changers=b0 + dt.b, diff=dt.b, se_diff=dt.se, t_diff=dt.t))
pd.DataFrame(rows).round(3).to_csv(RESULTS / "ajr_changers_interaction.csv", index=False)

# Table 2: by Vox Populi
rows = []
for g, lab in [("vox_mean", "mean polyarchy 1950-2014 above median"),
               ("vox_years", "years of electoral democracy 1950-2014 above median")]:
    A["V"] = A[g] > A[g].median()
    for yv in ["wbgi_rle", "lgdp"]:
        a = slope(A[~A.V], yv); b = slope(A[A.V], yv); dt = diff_test(A, "V", yv)
        rows.append(dict(split=lab, outcome=yv, n_novox=a[0], slope_novox=a[1], se_novox=a[2], r2_novox=a[3],
                         n_vox=b[0], slope_vox=b[1], se_vox=b[2], r2_vox=b[3],
                         diff=dt.b, se_diff=dt.se, t_diff=dt.t))
T2 = pd.DataFrame(rows).round(3)
T2.to_csv(RESULTS / "ajr_by_vox_populi.csv", index=False)
print(T2.to_string(index=False))

A["V"] = A.vox_mean > A.vox_mean.median()
for k, sub in A.groupby("V"):
    print("Vox Populi" if k else "No Vox Populi",
          "| corr(rule 1900-19, rule 2015-24) = %.2f" % np.corrcoef(sub.rule0, sub.rule1)[0, 1],
          "| mean log settler mortality = %.2f" % sub.ajr_settmort.mean(),
          "| SSA countries =", int(sub.SSA.sum()))
print("corr(settler mortality, democratic experience) = %.2f" % A[["ajr_settmort", "vox_mean"]].corr().iloc[0, 1])

A.drop(columns="V").reset_index().rename(columns={"index": "ccodealp"}).round(4).to_csv(
    RESULTS / "ajr_vdem_country_groups.csv", index=False)
