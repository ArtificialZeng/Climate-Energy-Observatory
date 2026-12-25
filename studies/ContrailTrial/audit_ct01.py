import hashlib
import math
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path


getcontext().prec = 80

EXPECTED_BYTES = 918
EXPECTED_SHA256 = "45af8bd3e6fc3d67c4da557672d89f0ad71d879d4ed44251400a76b31c2f99c2"


def frac_to_dec_interval(val, scale=1, digits=12):
    scaled = val * scale
    num = scaled.numerator
    den = scaled.denominator
    factor = 10 ** digits
    lo_int = (num * factor) // den
    hi_int = -((-num * factor) // den)
    lo_dec = Decimal(lo_int) / Decimal(factor)
    hi_dec = Decimal(hi_int) / Decimal(factor)
    fmt = f"{{:.{digits}f}}"
    return fmt.format(lo_dec), fmt.format(hi_dec)


def frac_to_fixed(val, scale=1, digits=10):
    scaled = val * scale
    dec = Decimal(scaled.numerator) / Decimal(scaled.denominator)
    fmt = f"{{:.{digits}f}}"
    return fmt.format(dec)


def solve_quad_pos_interval(a_int, b_int, c_int, digits=16):
    disc = b_int * b_int - 4 * a_int * c_int
    if disc < 0:
        raise ValueError("Negative discriminant")
    scale = 10 ** digits
    scaled_disc = disc * (scale * scale)
    s_lo = math.isqrt(scaled_disc)
    s_hi = s_lo if s_lo * s_lo == scaled_disc else s_lo + 1
    num_lo = -b_int * scale + s_lo
    num_hi = -b_int * scale + s_hi
    den = 2 * a_int * scale
    f_lo = Fraction(num_lo, den)
    f_hi = Fraction(num_hi, den)
    lo_s, _ = frac_to_dec_interval(f_lo, 1, digits)
    _, hi_s = frac_to_dec_interval(f_hi, 1, digits)
    return disc, lo_s, hi_s


def load_ct01():
    script_file = globals().get("__file__")
    if script_file:
        here = Path(script_file).resolve().parent / "CT01.txt"
        path = here if here.exists() else Path("CT01.txt")
    else:
        path = Path("CT01.txt")
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if len(raw) != EXPECTED_BYTES:
        raise ValueError(f"Unexpected byte count: {len(raw)}")
    if not raw.endswith(b"\n") or raw.endswith(b"\n\n"):
        raise ValueError("Input file must end with a single LF")
    if sha != EXPECTED_SHA256:
        raise ValueError(f"Unexpected SHA256: {sha}")
    lines = raw.decode("ascii").splitlines()
    header = lines[0].split()
    if header != ["subset", "type", "n", "region_km", "contrail_km"]:
        raise ValueError(f"Unexpected header: {header}")
    cells = []
    for line in lines[1:]:
        sub, typ, n_s, reg_s, con_s = line.split()
        cells.append({
            "subset": sub,
            "type": typ,
            "n": int(n_s),
            "reg": Fraction(reg_s),
            "con": Fraction(con_s),
        })
    if len(cells) != 16:
        raise ValueError(f"Expected 16 cells, got {len(cells)}")
    return len(raw), sha, cells


def main():
    nbytes, sha, cells = load_ct01()
    print("=== 0. INPUT INTEGRITY ===")
    print(f"File: CT01.txt | Bytes: {nbytes} | SHA256: {sha}")

    subsets_order = ["C", "T1only", "T2only", "T3"]
    types_order = ["B772", "B77W", "B788", "B789"]
    groups_map = {
        "C": ["C"],
        "L1": ["T1only", "T2only", "T3"],
        "L2": ["T2only", "T3"],
        "L3": ["T3"],
    }
    printed_N = {"C": 1172, "L1": 1232, "L2": 190, "L3": 112}
    printed_F1 = {"C": 299317, "L1": 281214, "L2": 32223, "L3": 10640}
    printed_rate_pct = {
        "C": Fraction("5.9"),
        "L1": Fraction("5.3"),
        "L2": Fraction("3.8"),
        "L3": Fraction("2.1"),
    }
    printed_red_pct = {
        "L1": Fraction("11.6"),
        "L2": Fraction("36.4"),
        "L3": Fraction("64.5"),
    }
    printed_adj_pct = {
        "L1": Fraction("11.6"),
        "L2": Fraction("29.5"),
        "L3": Fraction("62.0"),
    }

    print("\n=== 1. DISJOINT SUBSET SAMPLE FLOW (2363 CSV) ===")
    total_rows = 0
    for sub in subsets_order:
        n_sub = sum(c["n"] for c in cells if c["subset"] == sub)
        d_sub = sum(c["reg"] for c in cells if c["subset"] == sub)
        c_sub = sum(c["con"] for c in cells if c["subset"] == sub)
        total_rows += n_sub
        print(
            f"{sub:6s}: n={n_sub:4d} | region_km={frac_to_fixed(d_sub, 1, 10)} "
            f"| contrail_km={frac_to_fixed(c_sub, 1, 10)}"
        )
    print(f"Total CSV rows: {total_rows} (Paper N_C+N_L1 = 2404; deficit = 41 = 24 C + 17 T1only)")

    print("\n=== 2. BASELINE NESTED GROUPS: UNADJUSTED METRICS ===")
    N0, D0, C0, lam0 = {}, {}, {}, {}
    for g in ["C", "L1", "L2", "L3"]:
        subs = groups_map[g]
        N0[g] = sum(c["n"] for c in cells if c["subset"] in subs)
        D0[g] = sum(c["reg"] for c in cells if c["subset"] in subs)
        C0[g] = sum(c["con"] for c in cells if c["subset"] in subs)
        lam0[g] = C0[g] / D0[g]
        km_ok = (printed_F1[g] - Fraction(1, 2)) <= C0[g] <= (printed_F1[g] + Fraction(1, 2))
        r_lo = (printed_rate_pct[g] - Fraction("0.05")) / 100
        r_hi = (printed_rate_pct[g] + Fraction("0.05")) / 100
        rate_ok = r_lo <= lam0[g] <= r_hi
        pr_s = frac_to_fixed(printed_rate_pct[g], 1, 1)
        print(
            f"{g:2s}: N={N0[g]:4d} (paper {printed_N[g]:4d}, diff {printed_N[g]-N0[g]:+3d}) "
            f"| C_km={frac_to_fixed(C0[g], 1, 6)} (F1 {printed_F1[g]}, match={km_ok}) "
            f"| D_km={frac_to_fixed(D0[g], 1, 6)} "
            f"| rate={frac_to_fixed(lam0[g], 100, 8)}% (T1 {pr_s}%, match={rate_ok})"
        )

    for g in ["L1", "L2", "L3"]:
        red0 = 1 - lam0[g] / lam0["C"]
        red_lo = (printed_red_pct[g] - Fraction("0.05")) / 100
        red_hi = (printed_red_pct[g] + Fraction("0.05")) / 100
        red_ok = red_lo <= red0 <= red_hi
        lo_s, hi_s = frac_to_dec_interval(red0, 100, 12)
        pred_s = frac_to_fixed(printed_red_pct[g], 1, 1)
        print(
            f"Unadj reduction {g} vs C: [{lo_s}%, {hi_s}%] "
            f"(paper {pred_s}%, in +/-0.05 pp={red_ok})"
        )

    print("\n=== 3. AIRCRAFT-TYPE ADJUSTED MAIN ESTIMATES (2363 CSV) ===")
    for g in ["L1", "L2", "L3"]:
        subs = groups_map[g]
        n_tot = N0["C"] + N0[g]
        adj_c = Fraction(0)
        adj_g = Fraction(0)
        w_parts = []
        for t in types_order:
            n_ct = sum(c["n"] for c in cells if c["subset"] == "C" and c["type"] == t)
            n_gt = sum(c["n"] for c in cells if c["subset"] in subs and c["type"] == t)
            w_t = Fraction(n_ct + n_gt, n_tot)
            w_parts.append(f"{t}:{n_ct+n_gt}/{n_tot}")
            d_ct = sum(c["reg"] for c in cells if c["subset"] == "C" and c["type"] == t)
            c_ct = sum(c["con"] for c in cells if c["subset"] == "C" and c["type"] == t)
            d_gt = sum(c["reg"] for c in cells if c["subset"] in subs and c["type"] == t)
            c_gt = sum(c["con"] for c in cells if c["subset"] in subs and c["type"] == t)
            adj_c += w_t * (c_ct / d_ct)
            adj_g += w_t * (c_gt / d_gt)
        adj_red = 1 - adj_g / adj_c
        adj_lo = (printed_adj_pct[g] - Fraction("0.05")) / 100
        adj_hi = (printed_adj_pct[g] + Fraction("0.05")) / 100
        adj_ok = adj_lo <= adj_red <= adj_hi
        lo_s, hi_s = frac_to_dec_interval(adj_red, 100, 12)
        padj_s = frac_to_fixed(printed_adj_pct[g], 1, 1)
        print(
            f"Adj {g} vs C: weights=({', '.join(w_parts)}) | C_adj={frac_to_fixed(adj_c, 100, 8)}% "
            f"| {g}_adj={frac_to_fixed(adj_g, 100, 8)}% | red_adj=[{lo_s}%, {hi_s}%] "
            f"(paper {padj_s}%, rounds_to_paper={adj_ok})"
        )

    print("\n=== 4. DECISIVE 41-ROW TEST (+24 C, +17 T1only; D>0, C>=0) ===")
    for label, h_km, h_pp in [
        ("Standard (+/-0.5 km, +/-0.05 pp)", Fraction(1, 2), Fraction("0.05")),
        ("Doubled  (+/-1.0 km, +/-0.10 pp)", Fraction(1, 1), Fraction("0.10")),
    ]:
        eps = h_pp / 100
        c_rate_lo = printed_rate_pct["C"] / 100 - eps
        c_rate_hi = printed_rate_pct["C"] / 100 + eps
        c_f1_strict_hi = (printed_F1["C"] + h_km) / D0["C"]
        l2_red = printed_red_pct["L2"] / 100
        l3_red = printed_red_pct["L3"] / 100
        lamc_l2_lo = lam0["L2"] / (1 - l2_red + eps)
        lamc_l2_hi = lam0["L2"] / (1 - l2_red - eps)
        lamc_l3_lo = lam0["L3"] / (1 - l3_red + eps)
        lamc_l3_hi = lam0["L3"] / (1 - l3_red - eps)
        feasible_with_f1 = max(c_rate_lo, lamc_l2_lo, lamc_l3_lo) < min(
            c_rate_hi, c_f1_strict_hi, lamc_l2_hi, lamc_l3_hi
        )
        feasible_no_f1 = max(c_rate_lo, lamc_l2_lo, lamc_l3_lo) <= min(
            c_rate_hi, lamc_l2_hi, lamc_l3_hi
        )
        print(f"-- {label} --")
        print(
            f"  Printed C rate interval:      [{frac_to_fixed(c_rate_lo, 100, 10)}%, "
            f"{frac_to_fixed(c_rate_hi, 100, 10)}%]"
        )
        print(
            f"  CSV C + F1 C strict upper:    lam_C < {frac_to_fixed(c_f1_strict_hi, 100, 10)}%"
        )
        print(
            f"  Fixed L2 rate + L2 reduction: [{frac_to_fixed(lamc_l2_lo, 100, 10)}%, "
            f"{frac_to_fixed(lamc_l2_hi, 100, 10)}%]"
        )
        print(
            f"  Fixed L3 rate + L3 reduction: [{frac_to_fixed(lamc_l3_lo, 100, 10)}%, "
            f"{frac_to_fixed(lamc_l3_hi, 100, 10)}%]"
        )
        print(
            f"  Feasible WITH F1? {feasible_with_f1} | Feasible WITHOUT F1 (Table 1 only)? {feasible_no_f1}"
        )

    print("\n=== 5. STRONGEST COUNTEREXAMPLE ATTEMPT (14 OF 15 CONSTRAINTS SATISFIED) ===")
    dc_add_d = Fraction(2400)
    lam_c_ce = C0["C"] / (D0["C"] + dc_add_d)
    d_l1_target = C0["L1"] / (lam_c_ce * Fraction(884, 1000))
    dl1_add_d = d_l1_target - D0["L1"]
    lam_l1_ce = C0["L1"] / d_l1_target
    red_l1_ce = 1 - lam_l1_ce / lam_c_ce
    red_l2_ce = 1 - lam0["L2"] / lam_c_ce
    red_l3_ce = 1 - lam0["L3"] / lam_c_ce
    print(
        f"Add 24 C rows (each D=100 km, C=0 km => dD_C=2400 km) and 17 T1only rows "
        f"(each D={frac_to_fixed(dl1_add_d/17, 1, 6)} km, C=0 km => dD_L1={frac_to_fixed(dl1_add_d, 1, 6)} km):"
    )
    print(
        f"  lam_C={frac_to_fixed(lam_c_ce, 100, 8)}% (ok) | lam_L1={frac_to_fixed(lam_l1_ce, 100, 8)}% (ok) "
        f"| R_L1={frac_to_fixed(red_l1_ce, 100, 8)}% (ok) | R_L3={frac_to_fixed(red_l3_ce, 100, 8)}% (ok) "
        f"| R_L2={frac_to_fixed(red_l2_ce, 100, 8)}% (FAILS [36.35%, 36.45%])"
    )

    print("\n=== 6. JOURNAL TABLES ALONE (NO CSV): SYNTHETIC ILLUSTRATION ONLY ===")
    syn_c = {"C": Fraction(299317), "L1": Fraction(281214), "L2": Fraction(32223), "L3": Fraction(10640)}
    syn_r = {
        "C": Fraction(5945, 100000),
        "L1": Fraction(5255, 100000),
        "L2": Fraction(3781, 100000),
        "L3": Fraction(2110, 100000),
    }
    syn_d = {g: syn_c[g] / syn_r[g] for g in syn_c}
    for g in ["C", "L1", "L2", "L3"]:
        red_str = "---" if g == "C" else f"{frac_to_fixed(1 - syn_r[g]/syn_r['C'], 100, 6)}%"
        print(
            f"  SYNTHETIC {g:2s}: N={printed_N[g]:4d} | C={syn_c[g]} km "
            f"| D={frac_to_fixed(syn_d[g], 1, 6)} km | rate={frac_to_fixed(syn_r[g], 100, 6)}% | red={red_str}"
        )
    c_t2o = syn_c["L2"] - syn_c["L3"]
    d_t2o = syn_d["L2"] - syn_d["L3"]
    c_t1o = syn_c["L1"] - syn_c["L2"]
    d_t1o = syn_d["L1"] - syn_d["L2"]
    print(
        f"  SYNTHETIC disjoint check: T3(0<=c<=d:{0<=syn_c['L3']<=syn_d['L3']}), "
        f"T2only(c={c_t2o}, d={frac_to_fixed(d_t2o, 1, 3)}, 0<=c<=d:{0<=c_t2o<=d_t2o}), "
        f"T1only(c={c_t1o}, d={frac_to_fixed(d_t1o, 1, 3)}, 0<=c<=d:{0<=c_t1o<=d_t1o})"
    )

    print("\n=== 7. STRESS-TEST MINIMUM SYMMETRIC HALF-WIDTHS h (PERCENTAGE POINTS) ===")
    h_l2_l3 = Fraction(100) * (
        lam0["L2"] * Fraction(355, 1000) - lam0["L3"] * Fraction(636, 1000)
    ) / (lam0["L2"] + lam0["L3"])
    h1_lo, h1_hi = frac_to_dec_interval(h_l2_l3, 1, 16)
    print("7a. Fixed CSV L2 & L3 reductions only (exact rational):")
    print(f"    h_1 = {h_l2_l3.numerator} / {h_l2_l3.denominator}")
    print(f"    h_1 in [{h1_lo}, {h1_hi}] pp")

    p2 = lam0["L2"].numerator
    q2 = lam0["L2"].denominator
    a2_i = 100 * q2
    b2_i = 6950 * q2
    c2_i = 37524 * q2 - 1000000 * p2
    _, h2_lo, h2_hi = solve_quad_pos_interval(a2_i, b2_i, c2_i, 16)
    print("7b. Fixed CSV L2 & L3 + all Table 1 percentages +/- h (NO F1, exact quadratic):")
    print(f"    Equation: {a2_i}*h^2 + {b2_i}*h + ({c2_i}) = 0")
    print(f"    h_2 in [{h2_lo}, {h2_hi}] pp")

    h_fixed_c = (lam0["L2"] / Fraction(595, 10000) - Fraction(636, 1000)) * 100
    hfc_lo, hfc_hi = frac_to_dec_interval(h_fixed_c, 1, 16)
    print("7c. Fixed CSV L2 & L3 with C rate capped at 5.95% (NO F1, exact rational):")
    print(f"    h_2_fixedC = {h_fixed_c.numerator} / {h_fixed_c.denominator}")
    print(f"    h_2_fixedC in [{hfc_lo}, {hfc_hi}] pp")

    h_f1_05 = (lam0["L2"] * D0["C"] / Fraction(598635, 2) - Fraction(636, 1000)) * 100
    hf05_lo, hf05_hi = frac_to_dec_interval(h_f1_05, 1, 16)
    print("7d. Full 41-row system WITH F1 fixed at +/-0.5 km (strict rational infimum):")
    print(f"    h_3_05km = {h_f1_05.numerator} / {h_f1_05.denominator}")
    print(f"    h_3_05km in [{hf05_lo}, {hf05_hi}] pp")

    dc_num = D0["C"].numerator
    dc_den = D0["C"].denominator
    qd = q2 * dc_den
    a3_i = 100 * qd
    b3_i = 10 * (299317 + 636) * qd
    c3_i = 636 * 299317 * qd - 1000 * p2 * dc_num
    _, h3s_lo, h3s_hi = solve_quad_pos_interval(a3_i, b3_i, c3_i, 16)
    print("7e. Full 41-row system WITH F1 scaled as 10*h km (strict quadratic infimum):")
    print(f"    h_3_scaled in [{h3s_lo}, {h3s_hi}] pp")

    _, hp_lo, hp_hi = solve_quad_pos_interval(100, 19430, -844, 16)
    print("7f. Paper Table 1 + Table F1 alone without CSV (exact quadratic minimum):")
    print(f"    h_paper = -1943/20 + sqrt(151145)/4 in [{hp_lo}, {hp_hi}] pp")


if __name__ == "__main__":
    main()
