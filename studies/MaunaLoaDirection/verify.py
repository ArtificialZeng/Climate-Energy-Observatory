from fractions import Fraction
import hashlib
import math
import statistics

TRANSCRIPT = """F27 431.2 432.4 432.8 434.3 435.1 434.8 433.0 430.6 429.3 429.6 431.2 432.7
F26 428.4 429.6 429.9 431.4 432.2 431.9 430.1 427.9 426.8 426.8 428.4 429.9
O26 428.2 429.3 429.9 430.7 432.0 431.2 429.1 427.3 425.6
S2025 426.42 427.00 427.73 429.24 430.21 429.52 427.56 425.20 424.07 424.34 425.92 427.14
S2026 428.18 429.25 429.91 430.66 432.00 431.18 429.09 427.30 425.61 426.40 429.09
H1958 313.33 314.67
H1959 314.81 315.58
H1960 315.00 316.19
H1961 316.10 317.01
H1962 316.69 317.70
H1963 317.07 318.35
H1964 317.68 318.71
H1965 318.87 319.42
H1966 319.78 321.03
H1967 320.73 321.96
H1968 321.32 322.89
H1969 322.86 324.12
H1970 324.01 325.13
H1971 324.80 326.01
H1972 326.50 327.55
H1973 328.17 328.65
H1974 328.47 329.58
H1975 329.50 330.77
H1976 330.32 331.69
H1977 332.42 333.86
H1978 333.93 334.96
H1979 335.30 336.74
H1980 337.12 338.23
H1981 338.38 339.63
H1982 339.28 340.51
H1983 341.16 342.99
H1984 343.02 344.25
H1985 344.21 345.53
H1986 345.64 346.88
H1987 347.54 348.69
H1988 349.85 351.12
H1989 351.10 352.32
H1990 352.64 354.02
H1991 353.55 354.79
H1992 353.96 355.20
H1993 355.15 356.61
H1994 357.42 358.88
H1995 359.43 360.56
H1996 360.64 362.21
H1997 362.32 364.17
H1998 365.36 366.87
H1999 366.58 367.91
H2000 368.20 369.44
H2001 369.60 371.15
H2002 372.01 373.71
H2003 374.29 375.63
H2004 375.80 377.39
H2005 378.27 379.93
H2006 380.11 381.63
H2007 382.32 383.58
H2008 383.98 385.08
H2009 386.05 387.48
H2010 388.69 389.83
H2011 390.30 391.86
H2012 393.03 394.42
H2013 395.28 396.90
H2014 397.32 398.89
H2015 400.17 401.82
H2016 403.57 404.49
H2017 405.10 406.68
H2018 408.05 409.16
H2019 410.16 411.81
H2020 412.89 413.88
H2021 414.81 416.43
H2022 417.03 418.47
H2023 420.12 421.65
H2024 423.62 425.01
H2025 425.92 427.14
N2025 426.65 427.09 428.15 429.64 430.51 429.61 427.87 425.48 424.37 424.87 426.46 427.49
N2026 428.62 429.35 430.15 431.12 432.34 431.43 429.13 427.55 426.07 426.69 429.18
"""

EXPECTED_BYTES = 1916
EXPECTED_SHA256 = "b9b5154b0e41a6e71b90dd741c43226508413dcca16268de7908f8805aee5fb2"


def parse_transcript(raw_text):
    raw_bytes = raw_text.encode("ascii")
    byte_len = len(raw_bytes)
    digest = hashlib.sha256(raw_bytes).hexdigest()
    if byte_len != EXPECTED_BYTES or digest != EXPECTED_SHA256:
        raise ValueError(f"Transcript mismatch: {byte_len} bytes, sha256={digest}")
    series = {}
    hist = {}
    for line in raw_text.splitlines():
        tokens = line.split(" ")
        key = tokens[0]
        vals = []
        for tok in tokens[1:]:
            if tok.lower() == "nan":
                vals.append(None)
            else:
                v = Fraction(tok)
                vals.append(None if v < 0 else v)
        if key.startswith("H"):
            year = int(key[1:])
            if len(vals) == 2 and vals[0] is not None and vals[1] is not None:
                hist[year] = (vals[0], vals[1])
        else:
            series[key] = [v for v in vals if v is not None]
    return byte_len, digest, series, hist


