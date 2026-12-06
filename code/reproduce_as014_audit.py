"""Reproduce headline statistics for Space Dealer AS-014 from the packaged Gaia DR4 audit tables."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from scipy.stats import fisher_exact, mannwhitneyu

DATA = Path(__file__).resolve().parent.parent / "data"


def main() -> None:
    mref = pd.read_csv(DATA / "dr4_nss_masses_16_m1ref_taxonomy.csv")
    bh = pd.read_csv(DATA / "dr4_bh_two_body_orbit_126_audit.csv", dtype={"source_id": str})
    sdb = pd.read_csv(DATA / "dr4_sdb_20_clean_dark_compact.csv", dtype={"source_id": str})
    md = pd.read_csv(DATA / "dr4_mdwarf_20_clean_ns_and_mass_gap.csv", dtype={"source_id": str})
    fgk = pd.read_csv(DATA / "dr4_fgk_61_clean_lower_mass_gap.csv", dtype={"source_id": str})

    tot_nm = int(mref["n_tot"].sum())
    pop_nm = int(mref["n_m2_pop"].sum())
    unref = bh[bh["refute_reason"].isna()]
    badb = bh[bh["refute_reason"] == "bad bootstrap"]
    _, p_fish = fisher_exact([
        [int(badb["period"].between(30, 205).sum()), int((~badb["period"].between(30, 205)).sum())],
        [int(unref["period"].between(30, 205).sum()), int((~unref["period"].between(30, 205)).sum())],
    ], alternative="greater")

    sdb_nonbh = sdb[~sdb["in_bh_tbo"].astype(str).str.lower().isin(["true", "1"])]
    _, p_ecc = mannwhitneyu(md["eccentricity"], sdb_nonbh["eccentricity"], alternative="greater")

    out = {
        "nss_masses_total": tot_nm,
        "nss_masses_m2_null_pct": round(100.0 * (1.0 - pop_nm / tot_nm), 2),
        "bh_bad_bootstrap_in_30_205": f"{int(badb['period'].between(30, 205).sum())}/{len(badb)}",
        "bh_unrefuted_in_30_205": f"{int(unref['period'].between(30, 205).sum())}/{len(unref)}",
        "fisher_p_30_205": float(p_fish),
        "sdb_dark_clean_n": int(len(sdb)),
        "sdb_nonbh_med_e": round(float(sdb_nonbh["eccentricity"].median()), 3),
        "mdwarf_clean_ns_gap_n": int(len(md)),
        "mdwarf_med_e": round(float(md["eccentricity"].median()), 3),
        "fgk_clean_mass_gap_n": int(len(fgk)),
        "mw_p_mdwarf_gt_sdb_e": float(p_ecc),
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
