#!/usr/bin/env python3
"""
GHCN-Daily TMIN Observational Quality Audit & Fixed-Protocol Comparison
Strictly offline; uses only Python 3 standard library (argparse, csv, gzip, math, pathlib, statistics, collections).
Designed to run identically on the initial 31-station raw/*.csv.gz test subset and the full 705-station GSN archive.
"""

import argparse
import csv
import gzip
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

BASE_YEARS = tuple(range(1981, 2001))
REC_YEARS = tuple(range(2006, 2026))
ALL_TARGET_YEARS = frozenset(BASE_YEARS + REC_YEARS)


def median_or_na(vals):
    return round(statistics.median(vals), 4) if vals else None


def mean_or_na(vals):
    return round(sum(vals) / len(vals), 4) if vals else None


def fmt(val, nd=4):
    if val is None:
        return ""
    if isinstance(val, float):
        return f"{val:.{nd}f}"
    return str(val)


def audit_single_station(sid: str, meta: dict, gz_path: Path):
    row_out = {
        "station": sid,
        "fips_country": sid[:2],
        "name": meta.get("name", ""),
        "lat": meta.get("lat", ""),
        "lon": meta.get("lon", ""),
        "inv_start": meta.get("start", ""),
        "inv_end": meta.get("end", ""),
        "raw_file_present": gz_path.exists(),
    }
    if not gz_path.exists():
        row_out["audit_status"] = "RAW_FILE_NOT_IN_SUBSET"
        return row_out, []

    tmin_records = defaultdict(list)
    tmax_valid = {}
    tavg_valid = {}

    with gzip.open(gz_path, "rt", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.reader(f)
        first = next(reader, None)
        if first is None:
            row_out["audit_status"] = "EMPTY_FILE"
            return row_out, []
        iterator = reader if first[0].upper() in ("ID", "STATION") else [first, *reader]
        for r in iterator:
            if len(r) < 4:
                continue
            dt = r[1].strip()
            if len(dt) != 8 or not dt[:4].isdigit():
                continue
            yr = int(dt[:4])
            if yr not in ALL_TARGET_YEARS:
                continue
            elem = r[2].strip()
            val_s = r[3].strip()
            mf = r[4].strip() if len(r) > 4 else ""
            qf = r[5].strip() if len(r) > 5 else ""
            sf = r[6].strip() if len(r) > 6 else ""
            ot = r[7].strip() if len(r) > 7 else ""
            if elem == "TMAX":
                if not qf and val_s not in ("", "-9999"):
                    tmax_valid[dt] = int(val_s)
            elif elem == "TAVG":
                if not qf and val_s not in ("", "-9999"):
                    tavg_valid[dt] = (int(val_s), mf, sf)
            elif elem == "TMIN":
                tmin_records[dt].append((val_s, mf, qf, sf, ot))

    dup_dates = 0
    dup_conflict_dates = 0
    missing_val_rows = 0
    qflags = Counter()
    qflag_hot25 = 0
    leap_valid_b = leap_hot25_b = 0
    leap_valid_r = leap_hot25_r = 0
    valid_zero_days = 0

    # Non-leap clean TMIN: dt -> (val, mf, sf, ot)
    clean_tmin = {}
    counterexamples = []

    for dt in sorted(tmin_records.keys()):
        recs = tmin_records[dt]
        yr = int(dt[:4])
        mmdd = dt[4:]
        if len(recs) > 1:
            dup_dates += 1
            distinct_vals = {(x[0], x[2]) for x in recs}
            if len(distinct_vals) > 1:
                dup_conflict_dates += 1
                counterexamples.append({
                    "station": sid, "name": meta.get("name", ""), "category": "DUPLICATE_CONFLICT",
                    "date": dt, "tmin_c": "", "detail": f"Conflicting duplicate TMIN rows: {recs}"
                })
                continue
        val_s, mf, qf, sf, ot = recs[0]
        if val_s in ("", "-9999"):
            missing_val_rows += 1
            continue
        val = int(val_s)
        if qf:
            qflags[qf] += 1
            if val >= 250:
                qflag_hot25 += 1
                counterexamples.append({
                    "station": sid, "name": meta.get("name", ""), "category": "QFLAG_REJECTED_HOT25",
                    "date": dt, "tmin_c": f"{val/10:.1f}",
                    "detail": f"Rejected Q_FLAG={qf}, S_FLAG={sf}, TMAX={tmax_valid.get(dt, 'NA')}"
                })
            continue
        if mmdd == "0229":
            if yr in BASE_YEARS:
                leap_valid_b += 1
                if val >= 250:
                    leap_hot25_b += 1
            else:
                leap_valid_r += 1
                if val >= 250:
                    leap_hot25_r += 1
            continue

        clean_tmin[dt] = (val, mf, sf, ot)
        if val == 0:
            valid_zero_days += 1

    # Source, OBS_TIME, M_FLAG, quantization & anomaly checks
    sf_b = Counter()
    sf_r = Counter()
    ot_b = Counter()
    ot_r = Counter()
    mf_all = Counter()
    mod10_b = [0, 0]
    mod10_r = [0, 0]
    tmin_gt_tavg = 0
    tmin_ge_tmax = 0
    spike6c_hot25 = 0
    max_val = None
    max_dt = ""

    sorted_dts = sorted(clean_tmin.keys())
    for idx, dt in enumerate(sorted_dts):
        val, mf, sf, ot = clean_tmin[dt]
        yr = int(dt[:4])
        if max_val is None or val > max_val:
            max_val = val
            max_dt = dt
        if mf:
            mf_all[mf] += 1
        if yr in BASE_YEARS:
            sf_b[sf] += 1
            if ot:
                ot_b[ot] += 1
            mod10_b[0] += 1
            if val % 10 == 0:
                mod10_b[1] += 1
        else:
            sf_r[sf] += 1
            if ot:
                ot_r[ot] += 1
            mod10_r[0] += 1
            if val % 10 == 0:
                mod10_r[1] += 1

        if dt in tmax_valid and val >= tmax_valid[dt]:
            tmin_ge_tmax += 1
        if dt in tavg_valid and val > tavg_valid[dt][0]:
            tmin_gt_tavg += 1
            if tmin_gt_tavg <= 2:
                counterexamples.append({
                    "station": sid, "name": meta.get("name", ""), "category": "UNFLAGGED_TMIN_GT_TAVG",
                    "date": dt, "tmin_c": f"{val/10:.1f}",
                    "detail": f"Unflagged TMIN ({val/10:.1f}C, SF={sf}) > unflagged TAVG ({tavg_valid[dt][0]/10:.1f}C, SF={tavg_valid[dt][2]})"
                })
        if val >= 250 and 0 < idx < len(sorted_dts) - 1:
            pv = clean_tmin[sorted_dts[idx - 1]][0]
            nv = clean_tmin[sorted_dts[idx + 1]][0]
            jump = min(val - pv, val - nv)
            if jump >= 60:
                spike6c_hot25 += 1
                if jump >= 95:
                    counterexamples.append({
                        "station": sid, "name": meta.get("name", ""), "category": "UNFLAGGED_ISOLATED_HOT_SPIKE",
                        "date": dt, "tmin_c": f"{val/10:.1f}",
                        "detail": f"Spike +{jump/10:.1f}C above neighbors ({pv/10:.1f}C -> {val/10:.1f}C -> {nv/10:.1f}C), SF={sf}, TMAX={tmax_valid.get(dt, 'NA')}"
                    })

    # Group clean non-leap days by year and month
    by_year = defaultdict(dict)  # yr -> {mmdd: (val, sf)}
    for dt, (val, mf, sf, ot) in clean_tmin.items():
        by_year[int(dt[:4])][dt[4:]] = (val, sf)

    def valid_years_dict(years, min_days=350, req_sflag=None):
        out = {}
        for y in years:
            yd = by_year.get(y, {})
            if req_sflag is not None:
                yd = {md: tup for md, tup in yd.items() if tup[1] == req_sflag}
            if len(yd) < min_days:
                continue
            mc = Counter(md[:2] for md in yd)
            if all(mc[f"{m:02d}"] >= 27 for m in range(1, 13)):
                out[y] = yd
        return out

    def period_stats(vy_dict, thr=250):
        n_yrs = len(vy_dict)
        tot_days = sum(len(d) for d in vy_dict.values())
        tot_hot = sum(sum(1 for v, _ in d.values() if v >= thr) for d in vy_dict.values())
        if n_yrs == 0:
            return 0, 0, 0, None
        ann_rates = [365.0 * sum(1 for v, _ in d.values() if v >= thr) / len(d) for d in vy_dict.values()]
        return n_yrs, tot_days, tot_hot, sum(ann_rates) / n_yrs

    vy_b_350 = valid_years_dict(BASE_YEARS, 350)
    vy_r_350 = valid_years_dict(REC_YEARS, 350)
    nb, db, hb25, rb25 = period_stats(vy_b_350, 250)
    nr, dr, hr25, rr25 = period_stats(vy_r_350, 250)
    qual_primary = (nb >= 18 and nr >= 18)
    chg25 = (rr25 - rb25) if qual_primary else None

    _, _, hb28, rb28 = period_stats(vy_b_350, 280)
    _, _, hr28, rr28 = period_stats(vy_r_350, 280)
    chg28 = (rr28 - rb28) if qual_primary else None

    _, _, hb30, rb30 = period_stats(vy_b_350, 300)
    _, _, hr30, rr30 = period_stats(vy_r_350, 300)
    chg30 = (rr30 - rb30) if qual_primary else None

    # Protocol tail metrics on qualifying stations
    emerged_zero_ge5 = False
    max_rec_yr_hot25 = 0
    max_rec_yr = ""
    rec_yr_gt_all_base_ge20 = False
    if vy_r_350:
        yr_hot_counts = [(sum(1 for v, _ in d.values() if v >= 250), y) for y, d in vy_r_350.items()]
        max_rec_yr_hot25, max_rec_yr = max(yr_hot_counts)
    if qual_primary:
        emerged_zero_ge5 = (hb25 == 0 and rr25 >= 5.0)
        rec_yr_gt_all_base_ge20 = (max_rec_yr_hot25 >= 20 and max_rec_yr_hot25 > hb25)

    # Subset: 40 valid years (20+20) & strict 360-day, 20-year
    qual_40yr = (nb == 20 and nr == 20)
    qual_40yr_exact365 = (db == 7300 and dr == 7300)
    vy_b_360 = valid_years_dict(BASE_YEARS, 360)
    vy_r_360 = valid_years_dict(REC_YEARS, 360)
    qual_360d_20y = (len(vy_b_360) == 20 and len(vy_r_360) == 20)
    chg25_360d_20y = (period_stats(vy_r_360, 250)[3] - period_stats(vy_b_360, 250)[3]) if qual_360d_20y else None

    # Sensitivity: Same S_FLAG in both periods
    shared_sflags = sorted(set(sf_b.keys()) & set(sf_r.keys()) - {""})
    best_sf = ""
    qual_same_sf = False
    chg25_same_sf = None
    for sf_cand in shared_sflags:
        sb_d = valid_years_dict(BASE_YEARS, 350, req_sflag=sf_cand)
        sr_d = valid_years_dict(REC_YEARS, 350, req_sflag=sf_cand)
        if len(sb_d) >= 18 and len(sr_d) >= 18:
            qual_same_sf = True
            best_sf = sf_cand
            chg25_same_sf = period_stats(sr_d, 250)[3] - period_stats(sb_d, 250)[3]
            break

    # Sensitivity: Paired same-month-same-day across 25-year pairs (y, y+25)
    strict_pair_b_rates, strict_pair_r_rates = [], []
    all_pair_b_rates, all_pair_r_rates = [], []
    unpaired_all_b_rates, unpaired_all_r_rates = [], []
    matched_days_total = 0

    for y in BASE_YEARS:
        y2 = y + 25
        db_y = by_year.get(y, {})
        dr_y = by_year.get(y2, {})
        if db_y:
            unpaired_all_b_rates.append(365.0 * sum(1 for v, _ in db_y.values() if v >= 250) / len(db_y))
        if dr_y:
            unpaired_all_r_rates.append(365.0 * sum(1 for v, _ in dr_y.values() if v >= 250) / len(dr_y))
        common_md = sorted(set(db_y.keys()) & set(dr_y.keys()))
        matched_days_total += len(common_md)
        if common_md:
            rb_p = 365.0 * sum(1 for md in common_md if db_y[md][0] >= 250) / len(common_md)
            rr_p = 365.0 * sum(1 for md in common_md if dr_y[md][0] >= 250) / len(common_md)
            all_pair_b_rates.append(rb_p)
            all_pair_r_rates.append(rr_p)
            mc = Counter(md[:2] for md in common_md)
            if len(common_md) >= 350 and all(mc[f"{m:02d}"] >= 27 for m in range(1, 13)):
                strict_pair_b_rates.append(rb_p)
                strict_pair_r_rates.append(rr_p)

    n_strict_pairs = len(strict_pair_b_rates)
    qual_paired_strict = (n_strict_pairs >= 18)
    p_strict_b = (sum(strict_pair_b_rates) / n_strict_pairs) if qual_paired_strict else None
    p_strict_r = (sum(strict_pair_r_rates) / n_strict_pairs) if qual_paired_strict else None
    p_strict_chg = (p_strict_r - p_strict_b) if qual_paired_strict else None

    diag_unp_chg = (sum(unpaired_all_r_rates) / len(unpaired_all_r_rates) - sum(unpaired_all_b_rates) / len(unpaired_all_b_rates)) if (unpaired_all_b_rates and unpaired_all_r_rates) else None
    diag_prd_chg = (sum(all_pair_r_rates) / len(all_pair_r_rates) - sum(all_pair_b_rates) / len(all_pair_b_rates)) if all_pair_b_rates else None

    # 2000 vs 2025 pair specifically (illustrating 2025 Aug-24 seasonal truncation bias)
    d00, d25 = by_year.get(2000, {}), by_year.get(2025, {})
    m00_25 = sorted(set(d00.keys()) & set(d25.keys()))
    u00_25_chg = (365.0 * sum(1 for v, _ in d25.values() if v >= 250) / len(d25) - 365.0 * sum(1 for v, _ in d00.values() if v >= 250) / len(d00)) if (d00 and d25) else None
    p00_25_chg = (365.0 * sum(1 for md in m00_25 if d25[md][0] >= 250) / len(m00_25) - 365.0 * sum(1 for md in m00_25 if d00[md][0] >= 250) / len(m00_25)) if m00_25 else None

    dom_sf_b = sf_b.most_common(1)[0][0] if sf_b else ""
    dom_sf_r = sf_r.most_common(1)[0][0] if sf_r else ""
    dom_ot_b = ot_b.most_common(1)[0][0] if ot_b else ""
    dom_ot_r = ot_r.most_common(1)[0][0] if ot_r else ""

    if set(ot_b.keys()) != set(ot_r.keys()) and (ot_b or ot_r):
        counterexamples.append({
            "station": sid, "name": meta.get("name", ""), "category": "OBS_TIME_REGIME_SHIFT",
            "date": "1981-2025", "tmin_c": "",
            "detail": f"OBS_TIME shifted from baseline {dict(ot_b)} to recent {dict(ot_r)}; S_FLAG {dict(sf_b)} -> {dict(sf_r)}"
        })
    if dom_sf_b != dom_sf_r and dom_sf_r == "S" and nb >= 15 and nr < 18:
        counterexamples.append({
            "station": sid, "name": meta.get("name", ""), "category": "ARCHIVE_TO_GTS_ATTRITION",
            "date": "2006-2025", "tmin_c": "",
            "detail": f"Switched S_FLAG {dom_sf_b}->{dom_sf_r} (GTS synoptic); valid years collapsed {nb}-> {nr} despite {sum(sf_r.values())} recent days"
        })
    if u00_25_chg is not None and p00_25_chg is not None and abs(u00_25_chg - p00_25_chg) >= 15.0:
        counterexamples.append({
            "station": sid, "name": meta.get("name", ""), "category": "SEASONAL_TRUNCATION_PAIRING_BIAS",
            "date": "2000_vs_2025", "tmin_c": "",
            "detail": f"2025 truncated ({len(d25)}d); unpaired 2000->2025 delta={u00_25_chg:+.2f} vs exact MM-DD paired delta={p00_25_chg:+.2f} d/yr"
        })

    # Determine failure reason if not qualifying
    if qual_primary:
        status = "QUALIFIED_PRIMARY"
    elif nb < 18 and nr < 18:
        status = f"FAIL_BOTH_PERIODS(base={nb},rec={nr})"
    elif nb < 18:
        status = f"FAIL_BASELINE_YEARS(base={nb}<18,rec={nr})"
    else:
        status = f"FAIL_RECENT_YEARS(base={nb},rec={nr}<18)"

    row_out.update({
        "audit_status": status,
        "qual_primary_25c": qual_primary,
        "valid_years_base": nb,
        "valid_days_base": db,
        "hot25_days_base": hb25,
        "rate25_base": fmt(rb25),
        "valid_years_rec": nr,
        "valid_days_rec": dr,
        "hot25_days_rec": hr25,
        "rate25_rec": fmt(rr25),
        "change25": fmt(chg25),
        "emerged_from_zero_ge5": emerged_zero_ge5 if qual_primary else "",
        "max_single_rec_yr": max_rec_yr,
        "max_single_rec_yr_hot25": max_rec_yr_hot25 if vy_r_350 else "",
        "single_rec_yr_gt_all_base_ge20": rec_yr_gt_all_base_ge20 if qual_primary else "",
        "qual_40yr_valid": qual_40yr,
        "qual_40yr_exact365": qual_40yr_exact365,
        "qual_360d_20y": qual_360d_20y,
        "change25_360d_20y": fmt(chg25_360d_20y),
        "rate28_base": fmt(rb28 if qual_primary else None),
        "rate28_rec": fmt(rr28 if qual_primary else None),
        "change28": fmt(chg28),
        "rate30_base": fmt(rb30 if qual_primary else None),
        "rate30_rec": fmt(rr30 if qual_primary else None),
        "change30": fmt(chg30),
        "qual_same_sflag": qual_same_sf,
        "shared_sflag_used": best_sf,
        "change25_same_sflag": fmt(chg25_same_sf),
        "qual_paired_strict": qual_paired_strict,
        "valid_pairs_strict": n_strict_pairs,
        "paired_strict_base": fmt(p_strict_b),
        "paired_strict_rec": fmt(p_strict_r),
        "paired_strict_change": fmt(p_strict_chg),
        "pairing_shift_strict": fmt((p_strict_chg - chg25) if (p_strict_chg is not None and chg25 is not None) else None),
        "matched_mmdd_days_all_pairs": matched_days_total,
        "diag_unpaired_all_yrs_change": fmt(diag_unp_chg),
        "diag_paired_all_yrs_change": fmt(diag_prd_chg),
        "diag_2000_2025_unpaired_change": fmt(u00_25_chg),
        "diag_2000_2025_paired_change": fmt(p00_25_chg),
        "total_clean_nonleap_days_base": sum(sf_b.values()),
        "total_clean_nonleap_days_rec": sum(sf_r.values()),
        "days_2025_nonleap": len(d25),
        "dup_dates": dup_dates,
        "dup_conflict_dates": dup_conflict_dates,
        "missing_val_rows": missing_val_rows,
        "valid_zero_days": valid_zero_days,
        "qflag_rejected_days": sum(qflags.values()),
        "qflag_breakdown": ";".join(f"{k}:{v}" for k, v in sorted(qflags.items())),
        "qflag_hot25_days": qflag_hot25,
        "leap_valid_base": leap_valid_b,
        "leap_hot25_base": leap_hot25_b,
        "leap_valid_rec": leap_valid_r,
        "leap_hot25_rec": leap_hot25_r,
        "dominant_sflag_base": dom_sf_b,
        "dominant_sflag_rec": dom_sf_r,
        "sflags_base": ";".join(f"{k}:{v}" for k, v in sorted(sf_b.items())),
        "sflags_rec": ";".join(f"{k}:{v}" for k, v in sorted(sf_r.items())),
        "source_regime_changed": (set(sf_b.keys()) != set(sf_r.keys())),
        "gts_s_share_rec": fmt(sf_r["S"] / sum(sf_r.values()) if sum(sf_r.values()) > 0 else 0.0),
        "obstime_base": ";".join(f"{k}:{v}" for k, v in sorted(ot_b.items())),
        "obstime_rec": ";".join(f"{k}:{v}" for k, v in sorted(ot_r.items())),
        "obstime_changed": (set(ot_b.keys()) != set(ot_r.keys())),
        "mflags_clean": ";".join(f"{k}:{v}" for k, v in sorted(mf_all.items())),
        "whole_deg_share_base": fmt(mod10_b[1] / mod10_b[0] if mod10_b[0] else None),
        "whole_deg_share_rec": fmt(mod10_r[1] / mod10_r[0] if mod10_r[0] else None),
        "unflagged_tmin_gt_tavg_days": tmin_gt_tavg,
        "unflagged_tmin_ge_tmax_days": tmin_ge_tmax,
        "unflagged_spike6c_hot25_days": spike6c_hot25,
        "max_valid_tmin_c": fmt(max_val / 10.0 if max_val is not None else None, 1),
        "max_valid_tmin_date": max_dt,
    })
    return row_out, counterexamples


def regional_weighted_means(qual_rows, value_key="change25"):
    if not qual_rows:
        return {"station_equal_mean": None, "country_equal_mean": None, "latband10_equal_mean": None, "grid5x5_equal_mean": None}
    by_country = defaultdict(list)
    by_lat10 = defaultdict(list)
    by_grid5 = defaultdict(list)
    vals = []
    for r in qual_rows:
        v = float(r[value_key])
        vals.append(v)
        by_country[r["fips_country"]].append(v)
        lat = float(r["lat"])
        lon = float(r["lon"])
        by_lat10[int(math.floor(lat / 10.0)) * 10].append(v)
        by_grid5[(int(math.floor(lat / 5.0)) * 5, int(math.floor(lon / 5.0)) * 5)].append(v)
    return {
        "station_equal_mean": mean_or_na(vals),
        "country_equal_mean": mean_or_na([sum(g) / len(g) for g in by_country.values()]),
        "latband10_equal_mean": mean_or_na([sum(g) / len(g) for g in by_lat10.values()]),
        "grid5x5_equal_mean": mean_or_na([sum(g) / len(g) for g in by_grid5.values()]),
    }


def main():
    here = Path(__file__).resolve().parent
    default_root = here if (here / "frame.csv").exists() else here.parent.parent
    parser = argparse.ArgumentParser(description="GHCN-Daily TMIN Quality Audit & Fixed Protocol Runner")
    parser.add_argument("--root", type=Path, default=default_root, help="hotcheck root directory containing frame.csv and raw/")
    parser.add_argument("--out-dir", type=Path, default=here, help="Directory to write station_audit.csv and quality_counterexamples.csv")
    args = parser.parse_args()

    frame_path = args.root / "frame.csv"
    raw_dir = args.root / "raw"
    args.out_dir.mkdir(parents=True, exist_ok=True)

    with frame_path.open("r", encoding="utf-8", newline="") as f:
        frame_list = list(csv.DictReader(f))
    frame_map = {r["station"]: r for r in frame_list}

    # Include any extra raw/*.csv.gz if ever added outside frame, though normally subset of frame
    all_sids = [r["station"] for r in frame_list]
    for p in sorted(raw_dir.glob("*.csv.gz")):
        sid = p.name[:-7]
        if sid not in frame_map:
            all_sids.append(sid)
            frame_map[sid] = {"station": sid, "name": "", "lat": "0", "lon": "0", "start": "", "end": ""}

    station_rows = []
    present_rows = []
    all_counterexamples = []

    for sid in all_sids:
        row_out, cex = audit_single_station(sid, frame_map[sid], raw_dir / f"{sid}.csv.gz")
        station_rows.append(row_out)
        if row_out["raw_file_present"]:
            present_rows.append(row_out)
            all_counterexamples.extend(cex)

    # Write per-station CSV (covering all present raw/*.csv.gz stations, plus frame status; write present_station_audit.csv & full_frame_audit.csv)
    present_csv = args.out_dir / "station_audit.csv"
    fieldnames = list(present_rows[0].keys()) if present_rows else list(station_rows[0].keys())
    with present_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in present_rows:
            w.writerow(r)

    cex_csv = args.out_dir / "quality_counterexamples.csv"
    cex_fields = ["station", "name", "category", "date", "tmin_c", "detail"]
    with cex_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cex_fields)
        w.writeheader()
        for c in all_counterexamples:
            w.writerow(c)

    # Print Protocol & Quality Summary
    qual = [r for r in present_rows if r["qual_primary_25c"]]
    chgs = [float(r["change25"]) for r in qual]
    pos = sum(1 for v in chgs if v > 0)
    zero = sum(1 for v in chgs if v == 0)
    neg = sum(1 for v in chgs if v < 0)
    emerged = [r for r in qual if r["emerged_from_zero_ge5"] is True]
    exceed_base = [r for r in qual if r["single_rec_yr_gt_all_base_ge20"] is True]
    sub40 = [r for r in qual if r["qual_40yr_valid"]]
    sub360 = [r for r in present_rows if r["qual_360d_20y"]]
    same_sf = [r for r in present_rows if r["qual_same_sflag"]]
    paired_q = [r for r in present_rows if r["qual_paired_strict"]]

    print("=== [1] COVERAGE & COMPLETENESS GATE SUMMARY ===")
    print(f"  Frame GSN universe: {len(frame_list)} | Raw files present in raw/: {len(present_rows)} ({len(present_rows)/len(frame_list)*100:.2f}% subset)")
    print(f"  Baseline (>=18 valid yrs, 1981-2000): {sum(1 for r in present_rows if r['valid_years_base']>=18)} / {len(present_rows)}")
    print(f"  Recent   (>=18 valid yrs, 2006-2025): {sum(1 for r in present_rows if r['valid_years_rec']>=18)} / {len(present_rows)}")
    print(f"  QUALIFYING BOTH PERIODS (Primary):    {len(qual)} / {len(present_rows)}")

    print("\n=== [2] PRIMARY PROTOCOL METRICS (TMIN >= 25.0C, 365 * SHARE) ===")
    print(f"  Qualifying N={len(qual)} | Median change={median_or_na(chgs)} | Signs (+/0/-) = {pos}/{zero}/{neg}")
    print(f"  Emerged from 0 baseline to >=5 d/yr: {len(emerged)} | Single recent yr (>=20d) > all baseline total: {len(exceed_base)}")
    print(f"  40-yr complete subset (20+20 valid yrs): N={len(sub40)} | Stricter 360d & 20+20yr subset: N={len(sub360)}")
    print(f"  Same S_FLAG in both periods (>=18+18yr): N={len(same_sf)} | Strict paired (y,y+25) (>=18 pairs): N={len(paired_q)}")
    print(f"  Regional weighting (primary N={len(qual)}): {regional_weighted_means(qual, 'change25')}")
    for r in qual:
        print(
            f"  [QUALIFIED] {r['station']} ({r['name']}) | base: {r['valid_years_base']}y, {r['hot25_days_base']}/{r['valid_days_base']}d, "
            f"rate25={r['rate25_base']} | rec: {r['valid_years_rec']}y, {r['hot25_days_rec']}/{r['valid_days_rec']}d, "
            f"rate25={r['rate25_rec']} | Δ25={r['change25']}, Δ28={r['change28']}, Δ30={r['change30']} | "
            f"paired_strict({r['valid_pairs_strict']}p): {r['paired_strict_base']}->{r['paired_strict_rec']} (Δ={r['paired_strict_change']}, shift={r['pairing_shift_strict']})"
        )

    print("\n=== [3] OBSERVATION QUALITY AUDIT TOTALS ACROSS PRESENT RAW SUBSET ===")
    print(f"  Duplicate dates: {sum(r['dup_dates'] for r in present_rows)} (conflicts: {sum(r['dup_conflict_dates'] for r in present_rows)})")
    print(f"  Valid 0.0C days retained: {sum(r['valid_zero_days'] for r in present_rows)} across {sum(1 for r in present_rows if r['valid_zero_days']>0)} stations")
    print(f"  Q_FLAG rejected days (40y): {sum(r['qflag_rejected_days'] for r in present_rows)} (hot >=25C rejected: {sum(r['qflag_hot25_days'] for r in present_rows)})")
    print(f"  Leap days omitted (Feb 29): base={sum(r['leap_valid_base'] for r in present_rows)} (hot25={sum(r['leap_hot25_base'] for r in present_rows)}), rec={sum(r['leap_valid_rec'] for r in present_rows)} (hot25={sum(r['leap_hot25_rec'] for r in present_rows)})")
    print(f"  Stations with S_FLAG regime change: {sum(1 for r in present_rows if r['source_regime_changed'])} / {len(present_rows)}")
    print(f"  Stations switching to 100% GTS ('S') in 2006-2025: {sum(1 for r in present_rows if r['gts_s_share_rec']=='1.0000')} / {len(present_rows)}")
    print(f"  Unflagged TMIN > TAVG days: {sum(r['unflagged_tmin_gt_tavg_days'] for r in present_rows)} | Unflagged isolated >=+6C hot spikes: {sum(r['unflagged_spike6c_hot25_days'] for r in present_rows)}")
    print(f"  Wrote per-station CSV: {present_csv} ({len(present_rows)} rows)")
    print(f"  Wrote quality/counterexamples CSV: {cex_csv} ({len(all_counterexamples)} rows)")


if __name__ == "__main__":
    main()
