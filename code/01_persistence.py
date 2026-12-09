"""Section 5: a century of persistence. Shocks fade, a level remains.

Outputs:
  results/vdem_persistence_ar2.csv          AR(2) persistence by index and period (Table 1)
  results/vdem_cips.csv                     Pesaran (2007) CIPS panel unit-root test
  results/vdem_initial_conditions_decay.csv correlation of each decade with the 1900s level
  figures/vdem_initial_conditions_decay.png
"""
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # find common.py
from common import load_panel, INDICES, RESULTS, FIGURES

v = load_panel().rename(columns={"country_text_id": "code"})


# ---------- AR(2) with country and year effects ----------
def twoway(d, cols, it=300):
    """Remove country and year means by alternating projections."""
    d = d.copy()
    for _ in range(it):
        for by in ("code", "year"):
            for x in cols:
                d[x] = d[x] - d.groupby(by)[x].transform("mean")
    return d


def halflife(r1, r2, H=500):
    x = [1.0, r1]
    for _ in range(2, H):
        x.append(r1 * x[-1] + r2 * x[-2])
    k = np.where(np.abs(np.array(x)) <= 0.5)[0]
    return int(k[0]) if len(k) else np.inf


def ar2(df, var, y0, y1):
    d = df[(df.year >= y0) & (df.year <= y1)][["code", "year", var]].dropna().copy()
    g = d.groupby("code")
    ok1 = g.year.shift(1) == d.year - 1
    ok2 = g.year.shift(2) == d.year - 2
    d["l1"] = np.where(ok1, g[var].shift(1), np.nan)
    d["l2"] = np.where(ok2, g[var].shift(2), np.nan)
    d = twoway(d.dropna(subset=["l1", "l2"]), [var, "l1", "l2"])
    X, y = d[["l1", "l2"]].values, d[var].values
    A = np.linalg.inv(X.T @ X)
    b = A @ X.T @ y
    u = y - X @ b
    S = sum(np.outer(X[i].T @ u[i], X[i].T @ u[i]) for i in d.groupby("code").indices.values())
    V = A @ S @ A                                  # clustered by country
    s, se = b.sum(), np.sqrt(V.sum())
    z = (s - 1) / se
    Tbar = len(d) / d.code.nunique()
    return dict(var=var, period=f"{y0}-{y1}", N=len(d), countries=d.code.nunique(), T_avg=round(Tbar, 1),
                rho1=b[0], rho2=b[1], se_rho2=np.sqrt(V[1, 1]), rho_sum=s, se_sum=se, z_rho_eq_1=z,
                p=2 * (1 - stats.norm.cdf(abs(z))), half_life=halflife(b[0], b[1]),
                nickell_bias_approx=-(1 + s) / Tbar)


rows = [ar2(v, var, a, b) for var in INDICES for a, b in [(1900, 2024), (1900, 1949), (1950, 1999), (2000, 2024)]]
A = pd.DataFrame(rows)
A.to_csv(RESULTS / "vdem_persistence_ar2.csv", index=False)
print(A[["var", "period", "countries", "rho_sum", "se_sum", "rho2", "half_life"]].round(3).to_string(index=False))


# ---------- CIPS (Pesaran 2007) with simulated critical values ----------
def cadf_tbar(Y):
    N, T = Y.shape
    yb = Y.mean(0); dY = np.diff(Y, axis=1); dyb = np.diff(yb); ts = []
    for i in range(N):
        y, dy = Y[i], dY[i]
        Xr = np.c_[np.ones(T - 2), y[1:-1], yb[1:-1], dyb[1:], dyb[:-1], dy[:-1]]
        yy = dy[1:]
        if np.linalg.matrix_rank(Xr) < Xr.shape[1]:   # flat series: skipped
            continue
        b = np.linalg.lstsq(Xr, yy, rcond=None)[0]; u = yy - Xr @ b
        V = (u @ u / (len(yy) - Xr.shape[1])) * np.linalg.inv(Xr.T @ Xr)
        ts.append(b[1] / np.sqrt(V[1, 1]))
    ts = np.clip(ts, -6.19, 2.61)                    # truncation as in Pesaran (2007)
    return np.mean(ts), len(ts)


