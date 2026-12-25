import hashlib
from decimal import Decimal, ROUND_HALF_UP, getcontext
from fractions import Fraction
from pathlib import Path

getcontext().prec = 60

EXPECTED_BYTES = 1455
EXPECTED_SHA256 = "f65f03e9534662120415d198a52b3843c5e99c7ae6d909ce8ea5aac6268c60f8"
METHODS = ("W", "F", "B", "D")
CONTROLS = ("F", "B", "D")
THRESHOLD = Fraction(1, 4)


def fmt_pct(frac_val, places=8):
    dec_val = (Decimal(frac_val.numerator) * Decimal(100)) / Decimal(frac_val.denominator)
    quant = Decimal(10) ** (-places)
    return str(dec_val.quantize(quant, rounding=ROUND_HALF_UP))


def fmt_dec(frac_val, places=7):
    dec_val = Decimal(frac_val.numerator) / Decimal(frac_val.denominator)
    quant = Decimal(10) ** (-places)
    return str(dec_val.quantize(quant, rounding=ROUND_HALF_UP))


def load_and_verify_input(input_path):
    raw = input_path.read_bytes()
    byte_len = len(raw)
    sha256_hex = hashlib.sha256(raw).hexdigest()
    single_lf = raw.endswith(b"\n") and (not raw.endswith(b"\n\n")) and (b"\r" not in raw)
    if byte_len != EXPECTED_BYTES:
        raise ValueError(f"Byte count mismatch: {byte_len} != {EXPECTED_BYTES}")
    if sha256_hex != EXPECTED_SHA256:
        raise ValueError(f"SHA256 mismatch: {sha256_hex} != {EXPECTED_SHA256}")
    if not single_lf:
        raise ValueError("Input file must use LF line endings and end with a single LF")
    text = raw.decode("utf-8")
    lines = text.splitlines()
    if lines[0] != "WFBD n sumY minY maxY":
        raise ValueError("Unexpected header for Table 1")
    groups = []
    idx = 1
    while idx < len(lines) and lines[idx] != "score Y116":
        parts = lines[idx].split()
        if len(parts) != 5:
            raise ValueError(f"Malformed group row: {lines[idx]}")
        code = parts[0]
        if len(code) != 4 or any(ch not in "01" for ch in code):
            raise ValueError(f"Invalid WFBD code: {code}")
        n_rows = int(parts[1])
        sum_y = Fraction(parts[2])
        min_y = Fraction(parts[3])
        max_y = Fraction(parts[4])
        groups.append((code, n_rows, sum_y, min_y, max_y))
        idx += 1
    if lines[idx] != "score Y116":
        raise ValueError("Missing Table 2 header")
    idx += 1
    y116 = {}
    while idx < len(lines) and not lines[idx].startswith("score Y1to23"):
        parts = lines[idx].split()
        if len(parts) != 2:
            raise ValueError(f"Malformed Y116 row: {lines[idx]}")
        y116[parts[0]] = Fraction(parts[1])
        idx += 1
    if lines[idx] != "score Y1to23 Y24to57 Y58to115 Y116to230 Y231to1148":
        raise ValueError("Missing Table 3 header")
    idx += 1
    segments = {}
    while idx < len(lines):
        parts = lines[idx].split()
        if len(parts) != 6:
            raise ValueError(f"Malformed segment row: {lines[idx]}")
        segments[parts[0]] = [Fraction(x) for x in parts[1:]]
        idx += 1
    return byte_len, sha256_hex, single_lf, groups, y116, segments


