"""Shared helpers for the Vox Populi institutions project.

Joilson Giorno, Maringá State University (UEM).
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
for _d in (DATA, RESULTS, FIGURES):
    _d.mkdir(exist_ok=True)

INDICES = {
    "v2x_rule": "Rule of law",
    "v2xcl_prpty": "Property rights",
    "clean_corr": "Control of corruption (1 - v2x_corr)",
}


def load_panel(y0=1900, y1=2024):
    """V-Dem country-year panel with the external measures kept in data/."""
    v = pd.read_csv(DATA / "vdem_panel.csv")
    v = v[(v.year >= y0) & (v.year <= y1)].copy()
    v["clean_corr"] = 1 - v["v2x_corr"]
    v["lgdp"] = np.log(v["e_gdppc"])
    return v.sort_values(["country_text_id", "year"]).reset_index(drop=True)


def load_colonies():
    """Former colonies with AJR settler mortality (QoG Jan 2026 subset)."""
    return pd.read_csv(DATA / "qog_colonies.csv")


def ols(y, X, names):
    """OLS with an intercept and HC1 standard errors.

    Returns (table with b, se, t), R^2, n.
    """
    X = np.column_stack([np.ones(len(y))] + list(X))
    n, k = X.shape
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    XtXi = np.linalg.inv(X.T @ X)
    V = XtXi @ (X.T * (e ** 2)) @ X @ XtXi * n / (n - k)
    se = np.sqrt(np.diag(V))
    r2 = 1 - e @ e / ((y - y.mean()) @ (y - y.mean()))
    return pd.DataFrame({"b": b, "se": se, "t": b / se}, index=["const"] + names), r2, n


def period_mean(v, a, b, col):
    """Country mean of `col` over years a..b."""
    w = v[(v.year >= a) & (v.year <= b)]
    return w.groupby("country_text_id")[col].mean()


def _onsets(years, gap=5):
    """Collapse years that are at most `gap` apart into one episode (first year)."""
    out, last = [], -99
    for y in sorted(years):
        if y - last > gap:
            out.append(y)
        last = y
    return out


def episodes(v, source):
    """Democratization and autocratization onsets by country.

    source = 'polyarchy': V-Dem polyarchy rises (falls) by >= 0.2 within 5 years
             'bmr':       Boix-Miller-Rosato transitions (e_democracy_trans = 1 / -1)
             'polity':    Polity2 rises (falls) by >= 6 points within 3 years
    Returns {country: (democratization_years, autocratization_years)}.
    """
    ep = {}
    for c, g in v.groupby("country_text_id"):
        g = g.sort_values("year").set_index("year")
        if source == "polyarchy":
            s = g["v2x_polyarchy"].dropna()
            f = s.shift(-5) - s
            up, dn = f.index[f >= 0.2].tolist(), f.index[f <= -0.2].tolist()
        elif source == "bmr":
            s = g["e_democracy_trans"]
            up, dn = s.index[s == 1].tolist(), s.index[s == -1].tolist()
        elif source == "polity":
            s = g["e_polity2"].dropna()
            f = s.shift(-3) - s
            up, dn = f.index[f >= 6].tolist(), f.index[f <= -6].tolist()
        else:
            raise ValueError(source)
        ep[c] = (_onsets(up), _onsets(dn))
    return ep
