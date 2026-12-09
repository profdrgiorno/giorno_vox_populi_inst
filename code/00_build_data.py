"""Build the two analysis files in data/ from the original downloads.

Usage:
    python code/00_build_data.py PATH_TO_VDEM_CSV_OR_ZIP PATH_TO_QOG_STD_CS_CSV

Inputs (not stored in this repository, download them yourself):
  * V-Dem Country-Year: Full+Others, version 16 (csv or the zip it comes in)
    https://www.v-dem.net/data/the-v-dem-dataset/
  * Quality of Government Standard Dataset, cross-section, January 2026
    https://www.gu.se/en/quality-government/qog-data

Outputs:
  data/vdem_panel.csv    country-year panel, 1900-2024
  data/qog_colonies.csv  former colonies with AJR settler mortality
"""
import sys
import zipfile
import pandas as pd
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # find common.py
from common import DATA

VDEM_COLS = [
    "country_name", "country_text_id", "year",
    # V-Dem indices
    "v2x_rule", "v2xcl_prpty", "v2x_corr", "v2x_polyarchy",
    # external measures distributed with V-Dem
    "e_boix_regime", "e_democracy_trans", "e_democracy_breakdowns",  # Boix-Miller-Rosato
    "e_polity2",                                                     # Polity5
    "e_wbgi_rle",                                                    # World Bank WGI rule of law
    "e_gdppc",                                                       # GDP per head (V-Dem/Fariss et al.)
    "e_regionpol_6C",
]
QOG_COLS = ["ccodealp", "cname", "ajr_settmort", "wbgi_rle",
            "wdi_gdpcappppcon2021", "ht_region", "ht_colonial"]


def read_vdem(path):
    if path.endswith(".zip"):
        z = zipfile.ZipFile(path)
        name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        with z.open(name) as f:
            return pd.read_csv(f, usecols=VDEM_COLS, low_memory=False)
    return pd.read_csv(path, usecols=VDEM_COLS, low_memory=False)


def main(vdem_path, qog_path):
    v = read_vdem(vdem_path)
    v = v[(v.year >= 1900) & (v.year <= 2024)]
    v.to_csv(DATA / "vdem_panel.csv", index=False)
    print("vdem_panel.csv", v.shape)

    q = pd.read_csv(qog_path, usecols=QOG_COLS, low_memory=False)
    q = q.dropna(subset=["ajr_settmort"])
    q.to_csv(DATA / "qog_colonies.csv", index=False)
    print("qog_colonies.csv", q.shape)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
