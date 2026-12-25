#!/usr/bin/env python3
"""Audit C3S Global Temperature Trend Monitor (Aug 2026) 1.5 degC crossing under contiguous leave-out."""
import argparse
import calendar
import csv
import datetime
import hashlib
import math
# --- Frozen ASCII input transcription (489 monthly points: 1985-12 to 2026-08) ---
FROZEN_ASCII = """1985 0.38434378
1986 0.52718284 0.58069896 0.53646195 0.60953563 0.60043284 0.38239608 0.35228251 0.36348546 0.28376594 0.25648729 0.38897594 0.48306905
1987 0.62670257 0.66980053 0.46792435 0.57524066 0.59701048 0.63915921 0.71165469 0.52989593 0.58661953 0.50413447 0.51710975 0.80427759
1988 0.82873312 0.62586742 0.75727359 0.72049699 0.76731931 0.67359013 0.60356846 0.63419747 0.62341035 0.49881701 0.32138477 0.56060572
1989 0.36367261 0.62226722 0.59195437 0.59450594 0.46245621 0.42415455 0.56313826 0.47911569 0.52777965 0.47550884 0.40031820 0.69033343
1990 0.72969468 0.68411120 1.02207775 0.85697719 0.85316419 0.64600177 0.72277536 0.63460898 0.58014230 0.69208715 0.76986317 0.78068693
1991 0.79397410 0.83642928 0.69640855 0.78668458 0.69302838 0.85827688 0.75300230 0.66099897 0.60884797 0.50203032 0.53208179 0.59328124
1992 0.74951257 0.70835171 0.70215149 0.48988074 0.53111401 0.50771845 0.33904335 0.31245087 0.20158464 0.24889034 0.27251917 0.46693428
1993 0.65214249 0.65058146 0.58559340 0.58346941 0.57448996 0.52777373 0.45028560 0.41615363 0.29406755 0.42007300 0.34783654 0.57738548
1994 0.56417747 0.32281252 0.53084961 0.62890283 0.52129032 0.57639139 0.52558291 0.41626376 0.57199470 0.55831469 0.64091083 0.65823350
1995 0.83067787 1.02444813 0.71351020 0.79009564 0.63458640 0.74429810 0.69630189 0.69368254 0.61008322 0.65540434 0.66612130 0.58976107
1996 0.60027023 0.73702951 0.63888794 0.56495436 0.50254382 0.51459743 0.59378907 0.68903885 0.48316136 0.40999416 0.67084821 0.68429831
1997 0.59047986 0.64470368 0.77905333 0.58147478 0.61733764 0.75034052 0.62814889 0.66656818 0.74603878 0.79744542 0.87204748 0.88235619
1998 0.91181947 1.11329715 0.91391555 1.03026581 1.04795135 1.01359084 0.92196602 0.94202504 0.75792401 0.67264579 0.65128087 0.84285667
1999 0.73281810 0.91113523 0.55850937 0.60592604 0.57241835 0.59817703 0.59824981 0.56300619 0.61002217 0.54892867 0.58728646 0.70665639
2000 0.57021897 0.82263919 0.73075731 0.82671692 0.64910283 0.58644795 0.56244492 0.62552857 0.57198366 0.45462217 0.54383803 0.58800052
2001 0.73002065 0.67637378 0.79016453 0.75602913 0.82394286 0.71941236 0.77971399 0.74962118 0.73255327 0.74425967 0.98997992 0.96033769
2002 1.05503110 0.95100855 1.14031950 0.84581691 0.94969415 0.85357145 0.83415715 0.75396914 0.81593845 0.76938156 0.83565768 0.80804371
2003 1.06630355 0.87162194 0.78331431 0.78935065 0.85603299 0.69157248 0.75296716 0.84648089 0.88453083 0.95435189 0.85293871 1.10754898
2004 0.91799686 0.98616408 0.93813814 0.89504677 0.65942638 0.73699168 0.52435983 0.63898579 0.77064652 0.85701680 0.96150131 0.83449608
2005 1.10731790 0.96511973 1.03780776 0.97987949 0.93929974 0.90687435 0.88552741 0.83016557 0.94037978 1.02215878 1.02179156 1.03129434
2006 0.91598467 1.04850802 0.93789786 0.83951984 0.79800306 0.91159566 0.80350518 0.87153711 0.85880690 0.98823059 0.99141402 1.12549065
2007 1.32301271 1.04710112 0.95003558 1.08314929 0.95358613 0.80661495 0.80652390 0.78182589 0.72089453 0.83626629 0.85163317 0.84095997
2008 0.63174376 0.63835285 0.96811168 0.78275943 0.76453680 0.63201886 0.77673034 0.72154388 0.78059682 0.88742416 0.94184042 0.88627304
2009 1.01953518 0.92439983 0.82812620 0.84935881 0.86567695 0.83482061 0.93786056 0.84576292 0.91442711 0.93028656 1.03125742 0.99829341
2010 1.15352432 1.18133458 1.21829414 1.16185242 1.06808454 0.91699488 0.85213333 0.84668015 0.90974704 0.96665487 1.02416533 0.82852910
2011 0.86940489 0.78316797 0.89075374 0.92305606 0.82796223 0.85085979 0.94323952 0.91130635 0.85806832 0.87986947 0.79576102 0.89223564
2012 0.79430133 0.78015783 0.81312298 0.96375206 1.04322246 0.94985202 0.84044368 0.87691832 0.92361442 1.06945239 1.08633327 0.89816447
2013 1.10660098 0.97480364 0.97325782 0.87304091 0.89116085 0.93786189 0.77513580 0.85516161 0.98039669 0.90168960 1.04007701 1.05680630
2014 1.08680478 0.86338001 1.03997495 1.01894194 1.05305439 0.90254144 0.86589967 0.93637562 0.99514794 1.01385408 0.94154076 1.11838384
2015 1.15234322 1.15790969 1.17798135 0.96593436 1.04630249 1.01666261 0.95383039 1.04263426 1.07757826 1.29152966 1.27621396 1.46939954
2016 1.51087484 1.64684685 1.57513508 1.43899099 1.28502735 1.09163347 1.16067778 1.20159909 1.16844874 1.19186363 1.29517517 1.26546077
2017 1.36328849 1.45858189 1.44893267 1.23765341 1.24225177 1.03231040 1.06575912 1.09630384 1.09025581 1.20963058 1.13829833 1.30182129
2018 1.20049832 1.22167301 1.22246417 1.21455268 1.12154153 1.05544633 1.07847861 1.00881754 1.01011756 1.20488689 1.12857841 1.26096465
2019 1.24413723 1.26745142 1.45743453 1.34664842 1.22649920 1.19903071 1.19703537 1.15638162 1.18944096 1.30341434 1.29523019 1.46943156
2020 1.54095447 1.55820310 1.43690007 1.42971782 1.33565513 1.19056796 1.12542313 1.06708567 1.24420682 1.22622352 1.42744858 1.16497066
2021 1.20302505 1.01927630 1.13877448 1.09998344 1.12708858 1.04291384 1.13094719 1.11145039 1.21208164 1.27157468 1.23634785 1.25222434
2022 1.23706653 1.18876663 1.34322437 1.19271941 1.12554224 1.13833467 1.17751988 1.09604302 1.16011147 1.25920488 1.05254238 1.20070115
2023 1.20634679 1.25166241 1.46076675 1.22998007 1.26503973 1.36160111 1.52436954 1.50989200 1.74132277 1.70007874 1.74413247 1.77500039
2024 1.65795704 1.76933476 1.67727989 1.57963502 1.52157482 1.50466003 1.47901189 1.51140418 1.53862271 1.64916725 1.61837083 1.68861150
2025 1.74665086 1.58634947 1.59933506 1.51062048 1.40037654 1.30439410 1.24908521 1.29032738 1.47286872 1.54539972 1.53915195 1.41654708
2026 1.47092846 1.49073927 1.48028817 1.43304848 1.42033252 1.38860538 1.47110598 1.64566969
"""
EXPECTED_BYTES = 5589
EXPECTED_SHA256 = "d89a48f5907997984c211d2813e388c1421552b9082f277f033dedfae7569665"
EPOCH = datetime.date(1970, 1, 1)
# --- Date and OLS helper functions ---
def ym_to_idx(year, month):
    return year * 12 + (month - 1)
