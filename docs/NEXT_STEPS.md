# Next steps

This is a working paper. What is done is in `results/`; what remains is below, roughly in order.

## 1. Causality: regional waves of democratization

Rule of law starts rising about five years before the formal transition, so transitions are not random events. The standard answer is to instrument a country's democratization with democratization in its region, following Acemoglu, Naidu, Restrepo and Robinson (2019, *Journal of Political Economy*). The region codes are already in `data/vdem_panel.csv` (`e_regionpol_6C`).

## 2. Imported voice through settler numbers (hypothesis P6)

If the voice came with the settlers, its strength depends on how much voice their home country had and on how many of them came. Measure: ImportedVoice_i = sum over origin countries k of s_ik x D_k, where s_ik is the share of country i's population descending from k (Putterman and Weil 2010, World Migration Matrix) and D_k is V-Dem polyarchy of k before independence. Simple version: European share in 1900 (AJR 2001, `euro1900`) or Easterly and Levine (2016) times the colonizer's democracy. Prediction: imported voice predicts early voice and today's institutions and takes over most of the settler-mortality effect. Data needed: the AJR replication file and the Putterman-Weil matrix.

## 3. Land in Africa

V-Dem's property-rights index scores formal rights in general. It rose most in Sub-Saharan Africa, but it does not measure whether land is private or held under customary tenure. Candidate sources: the LandMark data on community and indigenous lands, and the Prindex surveys on tenure security.

## 4. Income and the effective rate of return on investment

Institutions jump at the transition and income has not moved fifteen years later. The companion paper (Giorno and Tebaldi 2026) shows that institutions raise income through the effective rate of return on investment (ERRI). Test: does investment, and the ERRI where it can be built, rise after Vox Populi breaks, with income following later?

## 5. Measures from outside V-Dem over the long run

The break and event-study tests use V-Dem indices. The World Bank measure (from 1996) agrees, but with few transitions. ICRG (from 1984) is a further check, run privately because its licence forbids redistribution.

## 6. Market Vox Populi (side test)

Do stock markets price a new government before it takes office? The Baker, Bloom, Davis and Sammon stock-jump data code 33 US jumps to elections. A Brazilian election-day event study is a natural extension.

## Open questions for the young generation

- Does the voice cause the institutional break, or does something else cause both?
- How long does income take to follow institutions, and through which channel?
- How should a democratic arrangement be designed so that the voice of the people chooses institutions that raise the return to investment, not only institutions that protect the past?
