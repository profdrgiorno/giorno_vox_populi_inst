# Institutions Are Kept, Not Inherited: Vox Populi and the Persistence of Colonial History

**Joilson Giorno**, Graduate Program in Economics, Maringá State University (UEM), Brazil  
*Working paper in progress, version 3 (v3), December 2026.*

---

## The question

Why do some former colonies still carry the institutions their colonial past gave them, while others do not?

Acemoglu, Johnson and Robinson (2001) answer that history sets institutions and institutions persist. This project asks *who keeps them in place*. Our answer: **institutions persist where Vox Populi, the voice of the people, keeps them, and they change where Vox Populi demands change.** We do not stand apart from AJR. We explain when their result holds and when it does not.

**Why "Vox Populi"?** The name comes from Francis Galton's 1907 letter in *Nature*: 787 visitors to a Plymouth fair guessed the weight of an ox, and the middle guess, the voice of the people, missed by less than one percent. Galton asked whether the people judge well; we ask whether the people's voice keeps or changes the institutions they inherited.

**The larger theory.** This paper tests the first link of a dynamic theory: *Vox Populi → institutions → ERRI (the return set by institutions) → trend (growth miracles or traps) → true cycle → asset prices*, with a feedback: once entrepreneurship crosses a threshold, entrepreneurs add one more voice to Vox Populi. The ERRI link is the companion paper with E. Tebaldi; the trend and cycle links are the true-cycles work with M. H. P. A. Giorno.

## Main results so far

**1. Institutions are persistent, but not a unit root.** Over a century of V-Dem data (183 countries, 1900–2024), the sum of the two autoregressive coefficients is 0.966 for rule of law, 0.971 for property rights and 0.977 for control of corruption. All are significantly below one, so shocks fade, with half-lives of 22 to 31 years. A country level remains: the correlation between institutions in the 1900s and the 2020s is still 0.55–0.69.

**2. Colonial history binds only where there is a voice.** In 76 former colonies:

| Today's rule of law (World Bank) on log settler mortality | Slope | R² |
|---|---|---|
| No Vox Populi (below-median democratic experience, 1950–2014) | −0.02 (0.07) | 0.00 |
| Vox Populi (above-median democratic experience) | −0.44 (0.09) | 0.32 |

**3. When the voice demands change, institutions break.** Breaks in each country's institutions were dated with Bai–Perron. Upward breaks in rule of law fall near a democratic transition 36–53% of the time, against 12–16% if placed at random. This holds with transitions dated by V-Dem, Boix–Miller–Rosato or Polity.

**4. The change lasts.** In an event study (local-projection difference-in-differences around 140 transitions), rule of law jumps by 0.075 in the transition year and is still 0.077 higher fifteen years later. The World Bank's measure moves the same way.

**5. Change erases colonial history.** Where voters broke with their institutional past, settler mortality explains 9% of today's rule of law, against 52% where they did not.

**6. Colonial history persists through the voice.** About 62% of the relation between settler mortality and today's rule of law runs through democratic experience. Where inherited institutions were the desired ones (the United States, Canada), the voice kept them; where they were not, it changed them, mostly for better, sometimes for worse (Germany 1930, Venezuela 2000, Hungary and Turkey 2010).

**7. The voice itself was inherited.** Polyarchy in 1900–1919 (New Zealand, Australia, Canada, the United States at the top) carries about half of the link between settler mortality and today's rule of law, and it predicts democratic experience after 1950. Next test: *imported voice*, the democracy of the settlers' home countries weighted by how many settlers came (see `docs/NEXT_STEPS.md`).

**8. Income has not caught up yet.** GDP per head shows no significant rise within fifteen years. Institutions move first, and income follows through investment (see the companion ERRI paper).

![Rule of law around democratic transitions](figures/event_study_rule_of_law.png)

## What is not yet proven

- **Causality.** Rule of law starts rising before the formal transition, so transitions are not random. Next step: regional democratization waves as an instrument (Acemoglu, Naidu, Restrepo and Robinson 2019).
- **Democracy and colonial history.** Democratic experience is correlated with settler mortality (−0.56).
- **Land in Africa.** Customary land tenure needs its own data; V-Dem's property-rights index does not measure it.

## Repository