def run_verification():
    input_path = Path(__file__).resolve().parent / "CT02.txt"
    byte_len, sha256_hex, single_lf, groups, y116, segments = load_and_verify_input(input_path)
    print("=== 1. INPUT INTEGRITY AND CROSS-TABLE SELF-CHECKS ===")
    print(f"Input file: {input_path.name}")
    print(f"Bytes: {byte_len} (expected {EXPECTED_BYTES}) [PASS]")
    print(f"SHA256: {sha256_hex} [PASS]")
    print(f"Single trailing LF and no CR: {single_lf} [PASS]")

    codes = [g[0] for g in groups]
    if len(codes) != len(set(codes)) or len(codes) != 13:
        raise ValueError("Expected 13 distinct WFBD groups")
    total_n = sum(g[1] for g in groups)
    if total_n != 1148:
        raise ValueError(f"Total row count mismatch: {total_n} != 1148")
    total_y = sum(g[2] for g in groups)
    print(f"Distinct WFBD groups: {len(groups)} (total rows n = {total_n}) [PASS]")
    print(f"Total Y across 1148 control rows: {fmt_dec(total_y, 7)}")

    top115_n = {m: 0 for m in METHODS}
    top115_y = {m: Fraction(0) for m in METHODS}
    rest_y = {m: Fraction(0) for m in METHODS}
    for code, n_rows, sum_y, min_y, max_y in groups:
        if not (Fraction(0) <= min_y <= max_y):
            raise ValueError(f"Invalid minY/maxY ordering in {code}")
        lo_sum = (n_rows - 1) * min_y + max_y
        hi_sum = min_y + (n_rows - 1) * max_y
        if not (lo_sum <= sum_y <= hi_sum):
            raise ValueError(f"Convexity sum bound failed in {code}")
        for m_idx, m_name in enumerate(METHODS):
            if code[m_idx] == "1":
                top115_n[m_name] += n_rows
                top115_y[m_name] += sum_y
            else:
                rest_y[m_name] += sum_y
    print("Group endpoint convexity bounds ((n-1)*minY+maxY <= sumY <= minY+(n-1)*maxY): ALL 13 GROUPS [PASS]")

    for m_idx, m_name in enumerate(METHODS):
        if top115_n[m_name] != 115:
            raise ValueError(f"Top-115 count mismatch for {m_name}: {top115_n[m_name]}")
        seg_top115 = sum(segments[m_name][:3])
        seg_rest = sum(segments[m_name][3:])
        seg_total = seg_top115 + seg_rest
        if top115_y[m_name] != seg_top115 or rest_y[m_name] != seg_rest or seg_total != total_y:
            raise ValueError(f"Cross-table sum mismatch for {m_name}")
        compat_groups = [g[0] for g in groups if g[0][m_idx] == "0" and g[3] <= y116[m_name] <= g[4]]
        if not compat_groups or y116[m_name] > segments[m_name][3]:
            raise ValueError(f"Incompatible Y116 for {m_name}")
        print(f"Method {m_name}: top115_n={top115_n[m_name]}, Table1_top115==Table3_top115={fmt_dec(top115_y[m_name], 7)}, Y116_compat={len(compat_groups)} groups [PASS]")

    oracle_total = sum(segments["Y"])
    if oracle_total != total_y:
        raise ValueError("Oracle Y row total mismatch")
    seg_counts = [23, 34, 58, 115, 918]
    seg_means = [segments["Y"][i] / seg_counts[i] for i in range(5)]
    if not all(seg_means[i] >= seg_means[i + 1] for i in range(4)):
        raise ValueError("Oracle Y segment means not non-increasing")
    print("Oracle Y row total and non-increasing segment per-flight means [PASS]")

    print("\n=== 2. FULL-SAMPLE PRIMARY HYPOTHESIS TEST (N = 1148, QUOTA k = 115) ===")
    full_shares = {m: top115_y[m] / total_y for m in METHODS}
    oracle_115 = sum(segments["Y"][:3]) / total_y
    random_115 = Fraction(115, 1148)
    for m_name in METHODS:
        cap_ratio = full_shares[m_name] / oracle_115
        print(f"{m_name}: top115_Y = {fmt_dec(top115_y[m_name], 7)} | share = {fmt_pct(full_shares[m_name])}% | share/oracle = {fmt_pct(cap_ratio)}%")
    print(f"Ex-post oracle Y (k=115): top115_Y = {fmt_dec(sum(segments['Y'][:3]), 7)} | share = {fmt_pct(oracle_115)}%")
    print(f"Random expectation (115/1148): share = {fmt_pct(random_115)}%")
    print(f"Margin W - 25.00000000%: +{fmt_pct(full_shares['W'] - THRESHOLD)} pp")
    for ctrl in CONTROLS:
        print(f"Margin W - {ctrl}: +{fmt_pct(full_shares['W'] - full_shares[ctrl])} pp")

    print("\n=== 3. ANALYTICAL MONOTONICITY AND ALL 1148 LEAVE-ONE-OUT DELETIONS (N = 1147, k = 115) ===")
    for code, n_rows, sum_y, min_y, max_y in groups:
        for m_idx, m_name in enumerate(METHODS):
            bit_m = 1 if code[m_idx] == "1" else 0
            deriv_num = top115_y[m_name] + bit_m * (y116[m_name] - total_y)
            if deriv_num == 0:
                raise ValueError(f"Zero derivative numerator for {m_name} in {code}")
        for ctrl in CONTROLS:
            bit_w = 1 if code[0] == "1" else 0
            bit_c = 1 if code[METHODS.index(ctrl)] == "1" else 0
            delta_wc = (top115_y["W"] + bit_w * y116["W"]) - (top115_y[ctrl] + bit_c * y116[ctrl])
            diff_deriv_num = delta_wc - (bit_w - bit_c) * total_y
            if diff_deriv_num == 0:
                raise ValueError(f"Zero diff derivative numerator for W-{ctrl} in {code}")
    print("Fractional-linear derivative numerators strictly non-zero on [0, T) for all 13 groups [PASS]")

    print("\nGroup-Endpoint Audit Table (26 realized endpoints covering all 1148 deletions):")
    print("WFBD | Endpoint | Deleted_Y | W_share(%) | F_share(%) | B_share(%) | D_share(%) | W-25%(pp) | W-F(pp) | W-B(pp) | W-D(pp)")
    share_records = {m: [] for m in METHODS}
    thresh_records = []
    diff_records = {ctrl: [] for ctrl in CONTROLS}
    counterexamples = []

    for code, n_rows, sum_y, min_y, max_y in groups:
        for ep_label, y_del in (("minY", min_y), ("maxY", max_y)):
            denom = total_y - y_del
            cur_shares = {}
            for m_idx, m_name in enumerate(METHODS):
                if code[m_idx] == "1":
                    num = top115_y[m_name] - y_del + y116[m_name]
                else:
                    num = top115_y[m_name]
                cur_shares[m_name] = num / denom
                share_records[m_name].append((cur_shares[m_name], code, ep_label, y_del))
            if not (cur_shares["F"] > cur_shares["B"] > cur_shares["D"]):
                raise ValueError(f"Control ordering F > B > D changed at {code} {ep_label}")
            w_thresh = cur_shares["W"] - THRESHOLD
            thresh_records.append((w_thresh, code, ep_label, y_del))
            if cur_shares["W"] < THRESHOLD:
                counterexamples.append((code, ep_label, "W < 25%", cur_shares["W"]))
            cur_diffs = {}
            for ctrl in CONTROLS:
                d_val = cur_shares["W"] - cur_shares[ctrl]
                cur_diffs[ctrl] = d_val
                diff_records[ctrl].append((d_val, code, ep_label, y_del))
                if d_val <= 0:
                    counterexamples.append((code, ep_label, f"W <= {ctrl}", d_val))
            row_str = (
                f"{code} | {ep_label:4s} | {fmt_dec(y_del, 6):>19s} | "
                f"{fmt_pct(cur_shares['W']):>10s} | {fmt_pct(cur_shares['F']):>10s} | "
                f"{fmt_pct(cur_shares['B']):>10s} | {fmt_pct(cur_shares['D']):>10s} | "
                f"{fmt_pct(w_thresh):>9s} | {fmt_pct(cur_diffs['F']):>7s} | "
                f"{fmt_pct(cur_diffs['B']):>7s} | {fmt_pct(cur_diffs['D']):>7s}"
            )
            print(row_str)

    print("\nExact Leave-One-Out Extrema Summary across all 1148 Single-Row Deletions:")
    for m_name in METHODS:
        lo = min(share_records[m_name], key=lambda item: item[0])
        hi = max(share_records[m_name], key=lambda item: item[0])
        print(
            f"{m_name} share: WORST(min) = {fmt_pct(lo[0])}% at {lo[1]} {lo[2]} (y={fmt_dec(lo[3], 6)}) | "
            f"BEST(max) = {fmt_pct(hi[0])}% at {hi[1]} {hi[2]} (y={fmt_dec(hi[3], 6)})"
        )
    lo_th = min(thresh_records, key=lambda item: item[0])
    hi_th = max(thresh_records, key=lambda item: item[0])
    print(
        f"W - 25% threshold: WORST(min) = +{fmt_pct(lo_th[0])} pp at {lo_th[1]} {lo_th[2]} (y={fmt_dec(lo_th[3], 6)}) | "
        f"BEST(max) = +{fmt_pct(hi_th[0])} pp at {hi_th[1]} {hi_th[2]} (y={fmt_dec(hi_th[3], 6)})"
    )
    for ctrl in CONTROLS:
        lo_d = min(diff_records[ctrl], key=lambda item: item[0])
        hi_d = max(diff_records[ctrl], key=lambda item: item[0])
        print(
            f"W - {ctrl} diff: WORST(min) = +{fmt_pct(lo_d[0])} pp at {lo_d[1]} {lo_d[2]} (y={fmt_dec(lo_d[3], 6)}) | "
            f"BEST(max) = +{fmt_pct(hi_d[0])} pp at {hi_d[1]} {hi_d[2]} (y={fmt_dec(hi_d[3], 6)})"
        )

    print("\n=== 4. FULL-SAMPLE QUOTA SENSITIVITY CHECK (k = 23, 57, 115, 230) ===")
    quota_specs = ((23, 1), (57, 2), (115, 3), (230, 4))
    for k_val, seg_len in quota_specs:
        rand_exp = Fraction(k_val, 1148)
        orac_sum = sum(segments["Y"][:seg_len])
        orac_share = orac_sum / total_y
        print(f"Quota k = {k_val} ({fmt_pct(rand_exp)}% of flights) | Random expected = {fmt_pct(rand_exp)}% | Ex-post Y upper bound = {fmt_pct(orac_share)}%")
        for m_name in METHODS:
            m_sum = sum(segments[m_name][:seg_len])
            m_share = m_sum / total_y
            m_ratio = m_sum / orac_sum
            print(f"    {m_name}: share = {fmt_pct(m_share)}% | captured_share / ex_post_upper_bound = {fmt_pct(m_ratio)}%")

    print("\n=== 5. PRE-FROZEN HYPOTHESIS VERDICT ===")
    full_ok = (full_shares["W"] >= THRESHOLD) and all(full_shares["W"] > full_shares[c] for c in CONTROLS)
    loo_ok = len(counterexamples) == 0
    print(f"Full-sample criteria satisfied: {full_ok}")
    print(f"All 1148 single-row deletion criteria satisfied: {loo_ok} (counterexamples found: {len(counterexamples)})")
    if full_ok and loo_ok:
        print("VERDICT: PRE-FROZEN HYPOTHESIS AFFIRMED")
    else:
        print("VERDICT: PRE-FROZEN HYPOTHESIS REJECTED")


if __name__ == "__main__":
    run_verification()
