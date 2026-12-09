"""Section 9: the voice was also inherited.

Hypothesis: in the settler colonies, the voice itself came with the settlers, and
they fought to keep it. Test and reverse test with V-Dem's polyarchy for 1900-1919
(the earliest voice we can measure for the 76 former colonies):
  1. Does settler mortality predict the early voice?
  2. Does the early voice predict today's rule of law, holding settler mortality fixed,
     and does settler mortality still predict it, holding the early voice fixed?
  3. Does the early voice predict later voice (1950-2014)?

Output: results/inherited_voice.csv
Run after 02.
"""
import numpy as np
import pandas as pd
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # find common.py
from common import load_panel, ols, period_mean, RESULTS

v = load_panel()
A = pd.read_csv(RESULTS / "ajr_vdem_country_groups.csv").set_index("ccodealp")
A["voice0"] = period_mean(v, 1900, 1919, "v2x_polyarchy")
A["voice1"] = period_mean(v, 1950, 2014, "v2x_polyarchy")
A = A.dropna(subset=["voice0"])
z = lambda s: (s - s.mean()) / s.std()
rows = []


def add(label, outcome, s, X, names):
    t, r2, n = ols(s[outcome].values, [s[c].values for c in X], names)
    for k in names:
        rows.append(dict(model=label, outcome=outcome, regressor=k, b=t.loc[k, "b"], se=t.loc[k, "se"], t=t.loc[k, "t"], r2=r2, n=n))
    return t


A["voice0_z"] = z(A.voice0)
add("1. settler mortality -> early voice", "voice0", A, ["ajr_settmort"], ["settler_mortality"])
for yv in ["wbgi_rle", "rule1", "lgdp"]:
    s = A.dropna(subset=[yv])
    t0 = add("2a. settler mortality alone", yv, s, ["ajr_settmort"], ["settler_mortality"])
    add("2b. early voice alone", yv, s, ["voice0_z"], ["early_voice_sd"])
    t2 = add("2c. both", yv, s, ["ajr_settmort", "voice0_z"], ["settler_mortality", "early_voice_sd"])
    rows.append(dict(model="2d. share of settler-mortality slope through early voice", outcome=yv, regressor="share",
                     b=1 - t2.loc["settler_mortality", "b"] / t0.loc["settler_mortality", "b"], se=np.nan, t=np.nan, r2=np.nan, n=len(s)))
s = A.dropna(subset=["voice1"])
add("3. early voice -> later voice", "voice1", s, ["voice0", "ajr_settmort"], ["early_voice", "settler_mortality"])

R = pd.DataFrame(rows)
R.round(4).to_csv(RESULTS / "inherited_voice.csv", index=False)
print("countries:", len(A))
print(R.round(3).to_string(index=False))
print("\nhighest early voice:")
print(A.sort_values("voice0", ascending=False)[["cname", "voice0", "ajr_settmort"]].head(10).round(2).to_string())
