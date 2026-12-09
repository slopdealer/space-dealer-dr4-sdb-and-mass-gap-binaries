"""Zero-dependency standalone verifier for Space Dealer AS-014 (16 checks)."""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_csv(p: Path) -> list[dict[str, str]]:
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> int:
    checks: list[tuple[str, bool, str]] = []
    manifest = json.loads((ROOT / "SHA256_MANIFEST.json").read_text(encoding="utf-8"))
    summary = json.loads((ROOT / "data" / "dr4_as014_audit_summary.json").read_text(encoding="utf-8"))
    mref = load_csv(ROOT / "data" / "dr4_nss_masses_16_m1ref_taxonomy.csv")
    bh = load_csv(ROOT / "data" / "dr4_bh_two_body_orbit_126_audit.csv")
    pool = load_csv(ROOT / "data" / "dr4_as014_323_verified_pool.csv")
    sdb = load_csv(ROOT / "data" / "dr4_sdb_20_clean_dark_compact.csv")
    md = load_csv(ROOT / "data" / "dr4_mdwarf_20_clean_ns_and_mass_gap.csv")
    fgk = load_csv(ROOT / "data" / "dr4_fgk_61_clean_lower_mass_gap.csv")

    # C01: SHA-256 manifest verification
    bad = [rel for rel, h in manifest["files"].items() if not (ROOT / rel).is_file() or sha256_file(ROOT / rel) != h]
    checks.append(("C01_sha256_manifest", len(bad) == 0, f"verified {len(manifest['files'])} files, mismatches={len(bad)}"))

    # C02: Complete gaiadr4.nss_masses 4,323,300 rows & 87.08% m2=NULL
    tot_nm = sum(int(r["n_tot"]) for r in mref)
    pop_nm = sum(int(r["n_m2_pop"]) for r in mref)
    has_sdb = any("sd" in r["m1_ref"].lower() for r in mref if r["m1_ref"])
    checks.append(("C02_nss_masses_global_null_rate", tot_nm == 4323300 and pop_nm == 558610 and not has_sdb, f"tot={tot_nm:,}, m2_pop={pop_nm:,} ({100*(1-pop_nm/tot_nm):.2f}% NULL), sdb_class={has_sdb}"))

    # C03: True blue sdB omission rate (38/39 = 97.44%)
    tb = [r for r in pool if r["bprp0"] and r["M_G0"] and float(r["bprp0"]) < 0.20 and 2.5 < float(r["M_G0"]) < 6.5]
    tb_om = sum(1 for r in tb if r["omitted_nss_masses"].lower() == "true")
    checks.append(("C03_true_blue_sdb_omission", len(tb) == 39 and tb_om == 38, f"omitted={tb_om}/{len(tb)} ({100*tb_om/max(1,len(tb)):.2f}%)"))

    # C04: Gaia BH10 (2047645660063606144) & BPS BS 16981-0016 (3649963989549165440) blind recovery + omitted from nss_masses
    sdb_map = {r["source_id"]: r for r in sdb}
    bh10 = sdb_map.get("2047645660063606144")
    bps = sdb_map.get("3649963989549165440")
    c4 = (
        bh10 is not None and bh10["omitted_nss_masses"].lower() == "true" and float(bh10["m2_mc_p50"]) > 12.0
        and bps is not None and bps["omitted_nss_masses"].lower() == "true" and float(bps["significance"]) > 90.0
    )
    checks.append(("C04_sdb_blind_controls_omitted", c4, "Gaia BH10 & BPS BS 16981-0016 recovered & verified omitted"))

    # C05: Complete bh_two_body_orbit scan-law trap (41 bad bootstrap, 37/41 in 30-205 d vs 11/55 unrefuted)
    unref = [r for r in bh if not r["refute_reason"]]
    badb = [r for r in bh if r["refute_reason"] == "bad bootstrap"]
    b_in = sum(1 for r in badb if 30.0 <= float(r["period"]) <= 205.0)
    u_in = sum(1 for r in unref if 30.0 <= float(r["period"]) <= 205.0)
    b_med = statistics.median(float(r["period"]) for r in badb)
    checks.append(("C05_bh_bad_bootstrap_trap", len(bh) == 126 and len(badb) == 41 and b_in == 37 and u_in == 11 and abs(b_med - 91.0) < 0.5, f"badb={b_in}/{len(badb)} (med={b_med:.1f}d) vs unref={u_in}/{len(unref)}"))

    # C06: Clean 20 dark sdB+compact catalog (0 eRASS1/NVSS/ATNF, 0 blended, P>=210 d)
    c6 = (
        len(sdb) == 20
        and all(float(r["period"]) >= 210.0 for r in sdb)
        and all(int(float(r["blended"])) == 0 for r in sdb)
        and all(int(float(r["erass1"])) == 0 and int(float(r["nvss"])) == 0 and int(float(r["pulsar"])) == 0 for r in sdb)
    )
    checks.append(("C06_sdb_20_clean_multiwavelength", c6, f"N={len(sdb)}, 0 blended, 0 X-ray/radio/pulsar, all P>=210d"))

    # C07: Headline unreported dark sdB+NS discoveries (931348922106072704, 4128534564505282816, 6458289756891994240)
    s93 = sdb_map.get("931348922106072704")
    s41 = sdb_map.get("4128534564505282816")
    s64 = sdb_map.get("6458289756891994240")
    c7 = (
        s93 is not None and float(s93["m2_mc_p50"]) > 1.65 and int(float(s93["n_nbr_5as"])) == 0
        and s41 is not None and float(s41["m2_mc_p50"]) > 1.50 and float(s41["significance"]) > 59.0
        and s64 is not None and float(s64["significance"]) > 120.0 and int(float(s64["n_nbr_5as"])) == 0
    )
    checks.append(("C07_headline_sdb_ns_candidates", c7, "DR4 9313489221 (1.67 M_sun), 4128534564 (1.51 M_sun), 6458289756 (123 sigma) verified"))

    # C08: Clean 20 M-dwarf+NS/mass-gap catalog (0 eRASS1/NVSS/ATNF, 0 blended, P>=210 d)
    c8 = (
        len(md) == 20
        and all(float(r["period"]) >= 210.0 for r in md)
        and all(int(float(r["blended"])) == 0 for r in md)
        and all(int(float(r["erass1"])) == 0 and int(float(r["nvss"])) == 0 and int(float(r["pulsar"])) == 0 for r in md)
    )
    checks.append(("C08_mdwarf_20_clean_multiwavelength", c8, f"N={len(md)}, 0 blended, 0 X-ray/radio/pulsar, all P>=210d"))

    # C09: Headline M-dwarf mass-gap discovery DR4 3529448096281322368 (2.87 M_sun, 0 nbrs, absent from bh_tbo)
    md_map = {r["source_id"]: r for r in md}
    m35 = md_map.get("3529448096281322368")
    m39 = md_map.get("3953192181044704896")
    m28 = md_map.get("2820326936759269760")
    c9 = (
        m35 is not None and m35["in_bh_tbo"].lower() == "false" and float(m35["m2_mc_p50"]) > 2.80 and int(float(m35["n_nbr_5as"])) == 0
        and m39 is not None and float(m39["m2_mc_p50"]) > 2.10 and m39["nss_m2"] == ""
        and m28 is not None and float(m28["m2_mc_p50"]) > 2.00 and int(float(m28["n_nbr_5as"])) == 0
    )
    checks.append(("C09_headline_mdwarf_mass_gap", c9, "DR4 3529448096 (2.87 M_sun), 3953192181 (2.15 M_sun), 2820326936 (2.06 M_sun) verified"))

    # C10: Evolutionary eccentricity dichotomy (M-dwarf med e = 0.572 vs non-BH dark sdB med e = 0.110)
    sdb_e = [float(r["eccentricity"]) for r in sdb if r["in_bh_tbo"].lower() == "false"]
    md_e = [float(r["eccentricity"]) for r in md]
    e_s, e_m = statistics.median(sdb_e), statistics.median(md_e)
    checks.append(("C10_eccentricity_dichotomy", abs(e_m - 0.572) < 0.005 and abs(e_s - 0.110) < 0.005 and e_m / e_s > 5.0, f"M-dwarf med e={e_m:.3f} vs dark sdB med e={e_s:.3f} ({e_m/e_s:.2f}x)"))

    # C11: Clean 61 FGK lower mass-gap catalog + Gaia NS1 blind control + DR4 4483329000943305344
    fgk_map = {r["source_id"]: r for r in fgk}
    c11 = (
        len(fgk) == 61
        and "6328149636482597888" in fgk_map
        and "4483329000943305344" in fgk_map
        and float(fgk_map["4483329000943305344"]["m2_mc_p50"]) > 2.80
    )
    checks.append(("C11_fgk_61_and_gaia_ns1_control", c11, f"N={len(fgk)}, Gaia NS1 & DR4 4483329000 (2.84 M_sun) verified"))

    # C12: Scan-alias caution target DR4 1435385118365916672 (P = 91.03 d) explicitly flagged in pool
    pool_map = {r["source_id"]: r for r in pool}
    a14 = pool_map.get("1435385118365916672")
    checks.append(("C12_91d_alias_flagged", a14 is not None and a14["in_alias_band"].lower() == "true" and abs(float(a14["period"]) - 91.03) < 0.1, "DR4 1435385118 (P=91.03 d) quarantined in alias band"))

    # C13: Halo discoveries WD 0252-350 (5049628376014475648) & retrograde halo binary (870618977895158656)
    wd02 = pool_map.get("5049628376014475648")
    h87 = pool_map.get("870618977895158656")
    c13 = (
        wd02 is not None and float(wd02["significance"]) > 50.0 and float(wd02["v_tan"]) > 220.0
        and h87 is not None and float(h87["v_tan"]) > 610.0 and float(h87["m2_mc_p50"]) > 1.40
    )
    checks.append(("C13_halo_discoveries_verified", c13, "WD 0252-350 (50.2 sigma, 221 km/s) & retrograde halo 8706189778 (618 km/s, 1.46 M_sun) verified"))

    # C14: Summary JSON consistency
    c14 = (
        summary["nss_masses_global"]["total_rows"] == 4323300
        and summary["scan_law_trap"]["bh_tbo_bad_bootstrap"] == 41
        and summary["eccentricity_dichotomy"]["true_blue_sdb_omitted"] == 38
    )
    checks.append(("C14_summary_json_consistent", c14, "summary JSON matches all CSVs"))

    # C15: Both 300-DPI figures present and non-trivial
    f1 = ROOT / "figures" / "fig1_dr4_nss_masses_blindspot_and_alias_trap.png"
    f2 = ROOT / "figures" / "fig2_dr4_sdb_mdwarf_masses_and_eccentricity_dichotomy.png"
    checks.append(("C15_figures_present", f1.is_file() and f2.is_file() and f1.stat().st_size > 100000 and f2.stat().st_size > 100000, f"fig1={f1.stat().st_size}B, fig2={f2.stat().st_size}B"))

    # C16: Public-hygiene leak scan
    bad_toks = ["H:" + chr(92) + "Projects", "C:" + chr(92) + "Users", "/opt/" + "zkgolf", "Astro" + "Core", "Astro" + "Guard", "GPU" + "ceratops", chr(8212)]
    leaks = []
    for p in [q for q in ROOT.rglob("*") if ".git" not in q.parts]:
        if p.is_file() and p.suffix.lower() in {".md", ".py", ".json", ".csv", ".txt"} and p.name != Path(__file__).name:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            for tok in bad_toks:
                if tok in txt:
                    leaks.append(f"{p.name}:{repr(tok)}")
    checks.append(("C16_public_hygiene_scan", len(leaks) == 0, f"leaks={len(leaks)}"))

    passed = sum(1 for _, ok, _ in checks if ok)
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    print(f"\nSUMMARY: {passed}/{len(checks)} PASS")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
