"""Robustness for the 76-colony cross-section, and Vox Populi "for worse".

1. The Table 2 regressions are separate OLS fits for each group (38 + 38 countries),
   not pooled. Here we check them without relying on large-sample formulas:
   permutation test and pairs bootstrap for the difference in slopes; the pooled
   regression with a continuous interaction (no median split); how much of the AJR
   slope runs through Vox Populi; and a country-year panel with time-varying voice.
2. Downward breaks in rule of law that start while the country is a democracy
   (polyarchy >= 0.5 on average in the five years before): the voice choosing worse.

Outputs:
  results/small_n_robustness.csv
  results/vox_for_worse_breaks.csv
Run after 02 and 03.
"""
import numpy as np
import pandas as pd
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # find common.py
from common import load_panel, ols, episodes, RESULTS

v = load_panel()
A = pd.read_csv(RESULTS / "ajr_vdem_country_groups.csv").set_index("ccodealp")
w = v[(v.year >= 1950) & (v.year <= 2014)]
A["vox_mean"] = w.groupby("country_text_id").v2x_polyarchy.mean()
A["V"] = A.vox_mean > A.vox_mean.median()
rng = np.random.default_rng(20261209)
rows = []


def slope_diff(s, yv, g):
    b = []
    for k in (False, True):
        ss = s[g == k]
        X = np.c_[np.ones(len(ss)), ss.ajr_settmort]
        b.append(np.linalg.lstsq(X, ss[yv], rcond=None)[0][1])
    return b[1] - b[0]


# permutation and bootstrap for the difference in slopes (Table 2, first row)
s = A.dropna(subset=["wbgi_rle"])
obs = slope_diff(s, "wbgi_rle", s.V.values)
perm = np.array([slope_diff(s, "wbgi_rle", rng.permutation(s.V.values)) for _ in range(10000)])
bs = []
for _ in range(5000):
    ss = s.iloc[rng.integers(0, len(s), len(s))]
    if ss.V.sum() >= 5 and (~ss.V).sum() >= 5:
        bs.append(slope_diff(ss, "wbgi_rle", ss.V.values))
lo, hi = np.percentile(bs, [2.5, 97.5])
rows += [dict(test="difference in slopes (Vox Populi minus none)", outcome="wbgi_rle", estimate=obs, se=np.nan, stat=np.nan,
              note=f"permutation p = {np.mean(np.abs(perm) >= abs(obs)):.4f}; bootstrap 95% CI {lo:.3f} to {hi:.3f}")]

# pooled cross-section with a continuous interaction, and the share of the AJR slope through voice
for yv in ["wbgi_rle", "rule1", "lgdp"]:
    s = A.dropna(subset=[yv])
    x = (s.ajr_settmort - s.ajr_settmort.mean()).values
    z = ((s.vox_mean - s.vox_mean.mean()) / s.vox_mean.std()).values
    t, r2, n = ols(s[yv].values, [x, z, x * z], ["sm", "vox", "sm_x_vox"])
    for k in ["sm", "vox", "sm_x_vox"]:
        rows.append(dict(test=f"pooled, continuous interaction: {k}", outcome=yv, estimate=t.loc[k, "b"], se=t.loc[k, "se"],
                         stat=t.loc[k, "t"], note=f"n = {n}; voice standardized"))
    t0, r0, _ = ols(s[yv].values, [s.ajr_settmort.values], ["sm"])
    t1, r1, _ = ols(s[yv].values, [s.ajr_settmort.values, z], ["sm", "vox"])
    rows.append(dict(test="AJR slope alone", outcome=yv, estimate=t0.loc["sm", "b"], se=t0.loc["sm", "se"], stat=t0.loc["sm", "t"], note=f"R2 = {r0:.2f}"))
    rows.append(dict(test="AJR slope controlling for voice", outcome=yv, estimate=t1.loc["sm", "b"], se=t1.loc["sm", "se"], stat=t1.loc["sm", "t"],
                     note=f"R2 = {r1:.2f}; voice {t1.loc['vox', 'b']:.3f} ({t1.loc['vox', 'se']:.3f}); share through voice {100 * (1 - t1.loc['sm', 'b'] / t0.loc['sm', 'b']):.0f}%"))
t, _, _ = ols(A.vox_mean.values, [A.ajr_settmort.values], ["sm"])
rows.append(dict(test="settler mortality -> voice", outcome="vox_mean", estimate=t.loc["sm", "b"], se=t.loc["sm", "se"], stat=t.loc["sm", "t"], note="n = 76"))

# panel 1950-2024: V-Dem rule of law on settler mortality x lagged voice, year effects, clustered by country
P = v[(v.year >= 1950) & (v.year <= 2024)][["country_text_id", "year", "v2x_rule", "v2x_polyarchy"]].copy()
P["vox_l5"] = P.groupby("country_text_id").v2x_polyarchy.transform(lambda q: q.shift(1).rolling(5).mean())
P = P.merge(A[["ajr_settmort"]], left_on="country_text_id", right_index=True).dropna()
P["x"] = P.ajr_settmort - P.ajr_settmort.mean(); P["z"] = P.vox_l5 - P.vox_l5.mean(); P["xz"] = P.x * P.z
for c in ["v2x_rule", "x", "z", "xz"]:
    P[c + "_d"] = P[c] - P.groupby("year")[c].transform("mean")
