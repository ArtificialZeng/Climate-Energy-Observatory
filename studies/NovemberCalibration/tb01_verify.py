import sys
import hashlib
from fractions import Fraction


def fmt_frac(val, digits=10):
    sign = "-" if val < 0 else ""
    aval = -val if val < 0 else val
    scale = 10 ** digits
    num = aval.numerator * scale
    den = aval.denominator
    q, r = divmod(num, den)
    if 2 * r > den or (2 * r == den and q % 2 == 1):
        q += 1
    whole, frac = divmod(q, scale)
    return f"{sign}{whole}.{frac:0{digits}d}"


def fmt_signed(val, digits=10):
    s = fmt_frac(val, digits)
    if not s.startswith("-"):
        return "+" + s
    return s


def load_tb01_segment(raw_bytes):
    if b"\r" in raw_bytes:
        raise ValueError("CR byte detected; input must use LF line endings only.")
    text = raw_bytes.decode("utf-8")
    start_token = "BEGIN TB01\n"
    end_token = "\nEND TB01\n"
    if text.startswith(start_token):
        s_pos = 0
    else:
        marker = "\n" + start_token
        m_pos = text.find(marker)
        if m_pos < 0:
            raise ValueError("Missing BEGIN TB01 boundary line.")
        s_pos = m_pos + 1
    e_pos = text.find(end_token, s_pos)
    if e_pos < 0:
        raise ValueError("Missing END TB01 boundary line with trailing LF.")
    seg_text = text[s_pos:e_pos + len(end_token)]
    seg_bytes = seg_text.encode("utf-8")
    seg_sha256 = hashlib.sha256(seg_bytes).hexdigest()
    seg_lines = seg_text.split("\n")[:-1]
    if seg_lines[1] != "Year,HadCRUT5,ERA5,GISTEMP":
        raise ValueError(f"Unexpected header: {seg_lines[1]}")
    records = {}
    for line in seg_lines[2:-1]:
        parts = line.split(",")
        if len(parts) != 4:
            raise ValueError(f"Malformed row: {line}")
        yr = int(parts[0])
        if yr in records:
            raise ValueError(f"Duplicate year: {yr}")
        h_val = None if parts[1] == "-" else Fraction(parts[1])
        e_val = None if parts[2] == "-" else Fraction(parts[2])
        g_val = None if parts[3] == "-" else Fraction(parts[3])
        records[yr] = (h_val, e_val, g_val)
    return records, len(seg_bytes), seg_sha256


def validate_records(records):
    expected_years = list(range(1850, 1901)) + list(range(1940, 2027))
    if sorted(records.keys()) != expected_years:
        raise ValueError("Year set does not match 1850..1900 and 1940..2026.")
    for yr in range(1850, 1901):
        h_val, e_val, g_val = records[yr]
        if h_val is None or e_val is not None or g_val is not None:
            raise ValueError(f"Invalid pre-industrial row at {yr}.")
    for yr in range(1940, 2026):
        h_val, e_val, g_val = records[yr]
        if h_val is None or e_val is None or g_val is None:
            raise ValueError(f"Missing required overlap datum at {yr}.")
    h_26, e_26, g_26 = records[2026]
    if h_26 is not None or e_26 is None or g_26 is None:
        raise ValueError("Row 2026 must have HadCRUT5 unused (-) and ERA5, GISTEMP present.")


def compute_half_width(start_yr, prod_unit_hw, had_unit_hw):
    weights = {}
    weights[("P", 2026)] = Fraction(1)
    for yr in range(start_yr, start_yr + 30):
        key_p = ("P", yr)
        key_h = ("H", yr)
        if key_p in weights or key_h in weights:
            raise ValueError("Unexpected overlapping datum in linear combination.")
        weights[key_p] = Fraction(-1, 30)
        weights[key_h] = Fraction(1, 30)
    for yr in range(1850, 1901):
        key_pi = ("H", yr)
        if key_pi in weights:
            raise ValueError("Pre-industrial year overlapped modern window.")
        weights[key_pi] = Fraction(-1, 51)
    total_hw = Fraction(0)
    for (src, _), w in weights.items():
        unit_hw = prod_unit_hw if src == "P" else had_unit_hw
        total_hw += abs(w) * unit_hw
    return total_hw


def classify_interval(val, hw, threshold):
    lo = val - hw
    hi = val + hw
    if lo > threshold:
        status = "ABOVE_2C"
    elif hi <= threshold:
        status = "NOT_ABOVE_2C"
    else:
        status = "AMBIGUOUS"
    return lo, hi, status


