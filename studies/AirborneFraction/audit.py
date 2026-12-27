from pathlib import Path
from fractions import Fraction

RAW_CSV = Path(__file__).with_name("input.csv").read_text(encoding="utf-8")
ROWS = []
for line in RAW_CSV.strip().splitlines():
    parts = line.strip().split(",")
    yr = int(parts[0])
    vals = [Fraction(v) for v in parts[1:]]
    ROWS.append({"yr": yr, "F": vals[0], "L": vals[1], "G": vals[2], "O": vals[3], "S": vals[4], "C": vals[5], "B": vals[6]})
BY_YR = {r["yr"]: r for r in ROWS}
def win_sums(end_yr, k, sub_c=True):
    st = end_yr - k + 1
    g = sum(BY_YR[y]["G"] for y in range(st, end_yr + 1))
    if sub_c:
        n = sum(BY_YR[y]["F"] - BY_YR[y]["C"] for y in range(st, end_yr + 1))
    else:
        n = sum(BY_YR[y]["F"] for y in range(st, end_yr + 1))
    l = sum(BY_YR[y]["L"] for y in range(st, end_yr + 1))
    return g, n, l
def af_val(end_yr, k, x, sub_c=True):
    g, n, l = win_sums(end_yr, k, sub_c)
    return g / (n + Fraction(x) * l)
def solve_record_interval(target_end, k, max_hist, sub_c=True, x_lo=Fraction("0.7"), x_hi=Fraction("1.3")):
    g1, n1, l1 = win_sums(target_end, k, sub_c)
    lo, lo_open = x_lo, False
    hi, hi_open = x_hi, False
    impossible = False
    lowers, uppers = [], []
    for t in range(1959 + k - 1, max_hist + 1):
        g0, n0, l0 = win_sums(t, k, sub_c)
        a = g1 * l0 - g0 * l1
        b = g0 * n1 - g1 * n0
        if a > 0:
            bnd = b / a
            lowers.append((bnd, t))
            if bnd > lo or (bnd == lo and not lo_open):
                lo, lo_open = bnd, True
        elif a < 0:
            bnd = b / a
            uppers.append((bnd, t))
            if bnd < hi or (bnd == hi and not hi_open):
                hi, hi_open = bnd, True
        else:
            if not (0 > b):
                impossible = True
    empty = impossible or (lo > hi) or (lo == hi and (lo_open or hi_open))
    max_l = max(lowers, key=lambda z: z[0]) if lowers else None
    min_u = min(uppers, key=lambda z: z[0]) if uppers else None
    return empty, lo, lo_open, hi, hi_open, max_l, min_u
def fmt_int(res):
    empty, lo, lo_open, hi, hi_open, _, _ = res
    if empty:
        return "EMPTY"
    lb = "(" if lo_open else "["
    rb = ")" if hi_open else "]"
    return f"{lb}{float(lo):.10f}, {float(hi):.10f}{rb}"
def main():
    max_res = max(abs((r["F"] - r["C"] + r["L"]) - (r["G"] + r["O"] + r["S"]) - r["B"]) for r in ROWS)
    print(f"Loaded {len(ROWS)} years ({ROWS[0]['yr']}-{ROWS[-1]['yr']}); max budget residual = {float(max_res):.3e}")
    any_full = False
    print("=== PRIMARY: target=2025, T<=2024, subtract_cement=True, x in [0.7, 1.3] ===")
    for k in range(3, 11):
        res = solve_record_interval(2025, k, 2024, True)
        empty, lo, lo_o, hi, hi_o, ml, mu = res
        if (not empty) and lo == Fraction("0.7") and (not lo_o) and hi == Fraction("1.3") and (not hi_o):
            any_full = True
        ml_s = f"x>{float(ml[0]):.10f} ({ml[1]-k+1}-{ml[1]})" if ml else "None"
        mu_s = f"x<{float(mu[0]):.10f} ({mu[1]-k+1}-{mu[1]})" if mu else "None"
        af1 = float(af_val(2025, k, 1, True))
        print(f"k={k:2d} ({2026-k}-2025): interval={fmt_int(res):28s} | AF(x=1)={af1:.6f} | max_lower={ml_s} | min_upper={mu_s}")
    print("PRIMARY VERDICT:", "SUPPORTED" if any_full else "REFUTED")
    print("=== SENSITIVITY 1: NON-OVERLAPPING (target=2025, T<=2025-k, subtract_cement=True) ===")
    for k in range(3, 11):
        res = solve_record_interval(2025, k, 2025 - k, True)
        ml = res[5]
        ml_s = f"x>{float(ml[0]):.10f} ({ml[1]-k+1}-{ml[1]})" if ml else "None"
        print(f"k={k:2d} ({2026-k}-2025 vs <={2025-k}): interval={fmt_int(res):28s} | max_lower={ml_s}")
    print("=== SENSITIVITY 2: ENDING IN 2024 (target=2024, T<=2023, subtract_cement=True) ===")
    for k in range(3, 11):
        res = solve_record_interval(2024, k, 2023, True)
        ml = res[5]
        ml_s = f"x>{float(ml[0]):.10f} ({ml[1]-k+1}-{ml[1]})" if ml else "None"
        print(f"k={k:2d} ({2025-k}-2024 vs <=2023): interval={fmt_int(res):28s} | max_lower={ml_s}")
    print("=== SENSITIVITY 3: NO CEMENT SUBTRACTION (target=2025, T<=2024, subtract_cement=False) ===")
    for k in range(3, 11):
        res = solve_record_interval(2025, k, 2024, False)
        ml, mu = res[5], res[6]
        ml_s = f"x>{float(ml[0]):.10f} ({ml[1]-k+1}-{ml[1]})" if ml else "None"
        mu_s = f"x<{float(mu[0]):.10f} ({mu[1]-k+1}-{mu[1]})" if mu else "None"
        print(f"k={k:2d} ({2026-k}-2025, noC): interval={fmt_int(res):28s} | max_lower={ml_s} | min_upper={mu_s}")
if __name__ == "__main__":
    main()
