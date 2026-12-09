"""Section 7.3 and Section 8: event study around democratic transitions.

Local-projection difference-in-differences (Dube, Girardi, Jorda and Taylor 2023):
    y(i,t+h) - y(i,t-1) = beta_h * D(i,t) + year effect + error,   h = -10..15
D(i,t) = 1 in the year of a Boix-Miller-Rosato democratic transition.
Controls: country-years that stay autocratic (BMR) over the whole window.
Transitions are kept whatever happens later. Standard errors clustered by country.

Outputs:
  results/event_study_democratization.csv
  figures/event_study_rule_of_law.png      (Figure 1)
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # find common.py
from common import load_panel, RESULTS, FIGURES

vx = load_panel()
Dm = vx.pivot(index="country_text_id", columns="year", values="e_boix_regime")
T = vx.pivot(index="country_text_id", columns="year", values="e_democracy_trans")


def lpdid(yvar, years, H=range(-10, 16)):
    Y = vx.pivot(index="country_text_id", columns="year", values=yvar)
    res = []
    for h in H:
        rows = []
        for t in Y.columns:
            if t < years[0] or t > years[1] or (t - 1 not in Y.columns) or (t + h not in Y.columns):
                continue
            dy = Y[t + h] - Y[t - 1]
            lo, hi = min(t + h, t - 1), max(t + h, t)
            span = [y for y in range(lo - 1, hi + 1) if y in Dm.columns]
            treat = T[t] == 1
            ctrl = (Dm[span] == 0).all(axis=1) & Dm[span].notna().all(axis=1)
            for c in Y.index[(treat | ctrl) & dy.notna()]:
                rows.append((c, t, dy[c], 1.0 if treat[c] else 0.0))
        d = pd.DataFrame(rows, columns=["c", "t", "dy", "D"])
        if d.D.sum() < 5:
            res.append(dict(h=h, b=np.nan, se=np.nan, n_treat=int(d.D.sum()), n=len(d)))
            continue
        d["dyd"] = d.dy - d.groupby("t").dy.transform("mean")      # year effects
        d["Dd"] = d.D - d.groupby("t").D.transform("mean")
        b = (d.Dd * d.dyd).sum() / (d.Dd ** 2).sum()
        e = d.dyd - b * d.Dd
        g = (d.Dd * e).groupby(d.c).sum(); G = len(g)
        V = (g ** 2).sum() / ((d.Dd ** 2).sum() ** 2) * G / (G - 1)
        res.append(dict(h=h, b=b, se=np.sqrt(V), n_treat=int(d.D.sum()), n=len(d)))
    return pd.DataFrame(res).assign(outcome=yvar)


specs = [("v2x_rule", (1900, 2024)), ("v2xcl_prpty", (1900, 2024)), ("clean_corr", (1900, 2024)),
         ("e_wbgi_rle", (1997, 2022)), ("lgdp", (1900, 2019))]
E = pd.concat([lpdid(y, yr) for y, yr in specs])
E.round(4).to_csv(RESULTS / "event_study_democratization.csv", index=False)
print(E[E.h.isin([-5, 0, 2, 5, 10, 15])].round(3).to_string(index=False))

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.8))
panels = [("v2x_rule", "V-Dem: a jump that stays", "Change in rule of law (0–1 index)"),
          ("e_wbgi_rle", "World Bank, from 1996: same direction", "Change in rule of law (z-score)")]
for ax, (yv, title, yl), L in zip(axs, panels, "ab"):
    d = E[(E.outcome == yv) & E.b.notna()]
    if yv == "e_wbgi_rle":
        d = d[d.n_treat >= 15]
    ax.axhline(0, color="0.6", lw=0.6); ax.axvline(-0.5, color="0.6", lw=0.6, ls=":")
    ax.fill_between(d.h, d.b - 1.96 * d.se, d.b + 1.96 * d.se, color="#2b6cb0", alpha=0.18, lw=0)
    ax.plot(d.h, d.b, "-o", color="#2b6cb0", ms=2.5, lw=1.2)
    ax.set_title(title, loc="left"); ax.set_xlabel("Years since democratic transition"); ax.set_ylabel(yl)
    ax.text(-0.18, 1.02, L, transform=ax.transAxes, fontweight="bold", fontsize=10)
    ax.margins(0.04)
fig.tight_layout(w_pad=2.5)
fig.savefig(FIGURES / "event_study_rule_of_law.png", dpi=300, bbox_inches="tight")
plt.close(fig)