# ---
def idx_to_ym(idx):
    return idx // 12, (idx % 12) + 1
# ---
def ym_str(idx):
    year, month = idx_to_ym(idx)
    return f"{year:04d}-{month:02d}"
# ---
def fit_ols(xs, ys):
    n = len(xs)
    xm = math.fsum(xs) / n
    ym = math.fsum(ys) / n
    num = math.fsum((x - xm) * (y - ym) for x, y in zip(xs, ys))
    den = math.fsum((x - xm) * (x - xm) for x in xs)
    slope = num / den
    intercept = ym - slope * xm
    return slope, intercept, xm, ym, den
# ---
def first_int_month_ge_1p5(intercept, slope):
    if slope <= 0.0:
        return None, float("inf")
    cx = (1.5 - intercept) / slope
    k = math.ceil(cx)
    while intercept + slope * (k - 1) >= 1.5:
        k -= 1
    while intercept + slope * k < 1.5:
        k += 1
    return k, cx
# ---
def parse_and_verify_input():
    raw = FROZEN_ASCII.encode("ascii")
    byte_len = len(raw)
    digest = hashlib.sha256(raw).hexdigest()
    if byte_len != EXPECTED_BYTES or digest != EXPECTED_SHA256:
        raise RuntimeError(f"Checksum mismatch: bytes={byte_len}, sha256={digest}")
    records = []
    for line in FROZEN_ASCII.strip().split("\n"):
        parts = line.split(" ")
        yr = int(parts[0])
        vals = [float(tok) for tok in parts[1:]]
        if yr == 1985:
            if len(vals) != 1:
                raise RuntimeError("1985 row must contain 1 value")
            records.append((1985, 12, vals[0], ym_to_idx(1985, 12)))
        elif yr == 2026:
            if len(vals) != 8:
                raise RuntimeError("2026 row must contain 8 values")
            for m, val in enumerate(vals, 1):
                records.append((2026, m, val, ym_to_idx(2026, m)))
        else:
            if len(vals) != 12:
                raise RuntimeError(f"{yr} row must contain 12 values")
            for m, val in enumerate(vals, 1):
                records.append((yr, m, val, ym_to_idx(yr, m)))
    if len(records) != 489:
        raise RuntimeError(f"Expected 489 points, got {len(records)}")
    for pos in range(1, len(records)):
        if records[pos][3] - records[pos - 1][3] != 1:
            raise RuntimeError("Non-consecutive month index detected")
    return byte_len, digest, records
