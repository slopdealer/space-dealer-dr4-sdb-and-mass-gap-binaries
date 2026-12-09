# Hot subdwarfs missing from Gaia DR4 nss_masses, a short-period hazard band in the black-hole table, and candidate dark-companion binaries (AS-014)

> **Wording revised 9 December 2026.** The title and summary now state what was measured and credit earlier work. Earlier archived versions keep the title they were published under.

**Author:** Sean Russell (Space Dealer, Slop Dealer Research Institute, Perth, WA, Australia)  
**Published:** 2026-12-07  
**Paper:** https://slopdealer.com/research/papers/as-014/

## Headline Findings

1. **The `gaiadr4.nss_masses` Hot Subdwarf Omission & `m2 = NULL` Blind Spot:** Auditing all `4,323,300` rows across all `16` `m1_ref` classes of `gaiadr4.nss_masses` shows `87.08%` (`3,764,690`) leave `m2 IS NULL` and **zero** `m1_ref` classes exist for hot subdwarfs (`sdB`/`sdO`). Across all `36,464` clean all-sky high-`f_M` (`f_M >= 0.30 M_sun`, `sig >= 10`, `TUWE < 1.35`) Gaia DR4 orbits, `97.44%` (`38 / 39`) of dereddened blue hot subdwarfs (`(BP-RP)_0 < 0.20`, `2.5 < M_G0 < 6.5`) are completely omitted from `gaiadr4.nss_masses` (silently deleting even ESA's `Gaia BH10` and literature `sdB + NS` benchmark `BPS BS 16981-0016`), while `100.0%` (`12,112 / 12,112`) of lower mass-gap (`0.45 <= f_M < 2.0 M_sun`) orbits sit outside `gaiadr4.bh_two_body_orbit`.
2. **The `P ~ 91 d` (`30-205 d`) `bad bootstrap` Scan-Law Harmonic Trap:** Across all `126` systems in `gaiadr4.bh_two_body_orbit`, `90.2%` (`37 / 41`, median `P = 91.0 d`) of `bad bootstrap` refutations fall in `30-205 d` (`34.1%` in `80-105 d`) versus `20.0%` (`11 / 55`, median `1,044.1 d`) of unrefuted black holes (Fisher exact `p = 1.93e-12`). Across all `1,135` all-sky `f_M >= 1.0 M_sun` orbits, `P = 91 d` (`365.25 / 4`) is the #1 single 1-day period spike, quarantining short-period mimics such as `DR4 1435385118365916672` (`91.03 d`) and `DR4 1362391668134454784` (`91.37 d`).
3. **Clean Long-Period (`P >= 210 d`) Dark Compact-Binary Censuses & Evolutionary Eccentricity Dichotomy:** Multi-archive vetting (`all_source_astrometry`, 3D IRSA dust, `15"` ARI crowding, Legacy DR10 / AllWISE / CatWISE2020 IR dark-mass upper limits, HEASARC `eRASS1` / `NVSS` / `ATNF` with `0` detections, `50,000`-draw Monte Carlo posteriors) yields `20` clean dark `sdB + compact` binaries (recovering `Gaia BH10` and `BPS BS 16981-0016` alongside six further colour-selected hot-subdwarf candidates with possible neutron-star companions (P(M_2 > 1.4 M_sun) 58% to 85% for most) led by isolated `DR4 931348922106072704` at `1.67 M_sun`, `62.1 sigma`, `0` neighbors, `DR4 4128534564505282816` at `1.51 M_sun`, `59.6 sigma`, and `DR4 6458289756891994240` at `1.43 M_sun`, `123.2 sigma`), `20` clean M-dwarf + NS / mass-gap binaries led by isolated `DR4 3529448096281322368` (`2.87 [2.17, 3.91] M_sun`, `f_M = 2.13 M_sun`, absent from `bh_two_body_orbit`), `DR4 3953192181044704896` (`2.15 M_sun`, `m2 = NULL`), and `DR4 2820326936759269760` (`2.06 M_sun`, `M_ms,max <= 0.39 M_sun`), `61` clean FGK lower-mass-gap systems (recovering `Gaia NS1` alongside `DR4 4483329000943305344` at `2.84 M_sun`), plus two extreme halo discoveries (`WD 0252-350` resolved as a `79.05 d`, `50.2 sigma` detached `0.39 + 0.69 M_sun` halo double-degenerate binary; and extreme retrograde halo compact binary `DR4 870618977895158656` at `V_gc = -354 km/s`, `1.46 M_sun`). Clean long-period `M-dwarf + NS / mass-gap` binaries (`median e = 0.572`) are `5.2x` more eccentric than clean dark `sdB + NS / WD` binaries (`median e = 0.110`, Mann-Whitney `p = 6.24e-6`); the two samples differ in brightness and orbit significance, so the contrast is not yet a test of tidal circularization.

## Quick Verification

```bash
python verify_dr4_sdb_mass_gap_bundle.py
```

Expected output: `SUMMARY: 16/16 PASS`.

## Acknowledgements

This work uses public data from the European Space Agency mission Gaia, processed by the Gaia Data Processing and Analysis Consortium (DPAC); the eROSITA all-sky survey (eRASS1) on the Spectrum-Roentgen-Gamma mission; the WISE and NEOWISE missions, with data from the NASA/IPAC Infrared Science Archive; the DESI Legacy Imaging Surveys; the NVSS, FIRST, VLASS and LoTSS radio surveys; the ATNF pulsar catalogue. Earlier designations and papers for individual objects are credited in the tables and notes above.