X = P[["x_d", "z_d", "xz_d"]].values; y = P["v2x_rule_d"].values
XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; e = y - X @ b
S = sum(np.outer(X[i].T @ e[i], X[i].T @ e[i]) for i in P.groupby("country_text_id").indices.values())
G = P.country_text_id.nunique(); se = np.sqrt(np.diag(XtXi @ S @ XtXi * G / (G - 1)))
for k, bb, sk in zip(["settler mortality", "voice (lagged 5-year polyarchy)", "settler mortality x voice"], b, se):
    rows.append(dict(test=f"panel 1950-2024: {k}", outcome="v2x_rule", estimate=bb, se=sk, stat=bb / sk,
                     note=f"{len(P)} country-years, {G} countries, year effects, clustered by country"))
# the six countries with settler-mortality values in QoG that were never colonized
NEVER = ["FRA", "GBR", "CHN", "THA", "ETH", "AFG"]
C = A[~A.index.isin(NEVER)].copy()
C["V"] = C.vox_mean > C.vox_mean.median()
for k, lab in [(False, "no Vox Populi"), (True, "Vox Populi")]:
    ss = C[C.V == k]
    t, r2, n = ols(ss.wbgi_rle.values, [ss.ajr_settmort.values], ["sm"])
    rows.append(dict(test=f"70 former colonies only: {lab} slope", outcome="wbgi_rle", estimate=t.loc["sm", "b"], se=t.loc["sm", "se"],
                     stat=t.loc["sm", "t"], note=f"n = {n}; R2 = {r2:.2f}; drops {', '.join(NEVER)}"))
x = (C.ajr_settmort - C.ajr_settmort.mean()).values; G = C.V.astype(float).values
t, _, _ = ols(C.wbgi_rle.values, [x, G, x * G], ["sm", "g", "sxg"])
rows.append(dict(test="70 former colonies only: difference in slopes", outcome="wbgi_rle", estimate=t.loc["sxg", "b"], se=t.loc["sxg", "se"], stat=t.loc["sxg", "t"], note="n = 70"))
t0, _, _ = ols(C.wbgi_rle.values, [C.ajr_settmort.values], ["sm"])
zz = ((C.vox_mean - C.vox_mean.mean()) / C.vox_mean.std()).values
t1, _, _ = ols(C.wbgi_rle.values, [C.ajr_settmort.values, zz], ["sm", "vox"])
rows.append(dict(test="70 former colonies only: AJR slope controlling for voice", outcome="wbgi_rle", estimate=t1.loc["sm", "b"], se=t1.loc["sm", "se"], stat=t1.loc["sm", "t"],
                 note=f"AJR slope alone {t0.loc['sm', 'b']:.3f}; share through voice {100 * (1 - t1.loc['sm', 'b'] / t0.loc['sm', 'b']):.0f}%"))
vb = pd.read_csv(RESULTS / "vox_populi_rule_breaks.csv").country.unique()
C["vb"] = C.index.isin(vb)
for k, lab in [(False, "no Vox Populi break"), (True, "Vox Populi break")]:
    ss = C[C.vb == k]
    t, r2, n = ols(ss.wbgi_rle.values, [ss.ajr_settmort.values], ["sm"])
    rows.append(dict(test=f"70 former colonies only: {lab} slope", outcome="wbgi_rle", estimate=t.loc["sm", "b"], se=t.loc["sm", "se"], stat=t.loc["sm", "t"], note=f"n = {n}; R2 = {r2:.2f}"))

R = pd.DataFrame(rows)
R.round(4).to_csv(RESULTS / "small_n_robustness.csv", index=False)
print(R.round(3).to_string(index=False))

# Vox Populi for worse
B = pd.read_csv(RESULTS / "bp_breaks.csv")
B = B[(B["index"] == "v2x_rule") & (B["shift"] <= -0.1)]
ep_b, ep_p = episodes(v, "bmr"), episodes(v, "polyarchy")
poly = v.set_index(["country_text_id", "year"]).v2x_polyarchy
out = []
for _, r in B.iterrows():
    pre = np.array([poly.get((r.country, yy), np.nan) for yy in range(r.break_year - 5, r.break_year)])
    m = np.nanmean(pre) if np.isfinite(pre).any() else np.nan
    aut = ep_b.get(r.country, ([], []))[1] + ep_p.get(r.country, ([], []))[1]
    out.append(dict(country=r.country, break_year=r.break_year, shift=round(r["shift"], 3),
                    polyarchy_5y_before=round(m, 2) if np.isfinite(m) else np.nan,
                    democratic_before=bool(np.isfinite(m) and m >= 0.5),
                    autocratization_within_3_before_7_after=any(-3 <= r.break_year - o <= 7 for o in aut)))
D = pd.DataFrame(out)
D[D.democratic_before].sort_values("break_year").to_csv(RESULTS / "vox_for_worse_breaks.csv", index=False)
print("downward rule-of-law breaks:", len(D), "| starting under democracy:", int(D.democratic_before.sum()))
print(D[D.democratic_before].sort_values("break_year").to_string(index=False))