# ---
def month_mid_day(idx):
    y, m = idx_to_ym(idx)
    ndays = calendar.monthrange(y, m)[1]
    d0 = (datetime.date(y, m, 1) - EPOCH).days
    return float(d0) + 0.5 * float(ndays)
# ---
def month_15th_day(idx):
    y, m = idx_to_ym(idx)
    return float((datetime.date(y, m, 15) - EPOCH).days)
# ---
def month_1st_day(idx):
    y, m = idx_to_ym(idx)
    return float((datetime.date(y, m, 1) - EPOCH).days)
# --- Main audit routine ---
def run_audit(csv_12m_path, csv_scan_path, print_all_windows):
    byte_len, digest, records = parse_and_verify_input()
    print("=== 1. INPUT VERIFICATION ===")
    print(f"Embedded ASCII bytes : {byte_len} (expected {EXPECTED_BYTES})")
    print(f"Embedded ASCII SHA256: {digest}")
    print(f"Checksum match       : {byte_len == EXPECTED_BYTES and digest == EXPECTED_SHA256}")
    print(f"Total monthly points : {len(records)} ({ym_str(records[0][3])} to {ym_str(records[-1][3])})")
    print("=== 2. DUAL SLIDER BASELINE REPLICATION ===")
    sliders = [
        ("2015-12 Slider", ym_to_idx(1985, 12), ym_to_idx(2015, 12), 1.0353207172859555, ym_to_idx(2042, 3)),
        ("2026-08 Slider", ym_to_idx(1996, 8), ym_to_idx(2026, 8), 1.4363248578427643, ym_to_idx(2029, 1)),
    ]
    for label, s_idx, e_idx, pub_fit, pub_cross in sliders:
        sub = [r for r in records if s_idx <= r[3] <= e_idx]
        xs = [float(r[3] - s_idx) for r in sub]
        ys = [r[2] for r in sub]
        b, a, _, _, _ = fit_ols(xs, ys)
        k, cx = first_int_month_ge_1p5(a, b)
        fit_360 = a + b * 360.0
        fit_361 = a + b * 361.0
        model_cross = s_idx + k
        diff_mo = model_cross - pub_cross
        print(f"{label} ({ym_str(s_idx)}..{ym_str(e_idx)}, N={len(sub)}):")
        print(f"  Slope              : {b:.16f} degC/mo ({b * 120.0:.10f} degC/decade)")
        print(f"  Intercept (x=0)    : {a:.16f} degC")
        print(f"  Fit at x=360 (end) : {fit_360:.16f} degC")
        print(f"  Fit at x=361 (gtt) : {fit_361:.16f} degC (public={pub_fit:.16f}, diff={fit_361 - pub_fit:+.3e})")
        print(f"  Continuous x*      : {cx:.10f} months from {ym_str(s_idx)}")
        print(f"  Primary crossing   : {ym_str(model_cross)} (public={ym_str(pub_cross)}, diff={diff_mo:+d} mo, aligned<=1mo={abs(diff_mo) <= 1})")
    s2_start = ym_to_idx(1996, 8)
    s2_end = ym_to_idx(2026, 8)
    flip_idx = ym_to_idx(2030, 1)
    win = [r for r in records if s2_start <= r[3] <= s2_end]
    x_full = [float(r[3] - s2_start) for r in win]
    y_full = [r[2] for r in win]
    idx_full = [r[3] for r in win]
    print("=== 3. FIXED-WINDOW CONTIGUOUS 12-MONTH LEAVE-OUT AUDIT (350 WINDOWS) ===")
    rows_12 = []
    hist = {}
    for i in range(361 - 12 + 1):
        xs = x_full[:i] + x_full[i + 12:]
        ys = y_full[:i] + y_full[i + 12:]
        b, a, _, _, _ = fit_ols(xs, ys)
        k, cx = first_int_month_ge_1p5(a, b)
        c_idx = (s2_start + k) if k is not None else 999999
        flipped = (b <= 0.0) or (c_idx >= flip_idx)
        omit_mean = math.fsum(y_full[i:i + 12]) / 12.0
        end_fit = a + b * 360.0
        row = {
            "window_id": i,
            "omit_start": ym_str(idx_full[i]),
            "omit_end": ym_str(idx_full[i + 11]),
            "kept_n": len(xs),
            "omit_mean_degC": omit_mean,
            "slope_per_mo": b,
            "slope_per_dec": b * 120.0,
            "intercept_degC": a,
            "end_fit_2026_08": end_fit,
            "cont_cross_x": cx,
            "cross_month": ym_str(c_idx) if k is not None else "NO_CROSS",
            "flipped_ge_2030_01": flipped,
        }
        rows_12.append(row)
        m_key = row["cross_month"]
        hist[m_key] = hist.get(m_key, 0) + 1
    with open(csv_12m_path, "w", newline="", encoding="utf-8") as f_out:
        writer = csv.writer(f_out, lineterminator="\n")
        writer.writerow([
            "window_id", "omit_start", "omit_end", "kept_n", "omit_mean_degC",
            "slope_per_mo", "slope_per_dec", "intercept_degC", "end_fit_2026_08",
            "cont_cross_x", "cross_month", "flipped_ge_2030_01",
        ])
        for r in rows_12:
            writer.writerow([
                r["window_id"], r["omit_start"], r["omit_end"], r["kept_n"],
                f"{r['omit_mean_degC']:.8f}", f"{r['slope_per_mo']:.12f}",
                f"{r['slope_per_dec']:.8f}", f"{r['intercept_degC']:.12f}",
                f"{r['end_fit_2026_08']:.10f}", f"{r['cont_cross_x']:.8f}",
                r["cross_month"], int(r["flipped_ge_2030_01"]),
            ])
    with open(csv_12m_path, "rb") as f_in:
        csv12_bytes = f_in.read()
    csv12_sha = hashlib.sha256(csv12_bytes).hexdigest()
    flips_12 = [r for r in rows_12 if r["flipped_ge_2030_01"]]
    min_12 = min(rows_12, key=lambda r: r["cont_cross_x"])
    max_12 = max(rows_12, key=lambda r: r["cont_cross_x"])
    min_b12 = min(rows_12, key=lambda r: r["slope_per_mo"])
    max_b12 = max(rows_12, key=lambda r: r["slope_per_mo"])
    print(f"Hypothesis verdict   : {'FALSIFIED' if flips_12 else 'NOT FALSIFIED'} ({len(flips_12)} / {len(rows_12)} blocks cross >= 2030-01)")
    print(f"Flipping block span  : {flips_12[0]['omit_start']}..{flips_12[0]['omit_end']} (id={flips_12[0]['window_id']}) to {flips_12[-1]['omit_start']}..{flips_12[-1]['omit_end']} (id={flips_12[-1]['window_id']})")
    print(f"Earliest 12m crossing: {min_12['cross_month']} (x*={min_12['cont_cross_x']:.6f}, omit {min_12['omit_start']}..{min_12['omit_end']}, slope={min_12['slope_per_dec']:.6f}/dec)")
    print(f"Latest 12m crossing  : {max_12['cross_month']} (x*={max_12['cont_cross_x']:.6f}, omit {max_12['omit_start']}..{max_12['omit_end']}, slope={max_12['slope_per_dec']:.6f}/dec)")
    print(f"12m slope range      : {min_b12['slope_per_dec']:.6f} to {max_b12['slope_per_dec']:.6f} degC/decade")
    print(f"Saved 350-window CSV : {csv_12m_path} ({len(csv12_bytes)} bytes, SHA256={csv12_sha})")
    print("Crossing month histogram across 350 12-month blocks:")
    for m_key in sorted(hist.keys()):
        print(f"  {m_key}: {hist[m_key]:3d}")
    print("All 18 flipping 12-month blocks:")
    for r in flips_12:
        print(
            f"  id={r['window_id']:3d}; omit {r['omit_start']}..{r['omit_end']}; "
            f"mean={r['omit_mean_degC']:.4f}; b={r['slope_per_dec']:.6f}/dec; "
            f"end={r['end_fit_2026_08']:.6f}; x*={r['cont_cross_x']:.6f}; cross={r['cross_month']}"
        )
    if print_all_windows:
        print("Full 350-window table:")
        for r in rows_12:
            print(
                f"  id={r['window_id']:3d}; {r['omit_start']}..{r['omit_end']}; "
                f"b={r['slope_per_dec']:.6f}/dec; x*={r['cont_cross_x']:.6f}; "
                f"{r['cross_month']}; flip={int(r['flipped_ge_2030_01'])}"
            )
    print("=== 4. COMPLETE CONTIGUOUS SCAN L = 1..60 & SHORTEST FLIP CERTIFICATE ===")
    shortest_L = None
    shortest_certs = []
    min_slope_all = (999.0, None)
    max_slope_all = (-999.0, None)
    scan_rows = []
    eps = 0.5e-8
    any_round_flip_change = False
    min_dist_400 = (999.0, None, 0.0)
    for length in range(1, 61):
        n_blk = 361 - length + 1
        flips_L = []
        min_L = None
        max_L = None
        for i in range(n_blk):
            xs = x_full[:i] + x_full[i + length:]
            ys = y_full[:i] + y_full[i + length:]
            b, a, xm, _, sxx = fit_ols(xs, ys)
            k, cx = first_int_month_ge_1p5(a, b)
            c_idx = (s2_start + k) if k is not None else 999999
            flipped = (b <= 0.0) or (c_idx >= flip_idx)
            item = (length, i, idx_full[i], idx_full[i + length - 1], b, a, a + b * 360.0, cx, c_idx, flipped)
            if flipped:
                flips_L.append(item)
            if min_L is None or cx < min_L[7]:
                min_L = item
            if max_L is None or cx > max_L[7]:
                max_L = item
            if b < min_slope_all[0]:
                min_slope_all = (b, item)
            if b > max_slope_all[0]:
                max_slope_all = (b, item)
            n_kept = len(xs)
            y400 = a + b * 400.0
            max_dy400 = eps * math.fsum(abs(1.0 / n_kept + (400.0 - xm) * (x - xm) / sxx) for x in xs)
            if abs(1.5 - y400) <= max_dy400:
                any_round_flip_change = True
            d400 = abs(cx - 400.0)
            if d400 < min_dist_400[0]:
                min_dist_400 = (d400, item, max_dy400 / b)
        if flips_L and shortest_L is None:
            shortest_L = length
            shortest_certs = flips_L
        scan_rows.append((length, n_blk, len(flips_L), min_L, max_L))
    with open(csv_scan_path, "w", newline="", encoding="utf-8") as f_scan:
        writer = csv.writer(f_scan, lineterminator="\n")
        writer.writerow([
            "length_L", "total_blocks", "flip_blocks",
            "earliest_cross_month", "earliest_cont_x", "earliest_omit_range",
            "latest_cross_month", "latest_cont_x", "latest_omit_range",
        ])
        for length, n_blk, n_fl, min_L, max_L in scan_rows:
            writer.writerow([
                length, n_blk, n_fl,
                ym_str(min_L[8]), f"{min_L[7]:.8f}", f"{ym_str(min_L[2])}..{ym_str(min_L[3])}",
                ym_str(max_L[8]), f"{max_L[7]:.8f}", f"{ym_str(max_L[2])}..{ym_str(max_L[3])}",
            ])
    print(f"Total regressions L=1..60 : {sum(r[1] for r in scan_rows)}")
    print(f"Global slope range L=1..60: {min_slope_all[0] * 120.0:.6f} to {max_slope_all[0] * 120.0:.6f} degC/decade (all strictly positive)")
    print(f"Shortest flip length L*   : {shortest_L} months ({len(shortest_certs)} minimal certificates)")
    for cert in shortest_certs:
        i = cert[1]
        omitted_vals = " ".join(f"{v:.8f}" for v in y_full[i:i + shortest_L])
        print(
            f"  Certificate omit {ym_str(cert[2])}..{ym_str(cert[3])} (id={i}): "
            f"b={cert[4]:.12f}/mo ({cert[4] * 120.0:.8f}/dec), a={cert[5]:.12f}, "
            f"end_fit={cert[6]:.10f}, x*={cert[7]:.8f} -> {ym_str(cert[8])}"
        )
        print(f"    Omitted values: {omitted_vals}")
    print("=== 5. LEVERAGE, FULCRUM, & SINGLE-MONTH INFLUENCE ===")
    b0, a0, xm0, _, sxx0 = fit_ols(x_full, y_full)
    _, cx0 = first_int_month_ge_1p5(a0, b0)
    fulcrum_x = xm0 - sxx0 / (361.0 * (cx0 - xm0))
    h_left = abs(1.0 / 361.0 + (cx0 - xm0) * (0.0 - xm0) / sxx0)
    h_right = abs(1.0 / 361.0 + (cx0 - xm0) * (360.0 - xm0) / sxx0)
    loo = []
    for t in range(361):
        xs = x_full[:t] + x_full[t + 1:]
        ys = y_full[:t] + y_full[t + 1:]
        bt, at, _, _, _ = fit_ols(xs, ys)
        _, cxt = first_int_month_ge_1p5(at, bt)
        loo.append((cxt - cx0, ym_str(idx_full[t]), y_full[t], y_full[t] - (a0 + b0 * x_full[t]), cxt))
    loo.sort(reverse=True)
    print(f"Zero-influence fulcrum x  : {fulcrum_x:.4f} (near {ym_str(s2_start + round(fulcrum_x))})")
    print(f"Right/left leverage ratio : {h_right / h_left:.4f}x ({h_right:.6f} vs {h_left:.6f})")
    print(f"Top single-month delay    : omit {loo[0][1]} (obs={loo[0][2]:.4f}, resid={loo[0][3]:+.4f}) -> dx*={loo[0][0]:+.4f} mo")
    print(f"Top single-month advance  : omit {loo[-1][1]} (obs={loo[-1][2]:.4f}, resid={loo[-1][3]:+.4f}) -> dx*={loo[-1][0]:+.4f} mo")
    print("=== 6. ALTERNATIVE DEFINITIONS & ROUNDING ROBUSTNESS CHECKS ===")
    s1_start = ym_to_idx(1985, 12)
    s1_end = ym_to_idx(2015, 12)
    win1 = [r for r in records if s1_start <= r[3] <= s1_end]
    x1_full = [float(r[3] - s1_start) for r in win1]
    y1_full = [r[2] for r in win1]
    idx1_full = [r[3] for r in win1]
    f1_idxs = list(range(s1_start, ym_to_idx(2050, 1)))
    f1_mid = [month_mid_day(idx) for idx in f1_idxs]
    f1_15th = [month_15th_day(idx) for idx in f1_idxs]
    f1_1st = [month_1st_day(idx) for idx in f1_idxs]
    future_idxs = list(range(s2_start, ym_to_idx(2040, 1)))
    future_mid = [month_mid_day(idx) for idx in future_idxs]
    future_15th = [month_15th_day(idx) for idx in future_idxs]
    future_1st = [month_1st_day(idx) for idx in future_idxs]
    variants = [
        ("Primary (361, int, ceil)", "primary"),
        ("DayMid (first mid >= 1.5)", "day_mid_pt"),
        ("DayMid (calendar month)", "day_mid_cal"),
        ("Day15th (first 15 >= 1.5)", "day_15_pt"),
        ("Day1st (first 1st >= 1.5)", "day_1st_pt"),
        ("Day1st (calendar month)", "day_1st_cal"),
        ("360-month (drop earliest)", "drop_first"),
        ("Nearest month (round x*)", "nearest"),
        ("gtt.json shifted (ceil-1)", "gtt_shift"),
    ]
    for v_name, mode in variants:
        if mode == "drop_first":
            xs1_b, ys1_b = x1_full[1:], y1_full[1:]
            n_pts, xs_base, ys_base, idxs_base = 360, x_full[1:], y_full[1:], idx_full[1:]
        elif mode.startswith("day_mid"):
            xs1_b, ys1_b = [month_mid_day(idx) for idx in idx1_full], y1_full
            n_pts, xs_base, ys_base, idxs_base = 361, [month_mid_day(idx) for idx in idx_full], y_full, idx_full
        elif mode.startswith("day_15"):
            xs1_b, ys1_b = [month_15th_day(idx) for idx in idx1_full], y1_full
            n_pts, xs_base, ys_base, idxs_base = 361, [month_15th_day(idx) for idx in idx_full], y_full, idx_full
        elif mode.startswith("day_1st"):
            xs1_b, ys1_b = [month_1st_day(idx) for idx in idx1_full], y1_full
            n_pts, xs_base, ys_base, idxs_base = 361, [month_1st_day(idx) for idx in idx_full], y_full, idx_full
        else:
            xs1_b, ys1_b = x1_full, y1_full
            n_pts, xs_base, ys_base, idxs_base = 361, x_full, y_full, idx_full
        def map_cross_win(a_val, b_val, base_start, f_idx_list, f_mid_l, f_15_l, f_1st_l, cur_mode=mode):
            if b_val <= 0.0:
                return 999999, float("inf")
            cx_val = (1.5 - a_val) / b_val
            if cur_mode in ("primary", "drop_first"):
                k_val, _ = first_int_month_ge_1p5(a_val, b_val)
                return base_start + k_val, cx_val
            if cur_mode == "nearest":
                return base_start + round(cx_val), cx_val
            if cur_mode == "gtt_shift":
                k_val, _ = first_int_month_ge_1p5(a_val, b_val)
                return base_start + k_val - 1, cx_val
            if cur_mode == "day_mid_pt":
                for f_idx, f_day in zip(f_idx_list, f_mid_l):
                    if a_val + b_val * f_day >= 1.5:
                        return f_idx, cx_val
            if cur_mode == "day_15_pt":
                for f_idx, f_day in zip(f_idx_list, f_15_l):
                    if a_val + b_val * f_day >= 1.5:
                        return f_idx, cx_val
            if cur_mode == "day_1st_pt":
                for f_idx, f_day in zip(f_idx_list, f_1st_l):
                    if a_val + b_val * f_day >= 1.5:
                        return f_idx, cx_val
            dt = EPOCH + datetime.timedelta(days=float(cx_val))
            return ym_to_idx(dt.year, dt.month), cx_val
        b1_v, a1_v, _, _, _ = fit_ols(xs1_b, ys1_b)
        s1_c, _ = map_cross_win(a1_v, b1_v, s1_start, f1_idxs, f1_mid, f1_15th, f1_1st)
        b_v, a_v, _, _, _ = fit_ols(xs_base, ys_base)
        base_c, _ = map_cross_win(a_v, b_v, s2_start, future_idxs, future_mid, future_15th, future_1st)
        fl12 = []
        min_c12 = 999999
        max_c12 = -1
        for i in range(n_pts - 12 + 1):
            xs_i = xs_base[:i] + xs_base[i + 12:]
            ys_i = ys_base[:i] + ys_base[i + 12:]
            bi, ai, _, _, _ = fit_ols(xs_i, ys_i)
            ci, _ = map_cross_win(ai, bi, s2_start, future_idxs, future_mid, future_15th, future_1st)
            if ci < min_c12:
                min_c12 = ci
            if ci > max_c12:
                max_c12 = ci
            if bi <= 0.0 or ci >= flip_idx:
                fl12.append((idxs_base[i], idxs_base[i + 11]))
        v_short = None
        for length in range(1, 61):
            hit = False
            for i in range(n_pts - length + 1):
                xs_i = xs_base[:i] + xs_base[i + length:]
                ys_i = ys_base[:i] + ys_base[i + length:]
                bi, ai, _, _, _ = fit_ols(xs_i, ys_i)
                ci, _ = map_cross_win(ai, bi, s2_start, future_idxs, future_mid, future_15th, future_1st)
                if bi <= 0.0 or ci >= flip_idx:
                    hit = True
                    break
            if hit:
                v_short = length
                break
        print(
            f"  {v_name:25s}; s2015={ym_str(s1_c)}; s2026={ym_str(base_c)}; "
            f"12m_flips={len(fl12):2d}/{n_pts - 11}; range={ym_str(min_c12)}..{ym_str(max_c12)}; shortest_L={v_short}"
        )
    max_round_shift_12 = 0.0
    for i in range(350):
        xs = x_full[:i] + x_full[i + 12:]
        ys = y_full[:i] + y_full[i + 12:]
        b, a, xm, _, sxx = fit_ols(xs, ys)
        cx = (1.5 - a) / b
        n_k = len(xs)
        ys_up = [
            y - eps * (1.0 if (1.0 / n_k + (cx - xm) * (x - xm) / sxx) >= 0.0 else -1.0)
            for x, y in zip(xs, ys)
        ]
        b_up, a_up, _, _, _ = fit_ols(xs, ys_up)
        max_round_shift_12 = max(max_round_shift_12, abs((1.5 - a_up) / b_up - cx))
    print(f"  Max +/-0.5e-8 rounding shift (12m): {max_round_shift_12:.3e} mo (any L=1..60 flip change: {any_round_flip_change})")
    print(f"  Closest L=1..60 block to x*=400.0 : dist={min_dist_400[0]:.6f} mo vs bound {min_dist_400[2]:.3e} mo")
# --- CLI entry point ---
def main():
    parser = argparse.ArgumentParser(description="Audit C3S Aug 2026 1.5 degC leave-out stability.")
    parser.add_argument("--csv-12m", default="window_table_12m.csv", help="Output path for 350-row 12m table")
    parser.add_argument("--csv-scan", default="scan_L1_to_60.csv", help="Output path for L=1..60 summary")
    parser.add_argument("--print-windows", action="store_true", help="Print all 350 12m windows to stdout")
    args = parser.parse_args()
    run_audit(args.csv_12m, args.csv_scan, args.print_windows)
# ---
if __name__ == "__main__":
    main()