def summarize_product(name, entries, hw, threshold):
    min_e = min(entries, key=lambda x: x[1])
    max_e = max(entries, key=lambda x: x[1])
    near_e = min(entries, key=lambda x: abs(x[1] - threshold))
    n_above = sum(1 for x in entries if x[4] == "ABOVE_2C")
    n_not_above = sum(1 for x in entries if x[4] == "NOT_ABOVE_2C")
    n_ambig = sum(1 for x in entries if x[4] == "AMBIGUOUS")
    spread = max_e[1] - min_e[1]
    print(f"PRODUCT SUMMARY: {name}")
    print(f"  Worst-case rounding half-width (degC): {fmt_frac(hw, 6)} (exact {hw})")
    print(
        f"  Min window : {min_e[0]}-{min_e[0]+29} | val={fmt_frac(min_e[1], 10)} (exact {min_e[1]}) "
        f"| bounds=[{fmt_frac(min_e[2], 10)}, {fmt_frac(min_e[3], 10)}] | {min_e[4]}"
    )
    print(
        f"  Max window : {max_e[0]}-{max_e[0]+29} | val={fmt_frac(max_e[1], 10)} (exact {max_e[1]}) "
        f"| bounds=[{fmt_frac(max_e[2], 10)}, {fmt_frac(max_e[3], 10)}] | {max_e[4]}"
    )
    print(
        f"  Nearest 2C : {near_e[0]}-{near_e[0]+29} | val={fmt_frac(near_e[1], 10)} (exact {near_e[1]}) "
        f"| dist={fmt_signed(near_e[1] - threshold, 10)} "
        f"| bounds=[{fmt_frac(near_e[2], 10)}, {fmt_frac(near_e[3], 10)}]"
    )
    print(f"  Max-Min spread across 57 windows     : {fmt_frac(spread, 10)} (exact {spread})")
    print(f"  Necessary pass condition spread>2*hw : {spread > 2 * hw} (2*hw={fmt_frac(2 * hw, 10)})")
    print(f"  Window counts (total=57, overlapping): ABOVE_2C={n_above}, NOT_ABOVE_2C={n_not_above}, AMBIGUOUS={n_ambig}")
    return n_above, n_not_above, n_ambig


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as f:
            raw_bytes = f.read()
    elif not sys.stdin.isatty():
        raw_bytes = sys.stdin.buffer.read()
    else:
        with open("tb01_input.txt", "rb") as f:
            raw_bytes = f.read()
    records, seg_len, seg_sha = load_tb01_segment(raw_bytes)
    validate_records(records)
    threshold = Fraction(2)
    had_unit = Fraction("0.00005")
    era_unit = Fraction("0.00005")
    gis_unit = Fraction("0.005")
    pi_mean = sum(records[yr][0] for yr in range(1850, 1901)) / Fraction(51)
    print("=== TB01 OFFLINE VERIFICATION LOG ===")
    print(f"Input segment bytes (UTF-8, LF): {seg_len}")
    print(f"Input segment SHA256           : {seg_sha}")
    print("Validated years                : 1850-1900 (51 yrs) and 1940-2026 (87 yrs); 2026 HadCRUT5 unused")
    print(f"HadCRUT5 1850-1900 Nov mean    : {fmt_frac(pi_mean, 10)} (exact {pi_mean})")
    print("")
    print("ALL 57 OVERLAPPING 30-YEAR CALIBRATION WINDOWS (1940-1969 TO 1996-2025):")
    hdr = (
        "Window | Had_Off | ERA5_Exact | ERA5_2026 | ERA5_Lo | ERA5_Hi | ERA5_Stat | "
        "GIST_Exact | GIST_2026 | GIST_Lo | GIST_Hi | GIST_Stat | ERA5_minus_GIST"
    )
    print(hdr)
    print("-" * len(hdr))
    era_entries = []
    gis_entries = []
    std_rows = []
    hw_era_ref = compute_half_width(1940, era_unit, had_unit)
    hw_gis_ref = compute_half_width(1940, gis_unit, had_unit)
    for s in range(1940, 1997):
        hw_era = compute_half_width(s, era_unit, had_unit)
        hw_gis = compute_half_width(s, gis_unit, had_unit)
        if hw_era != hw_era_ref or hw_gis != hw_gis_ref:
            raise ValueError("Half-width varied unexpectedly across windows.")
        h_mean = sum(records[yr][0] for yr in range(s, s + 30)) / Fraction(30)
        e_mean = sum(records[yr][1] for yr in range(s, s + 30)) / Fraction(30)
        g_mean = sum(records[yr][2] for yr in range(s, s + 30)) / Fraction(30)
        h_off = h_mean - pi_mean
        a_era = (records[2026][1] - e_mean) + h_off
        a_gis = (records[2026][2] - g_mean) + h_off
        diff_eg = a_era - a_gis
        diff_direct = (records[2026][1] - e_mean) - (records[2026][2] - g_mean)
        if diff_eg != diff_direct:
            raise AssertionError("Historical bridge cancellation check failed.")
        e_lo, e_hi, e_st = classify_interval(a_era, hw_era, threshold)
        g_lo, g_hi, g_st = classify_interval(a_gis, hw_gis, threshold)
        era_entries.append((s, a_era, e_lo, e_hi, e_st))
        gis_entries.append((s, a_gis, g_lo, g_hi, g_st))
        print(
            f"{s}-{s+29} | {fmt_signed(h_off, 10)} | {str(a_era):17s} | "
            f"{fmt_frac(a_era, 10)} | {fmt_frac(e_lo, 10)} | {fmt_frac(e_hi, 10)} | {e_st:9s} | "
            f"{str(a_gis):17s} | {fmt_frac(a_gis, 10)} | {fmt_frac(g_lo, 10)} | {fmt_frac(g_hi, 10)} | {g_st:9s} | "
            f"{fmt_signed(diff_eg, 10)}"
        )
        if s in (1951, 1961, 1971, 1981, 1991):
            opposite = (e_st == "ABOVE_2C" and g_st == "NOT_ABOVE_2C") or (
                e_st == "NOT_ABOVE_2C" and g_st == "ABOVE_2C"
            )
            std_rows.append((s, a_era, e_lo, e_hi, e_st, a_gis, g_lo, g_hi, g_st, diff_eg, h_off, opposite))
    print("")
    e_ab, e_na, e_am = summarize_product("ERA5", era_entries, hw_era_ref, threshold)
    print("")
    g_ab, g_na, g_am = summarize_product("GISTEMP", gis_entries, hw_gis_ref, threshold)
    print("")
    era_pass = (e_ab > 0 and e_na > 0)
    gis_pass = (g_ab > 0 and g_na > 0)
    era_invar = (e_am == 0 and (e_ab == 57 or e_na == 57))
    gis_invar = (g_am == 0 and (g_ab == 57 or g_na == 57))
    if era_pass or gis_pass:
        verdict = "PASS (Hypothesis supported)"
    elif era_invar and gis_invar:
        verdict = "REFUTED (Hypothesis falsified: both products invariant across all 57 windows)"
    else:
        verdict = "UNDECIDED (Inconclusive under worst-case rounding)"
    print(f"PRIMARY FROZEN HYPOTHESIS VERDICT: {verdict}")
    print("")
    print("SECONDARY TEST: FIVE STANDARD 30-YEAR WINDOWS (1951, 1961, 1971, 1981, 1991):")
    any_opp = False
    for r in std_rows:
        s, ae, elo, ehi, est, ag, glo, ghi, gst, deg, hoff, opp = r
        any_opp = any_opp or opp
        print(
            f"  {s}-{s+29}: ERA5={fmt_frac(ae, 10)} [{fmt_frac(elo, 10)}, {fmt_frac(ehi, 10)}] ({est}) | "
            f"GISTEMP={fmt_frac(ag, 10)} [{fmt_frac(glo, 10)}, {fmt_frac(ghi, 10)}] ({gst}) | "
            f"ERA5-GISTEMP={fmt_signed(deg, 10)} | OppositeSides={opp}"
        )
    print(f"  Any standard window with products definitely on opposite sides of 2C: {any_opp}")
    c_max = max(x[1] - records[2026][1] for x in era_entries)
    c_min = min(x[1] - records[2026][1] for x in era_entries)
    crit_lo = threshold + hw_era_ref - c_max
    crit_hi = threshold - hw_era_ref - c_min
    print("")
    print("COUNTEREXAMPLE THRESHOLD DIAGNOSTIC (ERA5):")
    print(
        f"  Hypothetical ERA5 Nov-2026 (vs 1991-2020) required for PASS: "
        f"({fmt_frac(crit_lo, 10)}, {fmt_frac(crit_hi, 10)}]"
    )
    print(
        f"  Actual ERA5 Nov-2026 = {fmt_frac(records[2026][1], 4)} "
        f"(exceeds upper flip boundary by {fmt_signed(records[2026][1] - crit_hi, 10)} degC)"
    )


if __name__ == "__main__":
    main()
