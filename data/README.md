# Data

Two analysis files, built by `code/00_build_data.py` from the original downloads.

## `vdem_panel.csv`: country-year panel, 1900–2024

Extracted from **V-Dem Country-Year: Full+Others, version 16** (Coppedge et al. 2026).

| Column | Meaning | Original source |
|---|---|---|
| `country_name`, `country_text_id`, `year` | identifiers | V-Dem |
| `v2x_rule` | rule of law index (0–1) | V-Dem |
| `v2xcl_prpty` | property rights index (0–1) | V-Dem |
| `v2x_corr` | political corruption index (0–1); the scripts use `1 - v2x_corr` as control of corruption | V-Dem |
| `v2x_polyarchy` | electoral democracy index (0–1): our measure of Vox Populi | V-Dem |
| `e_boix_regime` | democracy (1) or not (0) | Boix, Miller and Rosato (2013), via V-Dem |
| `e_democracy_trans` | transition to democracy (1), breakdown (−1) | Boix, Miller and Rosato (2013), via V-Dem |
| `e_democracy_breakdowns` | count of past breakdowns | Boix, Miller and Rosato (2013), via V-Dem |
| `e_polity2` | Polity2 score (−10 to 10) | Polity5, via V-Dem |
| `e_wbgi_rle` | rule of law estimate, from 1996 | World Bank WGI, via V-Dem |
| `e_gdppc` | GDP per head | via V-Dem |
| `e_regionpol_6C` | political region (6 categories) | V-Dem |

V-Dem data are released under a Creative Commons Attribution-ShareAlike 4.0 licence, so this extract is shared under the same licence; please cite V-Dem and the original sources above. Freedom House and Transparency International variables were left out on purpose, because their terms limit redistribution.

## `qog_colonies.csv`: former colonies with settler mortality

Extracted from the **Quality of Government Standard Dataset, cross-section, January 2026** (Dahlberg et al. 2026), rows with settler mortality only.

| Column | Meaning | Original source |
|---|---|---|
| `ccodealp`, `cname` | ISO3 code and name | QoG |
| `ajr_settmort` | log settler mortality | Acemoglu, Johnson and Robinson (2001), via QoG |
| `wbgi_rle` | rule of law estimate (latest year in QoG) | World Bank WGI |
| `wdi_gdpcappppcon2021` | GDP per head, PPP, constant 2021 dollars | World Development Indicators |
| `ht_region` | region (4 = Sub-Saharan Africa) | Hadenius and Teorell, via QoG |
| `ht_colonial` | former colonizer | Hadenius and Teorell, via QoG |

## Not included

The ICRG data used in the companion paper (Giorno and Tebaldi 2026) are licensed by the PRS Group and are not distributed here.

## Rebuilding from the original files

```
python code/00_build_data.py V-Dem-CY-FullOthers-v16_csv.zip qog_std_cs_jan26.csv
```