| Folder | Contents |
|---|---|
| `paper/` | the draft, version 3: `Giorno_Vox_Populi_Institutions_v3.tex` (one self-contained file) and `.pdf` |
| `data/` | the two analysis files and their documentation (`data/README.md`) |
| `code/` | the Python scripts, in the order they run |
| `results/` | every table, as CSV |
| `figures/` | the figures |

### Code

| Script | Paper section | What it does |
|---|---|---|
| `code/common.py` | — | paths, data loading, OLS with HC1 errors, dating of transitions |
| `code/00_build_data.py` | 4 | builds `data/` from the original V-Dem and QoG downloads |
| `code/01_persistence.py` | 5, Table 1 | AR(2) persistence, CIPS unit-root test, decay of initial conditions |
| `code/02_colonial_history_and_voice.py` | 6, Table 2 | settler mortality and today's institutions, by Vox Populi, change and region |
| `code/03_breaks_and_vox_populi.py` | 7, Tables 5–6 | Bai–Perron breaks, breaks near transitions, permanence, settler mortality by Vox Populi break |
| `code/04_event_study.py` | 7.3, 8, Figure 1 | local-projection difference-in-differences around democratic transitions |
| `code/06_inherited_voice.py` | 6.2, Table 4 | the inherited voice: settler mortality, polyarchy in 1900–1919, and today's rule of law |
| `code/05_small_n_and_voice_for_worse.py` | 6.1, 7.5, Tables 3 and 7 | small-sample checks (permutation, bootstrap, continuous interaction, panel, share of the AJR slope through voice) and downward breaks that begin under democracy |

### How to run

Requires Python 3.9 or later with `numpy`, `pandas`, `scipy` and `matplotlib`.

```bash
pip install numpy pandas scipy matplotlib
python code/02_colonial_history_and_voice.py
python code/03_breaks_and_vox_populi.py      # uses results from 02
python code/04_event_study.py
python code/05_small_n_and_voice_for_worse.py  # uses results from 02 and 03
python code/06_inherited_voice.py               # uses results from 02
python code/01_persistence.py                # slowest: a few minutes
```

The data in `data/` are already built. To rebuild them from the original downloads, see `data/README.md`.

### Results files

| File | Contents |
|---|---|
| `vdem_persistence_ar2.csv` | AR(2) persistence by index and period |
| `vdem_cips.csv` | CIPS panel unit-root test |
| `vdem_initial_conditions_decay.csv` | correlation of each decade with the 1900s level |
| `ajr_by_vox_populi.csv` | Table 2 |
| `ajr_slopes_by_group.csv`, `ajr_changers_interaction.csv` | settler mortality by institutional change and region |
| `ajr_vdem_country_groups.csv` | country-level data with every group flag |
| `bp_breaks.csv`, `bp_segments.csv` | every dated break, by country and index |
| `robust_breaks_dating.csv` | Table 5: breaks near transitions, three datings |
| `breaks_vs_vox_populi.csv` | the same, V-Dem dating only |
| `vox_populi_rule_breaks.csv` | the rule-of-law breaks that follow democratization |
| `ajr_by_vox_break.csv` | Table 6 |
| `event_study_democratization.csv` | event-study estimates, every horizon and outcome |
| `small_n_robustness.csv` | permutation, bootstrap, continuous-interaction and panel checks of Table 2 |
| `inherited_voice.csv` | Table 4: the inherited voice |
| `vox_for_worse_breaks.csv` | downward rule-of-law breaks that begin under democracy |

## Theoretical roots

The threshold in the chain builds on Goodfriend and McDermott (1995, *American Economic Review*), where growth begins once specialization makes learning worthwhile, and on Dias and McDermott (2006, *Journal of Development Economics*), where better institutions raise the supply of entrepreneurs and the demand for human capital.

## Companion paper

Giorno, J., and Tebaldi, E. (2026). *Institutional History Does Not Set Country Destiny: Why Institutional Reforms Should Target the Effective Rate of Return on Investment.* Repository: [giorno_tebaldi_erri](https://github.com/profdrgiorno/giorno_tebaldi_erri).

More of the author's research: [github.com/profdrgiorno](https://github.com/profdrgiorno).

## Citation

> Giorno, J. (2026). Institutions Are Kept, Not Inherited: Vox Populi and the Persistence of Colonial History. Working paper, Maringá State University.

## Licence

Code: MIT. Data extracts: CC BY-SA 4.0, following V-Dem's licence (see `data/README.md`).
