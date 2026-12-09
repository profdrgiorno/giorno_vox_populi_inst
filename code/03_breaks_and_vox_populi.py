"""Section 7: when the voice demands change. Structural breaks and democratic transitions.

1. Date breaks in the mean of each index, country by country (Bai-Perron 1998, 2003),
   up to 5 breaks, regimes of at least 15 years, number chosen by the LWZ criterion.
2. Ask whether large breaks (|shift| >= 0.1) fall near democratizations (upward) or
   autocratizations (downward), against random placement of each break.
   Transitions dated three ways: V-Dem polyarchy, Boix-Miller-Rosato, Polity2.
3. Timing and permanence of the breaks that follow democratization.
4. Settler mortality and today's institutions, by Vox Populi break (Table 4).

Outputs:
  results/bp_breaks.csv, results/bp_segments.csv   every dated break and regime summary
  results/breaks_vs_vox_populi.csv                 polyarchy dating (main text)
  results/robust_breaks_dating.csv                 Table 3: three datings and two windows
  results/vox_populi_rule_breaks.csv               rule-of-law breaks after democratization
  results/ajr_by_vox_break.csv                     Table 4
"""
import numpy as np
import pandas as pd
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # find common.py
from common import load_panel, load_colonies, ols, episodes, RESULTS

v = load_panel()
IDX = {"v2x_rule": "rule of law", "v2xcl_prpty": "property rights", "v2x_corr": "control of corruption"}


# ---------- 1. Bai-Perron dating by dynamic programming ----------
def bai_perron(y, h, M):
    n = len(y)
    c1 = np.concatenate([[0], np.cumsum(y)]); c2 = np.concatenate([[0], np.cumsum(y * y)])
    ssr = lambda i, j: (c2[j] - c2[i]) - (c1[j] - c1[i]) ** 2 / (j - i)
    INF = 1e18
    dp = np.full((M + 1, n + 1), INF); arg = np.zeros((M + 1, n + 1), int)
    for j in range(h, n + 1):
        dp[0, j] = ssr(0, j)
    for m in range(1, M + 1):
        for j in range((m + 1) * h, n + 1):
            best, bi = INF, -1
            for i in range(m * h, j - h + 1):
                c = dp[m - 1, i] + ssr(i, j)
                if c < best:
                    best, bi = c, i
            dp[m, j], arg[m, j] = best, bi
    res = {}
    for m in range(M + 1):
        if dp[m, n] >= INF:
            continue
        bks, j = [], n
        for mm in range(m, 0, -1):
            j = arg[mm, j]; bks.append(j)
        res[m] = (dp[m, n], sorted(bks))
    return res


def select_breaks(y, h=15, M=5):
    """Number of breaks by the modified Schwarz criterion of Liu, Wu and Zidek (1997)."""
    n = len(y); res = bai_perron(y, h, M)
    with np.errstate(divide="ignore", invalid="ignore"):
        crit = {m: np.log(s / (n - m - 1)) + (2 * m + 1) * 0.299 * np.log(n) ** 2.1 / n for m, (s, b) in res.items()}
    crit = {m: (c if np.isfinite(c) else np.inf) for m, c in crit.items()}
    m = min(crit, key=crit.get)
    return m, res[m][1]


rows, segs = [], []
for idx in IDX:
    for c, g in v.groupby("country_text_id"):
        g = g.dropna(subset=[idx]).sort_values("year")
        if len(g) < 60:
            continue
        y = g[idx].values.astype(float); yrs = g.year.values
        if idx == "v2x_corr":
            y = 1 - y                                    # higher = cleaner
        m, b = select_breaks(y)
        edges = [0] + b + [len(y)]
        means = [y[edges[k]:edges[k + 1]].mean() for k in range(len(edges) - 1)]
        for k, bi in enumerate(b):
            rows.append(dict(index=idx, country=c, break_year=int(yrs[bi]), shift=means[k + 1] - means[k],
                             before=means[k], after=means[k + 1]))
        segs.append(dict(index=idx, country=c, n=len(y), first_year=int(yrs[0]), n_breaks=m,
                         first_mean=means[0], last_mean=means[-1]))
B = pd.DataFrame(rows); S = pd.DataFrame(segs)
B.to_csv(RESULTS / "bp_breaks.csv", index=False); S.to_csv(RESULTS / "bp_segments.csv", index=False)
print(S.groupby("index").agg(countries=("country", "size"), mean_breaks=("n_breaks", "mean")).round(2))