def run_audit():
    byte_len, digest, series, hist = parse_transcript(TRANSCRIPT)
    print("1. TRANSCRIPT INTEGRITY")
    print(f"   bytes={byte_len} (expected {EXPECTED_BYTES})")
    print(f"   sha256={digest}")

    l27 = Fraction("432.2")
    g27 = Fraction("3.51")
    l26_orig = Fraction("429.4")
    g26_orig = Fraction("2.37")

    s25 = series["S2025"]
    s26_11 = series["S2026"]
    f27 = series["F27"]
    f26 = series["F26"]
    o26 = series["O26"]
    n25 = series["N2025"]
    n26_11 = series["N2026"]

    s25_sum = sum(s25)
    s25_mean = s25_sum / 12
    l26_imp = l27 - g27
    g26_imp = l26_imp - s25_mean
    delta_point = g26_imp - g26_orig

    print("\n2. PRIMARY CENTRAL-VALUE CONSISTENCY TEST")
    print(f"   S2025_sum={float(s25_sum):.2f}, S2025_mean={float(s25_mean):.6f} ({s25_mean})")
    print(f"   L26_implied = 432.2 - 3.51 = {float(l26_imp):.4f} ({l26_imp})")
    print(f"   G26_implied = L26_implied - S2025_mean = {float(g26_imp):.6f} ({g26_imp})")
    print(f"   Delta (G26_implied - 2.37) = {float(delta_point):.6f} ({delta_point})")

    h_01 = Fraction("0.05")
    h_001 = Fraction("0.005")
    l26_imp_min = (l27 - h_01) - (g27 + h_001)
    l26_imp_max = (l27 + h_01) - (g27 - h_001)
    s25_mean_min = s25_mean - h_001
    s25_mean_max = s25_mean + h_001
    g26_imp_min = l26_imp_min - s25_mean_max
    g26_imp_max = l26_imp_max - s25_mean_min
    delta_min = g26_imp_min - (g26_orig + h_001)
    delta_max = g26_imp_max - (g26_orig - h_001)

    delta_max_s25_001 = l26_imp_max - (Fraction("427.03") - h_001) - (g26_orig - h_001)
    delta_max_s25_01 = l26_imp_max - (Fraction("427.0") - h_01) - (g26_orig - h_001)

    print("\n3. HALF-UNIT ROUNDING HYPER-RECTANGLE")
    print(f"   L26_implied_range=[{float(l26_imp_min):.4f}, {float(l26_imp_max):.4f}]")
    print(f"   G26_implied_range=[{float(g26_imp_min):.6f}, {float(g26_imp_max):.6f}]")
    print(f"   Delta_range=[{float(delta_min):.6f}, {float(delta_max):.6f}] ({delta_min} to {delta_max})")
    print(f"   Delta_max (if S2025 rounded 427.03+-0.005)={float(delta_max_s25_001):.6f}")
    print(f"   Delta_max (if S2025 rounded 427.0+-0.05)={float(delta_max_s25_01):.6f}")
    print(f"   Feasible_underprediction_combinations={int(delta_max > 0)}")

    b25_point_upper = l27 - g27 - g26_orig
    b25_round_upper = l26_imp_max - (g26_orig - h_001)
    l26_point_lower = s25_mean + g26_orig
    l26_round_lower = s25_mean_min + (g26_orig - h_001)

    print("\n4. FEASIBLE BASELINE RANGES FOR LITERAL UNDERPREDICTION (G26 > 2.37)")
    print(f"   Required_2025_baseline_point < {float(b25_point_upper):.4f} ppm")
    print(f"   Required_2025_baseline_rounded < {float(b25_round_upper):.4f} ppm")
    print(f"   Required_2026_level_point > {float(l26_point_lower):.6f} ppm")
    print(f"   Required_2026_level_rounded > {float(l26_round_lower):.6f} ppm")
    print(f"   Min_single_param_shift: point > {float(-delta_point):.6f} ppm, rounded > {float(-delta_max):.6f} ppm")

    f27_mean = sum(f27) / 12
    f26_mean = sum(f26) / 12
    old_b25 = l26_orig - g26_orig
    o26_diffs = [o - f for o, f in zip(o26, f26[:9])]
    anom_9 = sum(o26_diffs) / 9

    q4_inc_f26 = [f26[9] - f26[8], f26[10] - f26[8], f26[11] - f26[8]]
    q4_inc_f27 = [f27[9] - f27[8], f27[10] - f27[8], f27[11] - f27[8]]
    q4_inc_s25 = [s25[9] - s25[8], s25[10] - s25[8], s25[11] - s25[8]]

    l26_fill_a_o26 = (sum(o26) + sum(o26[8] + d for d in q4_inc_f26)) / 12
    l26_fill_a_s26 = (sum(s26_11[:9]) + sum(s26_11[8] + d for d in q4_inc_f26)) / 12
    l26_fill_b_s26 = (sum(s26_11[:9]) + sum(s26_11[8] + d for d in q4_inc_f27)) / 12
    l26_fill_c_s26 = (sum(s26_11[:9]) + sum(s26_11[8] + d for d in q4_inc_s25)) / 12
    l26_fill_d_o26 = (sum(o26) + sum(f + anom_9 for f in f26[9:])) / 12
    l26_fill_e_o26 = (sum(o26) + sum(f26[9:])) / 12
    l26_fill_e_s26 = (sum(s26_11[:9]) + sum(f26[9:])) / 12
    req_q4_mean_s26 = (s25_sum + 12 * g26_orig - sum(s26_11[:9])) / 3

    print("\n5. TABLE CROSS-CHECKS & Q4 EXTRAPOLATION RECONSTRUCTIONS")
    print(f"   Old_2025_baseline (429.4 - 2.37)={float(old_b25):.4f} vs S2025_mean={float(s25_mean):.4f}")
    print(f"   Table3_F27_mean={float(f27_mean):.6f}, F27_mean - 3.51={float(f27_mean - g27):.6f}")
    print(f"   Table4_F26_mean={float(f26_mean):.6f}")
    print(f"   Table4_O26_minus_F26_Jan_Sep={[float(d) for d in o26_diffs]}, mean={float(anom_9):.6f}")
    print(f"   Fill_A (Sep26 + F26 Q4 cycle): O26->L26={float(l26_fill_a_o26):.6f} (+3.51={float(l26_fill_a_o26 + g27):.4f}), S26->L26={float(l26_fill_a_s26):.6f} (+3.51={float(l26_fill_a_s26 + g27):.4f}, G26={float(l26_fill_a_s26 - s25_mean):.6f})")
    print(f"   Fill_B (Sep26 + F27 5yr cycle): S26->L26={float(l26_fill_b_s26):.6f}, G26={float(l26_fill_b_s26 - s25_mean):.6f}")
    print(f"   Fill_C (Sep26 + 2025 obs Q4): S26->L26={float(l26_fill_c_s26):.6f}, G26={float(l26_fill_c_s26 - s25_mean):.6f}")
    print(f"   Fill_D (Jan-Sep offset on F26 Q4): O26->L26={float(l26_fill_d_o26):.6f}, G26={float(l26_fill_d_o26 - s25_mean):.6f}")
    print(f"   Fill_E (Raw unshifted F26 Q4): O26->L26={float(l26_fill_e_o26):.6f} (G26={float(l26_fill_e_o26 - s25_mean):.6f}), S26->L26={float(l26_fill_e_s26):.6f} (G26={float(l26_fill_e_s26 - s25_mean):.6f})")
    print(f"   Required_Q4_mean_for_G26_gt_2.37={float(req_q4_mean_s26):.4f} vs F26_Q4_mean={float(sum(f26[9:]) / 3):.4f}")

    sl = 0.25
    sg = 0.26
    gap_pt = float(-delta_point)
    gap_rd = float(-delta_max)
    rho_crit_pt = (sl * sl + sg * sg - (gap_pt / 2.0) ** 2) / (2.0 * sl * sg)
    rho_crit_rd = (sl * sl + sg * sg - (gap_rd / 2.0) ** 2) / (2.0 * sl * sg)

    print("\n6. CORRELATED PREDICTION-BAND SENSITIVITY (2*sigma_L27=0.50, 2*sigma_G27=0.52)")
    for rho in [1.000, 0.990, 0.961, 0.900, 0.750, 0.500, 0.000, -0.500, -1.000]:
        var_d = max(0.0, sl * sl + sg * sg - 2.0 * rho * sl * sg)
        sd_d = math.sqrt(var_d)
        b2s = 2.0 * sd_d
        z = gap_pt / sd_d if sd_d > 0.0 else float("inf")
        note = " [FORBIDDEN_INDEPENDENCE]" if rho == 0.0 else ""
        print(f"   rho={rho:+.3f}: 2sigma_band=+-{b2s:.4f}, G26_upper2s={float(g26_imp) + b2s:.4f}, z={z:.2f}{note}")
    print(f"   rho_crit_2sigma (point)={rho_crit_pt:.6f}, rho_crit_2sigma (with_rounding)={rho_crit_rd:.6f}")

    s26_11_sum = sum(s26_11)
    s26_nov = s26_11[10]
    x_dec_exact = s25_sum + 12 * g26_orig - s26_11_sum
    x_dec_2365 = s25_sum + 12 * Fraction("2.365") - s26_11_sum
    x_dec_2375 = s25_sum + 12 * Fraction("2.375") - s26_11_sum
    x_dec_all23 = (s25_sum - 12 * h_001) + 12 * Fraction("2.365") - (s26_11_sum + 11 * h_001)
    jump_req = x_dec_exact - s26_nov

    years_sorted = sorted(hist.keys())
    jumps_all = [float(hist[y][1] - hist[y][0]) for y in years_sorted]
    jumps_no22 = [float(hist[y][1] - hist[y][0]) for y in years_sorted if y != 2022]
    jumps_no22_23 = [float(hist[y][1] - hist[y][0]) for y in years_sorted if y not in (2022, 2023)]

    mean_all = statistics.mean(jumps_all)
    sd_all = statistics.stdev(jumps_all)
    med_all = statistics.median(jumps_all)
    max_y = max(years_sorted, key=lambda y: hist[y][1] - hist[y][0])
    min_y = min(years_sorted, key=lambda y: hist[y][1] - hist[y][0])
    z_hist = (float(jump_req) - mean_all) / sd_all
    exceed_count = sum(1 for j in jumps_all if j > float(jump_req))

    print("\n7. DECEMBER 2026 FLIP THRESHOLD & HISTORICAL NOV->DEC DISTRIBUTION (1958-2025)")
    print(f"   Scripps_Dec26_threshold (G26 > 2.37): Dec26 > {float(x_dec_exact):.4f} ppm (Nov->Dec jump > +{float(jump_req):.4f} ppm)")
    print(f"   Scripps_Dec26_rounding_edges: >=2.365 -> {float(x_dec_2365):.4f} (+{float(x_dec_2365 - s26_nov):.4f}), >2.375 -> {float(x_dec_2375):.4f} (+{float(x_dec_2375 - s26_nov):.4f}), extreme_23m_floor -> {float(x_dec_all23):.4f} (+{float(x_dec_all23 - s26_nov):.4f})")
    print(f"   Hist_complete_pairs={len(jumps_all)} ({years_sorted[0]}-{years_sorted[-1]}): mean=+{mean_all:.4f}, sd={sd_all:.4f}, median=+{med_all:.4f}, min=+{float(hist[min_y][1] - hist[min_y][0]):.2f} ({min_y}), max=+{float(hist[max_y][1] - hist[max_y][0]):.2f} ({max_y})")
    print(f"   Relocation_years: 2022_MLO_to_MKO=+{float(hist[2022][1] - hist[2022][0]):.2f}, 2023_MLO=+{float(hist[2023][1] - hist[2023][0]):.2f}")
    print(f"   Excl_2022 (n={len(jumps_no22)}): mean=+{statistics.mean(jumps_no22):.4f}, sd={statistics.stdev(jumps_no22):.4f}, z={(float(jump_req) - statistics.mean(jumps_no22)) / statistics.stdev(jumps_no22):.2f}")
    print(f"   Excl_2022_2023 (n={len(jumps_no22_23)}): mean=+{statistics.mean(jumps_no22_23):.4f}, sd={statistics.stdev(jumps_no22_23):.4f}, z={(float(jump_req) - statistics.mean(jumps_no22_23)) / statistics.stdev(jumps_no22_23):.2f}")
    print(f"   Historical_exceedances_of_+{float(jump_req):.2f}={exceed_count}/{len(jumps_all)} (z=+{z_hist:.2f} sigma)")

    dec_proj_mean = float(s26_nov) + mean_all
    g26_proj_mean = (float(s26_11_sum) + dec_proj_mean - float(s25_sum)) / 12.0
    dec_proj_max = float(s26_nov) + float(hist[max_y][1] - hist[max_y][0])
    g26_proj_max = (float(s26_11_sum) + dec_proj_max - float(s25_sum)) / 12.0
    print(f"   Proj_2026_with_hist_mean_jump: Dec26={dec_proj_mean:.2f} -> G26={g26_proj_mean:.4f} ppm (error vs 2.37 = {g26_proj_mean - 2.37:+.4f})")
    print(f"   Proj_2026_with_1997_max_jump: Dec26={dec_proj_max:.2f} -> G26={g26_proj_max:.4f} ppm (error vs 2.37 = {g26_proj_max - 2.37:+.4f})")

    n25_sum = sum(n25)
    n25_mean = n25_sum / 12
    n26_11_sum = sum(n26_11)
    n26_nov = n26_11[10]
    n_dec_crit = n25_sum + 12 * g26_orig - n26_11_sum
    n_jump_crit = n_dec_crit - n26_nov
    print("\n8. INDEPENDENT PARALLEL NOAA CHECK (CALENDAR-YEAR MEAN DIFFERENCE, NO SPLICING)")
    print(f"   N2025_mean={float(n25_mean):.6f} (sum={float(n25_sum):.2f}), N2026_Jan_Nov_sum={float(n26_11_sum):.2f}")
    print(f"   NOAA_Dec26_threshold (G26_NOAA > 2.37): Dec26 > {float(n_dec_crit):.4f} ppm (Nov->Dec jump > +{float(n_jump_crit):.4f} ppm from {float(n26_nov):.2f})")


if __name__ == "__main__":
    run_audit()