rng = np.random.default_rng(20261209)
out = []
for var, lab in INDICES.items():
    Y = v.pivot(index="code", columns="year", values=var).loc[:, 1900:2024].dropna().values
    cips, n_used = cadf_tbar(Y)
    sims = [cadf_tbar(np.cumsum(rng.standard_normal((n_used, Y.shape[1])), axis=1))[0] for _ in range(200)]
    cv = np.percentile(sims, [1, 5, 10])
    out.append(dict(var=lab, countries=n_used, T=Y.shape[1], CIPS=cips, cv1=cv[0], cv5=cv[1], cv10=cv[2],
                    p_sim=np.mean(np.array(sims) <= cips)))
C = pd.DataFrame(out)
C.to_csv(RESULTS / "vdem_cips.csv", index=False)
print(C.round(3).to_string(index=False))


# ---------- decay of initial conditions ----------
v["decade"] = (v.year // 10) * 10
D = v.groupby(["code", "decade"])[list(INDICES)].mean().reset_index()
res = []
for var, lab in INDICES.items():
    W = D.pivot(index="code", columns="decade", values=var).loc[:, 1900:2020].dropna()
    x = W[1900].values
    X = np.c_[np.ones(len(x)), (x - x.mean()) / x.std()]
    for d in W.columns:
        y = W[d].values; ys = (y - y.mean()) / y.std()
        b = np.linalg.lstsq(X, ys, rcond=None)[0]; u = ys - X @ b
        Vh = (X * u[:, None] ** 2).T @ X; Ai = np.linalg.inv(X.T @ X)
        se = np.sqrt((Ai @ Vh @ Ai)[1, 1] * len(y) / (len(y) - 2))
        res.append(dict(var=lab, decade=d, countries=len(y), beta=b[1], se=se, R2=1 - u @ u / (ys @ ys)))
R = pd.DataFrame(res)
R.to_csv(RESULTS / "vdem_initial_conditions_decay.csv", index=False)
print(R.pivot(index="decade", columns="var", values="beta").round(3).to_string())

plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
cols = {"Rule of law": "#2b6cb0", "Property rights": "#c05621",
        "Control of corruption (1 - v2x_corr)": "#2f855a"}
lab = {"Rule of law": "Rule of law", "Property rights": "Property\nrights",
       "Control of corruption (1 - v2x_corr)": "Corruption\ncontrol"}
yrs = np.arange(1900, 2021, 10)
labpos = {"Rule of law": 0.73, "Property rights": 0.625, "Control of corruption (1 - v2x_corr)": 0.475}  # placed by hand
fig, ax = plt.subplots(figsize=(3.4, 2.6))
ax.plot(yrs, 0.966 ** (yrs - 1900), ls="--", lw=0.9, color="0.6")
ax.text(1908, 0.025, "shocks only,\none common mean", fontsize=7, color="0.45")
for k, c in cols.items():
    s = R[R["var"] == k].sort_values("decade")
    ax.fill_between(s.decade, s.beta - 1.96 * s.se, s.beta + 1.96 * s.se, color=c, alpha=0.16, lw=0)
    ax.plot(s.decade, s.beta, color=c, lw=1.3, marker="o", ms=2.2)
    ax.text(2024, labpos[k], lab[k], color=c, fontsize=7, va="center")
ax.set_ylim(0, 1.05); ax.set_xlabel("Decade"); ax.set_ylabel("Correlation with the\ncountry's 1900s level")
ax.set_title("History fades, then a country level remains", loc="left", fontsize=8)
fig.savefig(FIGURES / "vdem_initial_conditions_decay.png", dpi=300, bbox_inches="tight")
plt.close(fig)