# ---------- 2. breaks near transitions vs random placement ----------
def window_share(ep, breaks, which, lo, hi, rng, nsim=2000):
    hits, feas = [], []
    for _, r in breaks.iterrows():
        if r.country not in ep:
            continue
        ons = np.array(ep[r.country][which])
        hits.append(bool(len(ons)) and np.any((r.break_year - ons >= lo) & (r.break_year - ons <= hi)))
        sg = S[(S.country == r.country) & (S["index"] == r["index"])].iloc[0]
        feas.append((ons, sg.first_year + 15, sg.first_year + sg.n - 15))
    obs = np.mean(hits); sims = np.empty(nsim)
    for k in range(nsim):
        draws = rng.integers([f[1] for f in feas], [f[2] + 1 for f in feas])
        sims[k] = np.mean([bool(len(o)) and np.any((yb - o >= lo) & (yb - o <= hi)) for (o, a, b), yb in zip(feas, draws)])
    return len(hits), obs, sims.mean(), (sims >= obs).mean()


EP = {s: episodes(v, s) for s in ["polyarchy", "bmr", "polity"]}
for s, ep in EP.items():
    print(s, "democratizations", sum(len(e[0]) for e in ep.values()),
          "autocratizations", sum(len(e[1]) for e in ep.values()))

rng = np.random.default_rng(20261209)
out = []
for s, (lo, hi) in [("polyarchy", (-3, 7)), ("bmr", (-3, 7)), ("polity", (-3, 7)), ("bmr", (-5, 5))]:
    for idx, lab in IDX.items():
        bi = B[B["index"] == idx]
        for direction, sub, w in [("up", bi[bi["shift"] >= 0.1], 0), ("down", bi[bi["shift"] <= -0.1], 1)]:
            n, o, e, p = window_share(EP[s], sub, w, lo, hi, rng)
            out.append(dict(dating=s, window=f"{lo}..{hi}", index=lab, direction=direction, n_breaks=n,
                            share_near=o, share_random=e, ratio=o / e, p=p))
R1 = pd.DataFrame(out).round(3)
R1.to_csv(RESULTS / "robust_breaks_dating.csv", index=False)
R1[(R1.dating == "polyarchy")].to_csv(RESULTS / "breaks_vs_vox_populi.csv", index=False)
print(R1.to_string(index=False))


# ---------- 3. timing and permanence ----------
ep = EP["polyarchy"]


def nearest(r):
    ons = np.array(ep.get(r.country, ([], []))[0])
    if not len(ons):
        return np.nan
    d = r.break_year - ons
    return d[np.argmin(np.abs(d))]


for idx in IDX:
    L = B[(B["index"] == idx) & (B["shift"] >= 0.1)].apply(nearest, axis=1).dropna()
    print(idx, "upward breaks within 10 years before / after a democratization onset:",
          int(((L >= -10) & (L < 0)).sum()), "/", int(((L >= 0) & (L <= 10)).sum()))

R = B[B["index"] == "v2x_rule"].copy()
R["lag"] = R.apply(nearest, axis=1)
vox_up = R[(R["shift"] >= 0.1) & (R.lag >= -3) & (R.lag <= 7)]
rev = sum(R[(R.country == r.country) & (R.break_year > r.break_year)]["shift"].sum() <= -0.5 * r["shift"]
          for _, r in vox_up.iterrows())
print("rule-of-law breaks after democratization:", len(vox_up), "in", vox_up.country.nunique(),
      "countries; mean shift %.3f; later reversed by half or more: %d" % (vox_up["shift"].mean(), rev))
vox_up.to_csv(RESULTS / "vox_populi_rule_breaks.csv", index=False)


# ---------- 4. Table 4: settler mortality by Vox Populi break ----------
A = pd.read_csv(RESULTS / "ajr_vdem_country_groups.csv").set_index("ccodealp")
A["vox_change"] = A.index.isin(vox_up.country.unique())
rows = []
for yv in ["wbgi_rle", "lgdp", "rule1"]:
    s = A.dropna(subset=[yv])
    G = s.vox_change.astype(float).values; x = s.ajr_settmort.values - s.ajr_settmort.mean()
    t, _, _ = ols(s[yv].values, [x, G, x * G], ["sm", "g", "sxg"])
    r = {}
    for nm, sub in [("no", s[~s.vox_change]), ("yes", s[s.vox_change])]:
        tt, rr, nn = ols(sub[yv].values, [sub.ajr_settmort.values], ["sm"])
        r[nm] = (nn, tt.loc["sm", "b"], tt.loc["sm", "se"], rr)
    rows.append(dict(outcome=yv, n_no_vox_break=r["no"][0], slope_no=r["no"][1], se_no=r["no"][2], r2_no=r["no"][3],
                     n_vox_break=r["yes"][0], slope_yes=r["yes"][1], se_yes=r["yes"][2], r2_yes=r["yes"][3],
                     t_diff=t.loc["sxg", "t"]))
T4 = pd.DataFrame(rows).round(3)
T4.to_csv(RESULTS / "ajr_by_vox_break.csv", index=False)
print(T4.to_string(index=False))
print("rise in rule of law since 1900-19: Vox Populi break %.3f, none %.3f"
      % (A[A.vox_change].drule.mean(), A[~A.vox_change].drule.mean()))
