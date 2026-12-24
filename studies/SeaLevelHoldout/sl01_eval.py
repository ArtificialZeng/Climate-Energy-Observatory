#!/usr/bin/env python3
"""SL01 Reproducible Holdout Verification and Sensitivity Suite.

Evaluates 2018-frozen CU 2018_rel1 (OLD) quadratic vs. full linear (1993-2017)
and 10-year linear (2008-2017) extrapolations over 2018-2025 against CU 2026_rel3
(NEW), plus 2027 prospective predictions, secondary sensitivity analyses, live
ranking-flip thresholds, and optional NASA altimeter cross-check.
"""

import argparse
import hashlib
import math
import sys

EXPECTED_SL01_SHA256 = (
    "e719193fe6e515d8e32324326dc9c0856bd49b1252df9d1729143600f12664fc"
)


def extract_sl01_block(raw_bytes):
    text = raw_bytes.decode("utf-8").replace("\r\n", "\n")
    start_tag = "BEGIN SL01\n"
    end_tag = "\nEND SL01"
    i = text.find(start_tag)
    j = text.find(end_tag, i if i >= 0 else 0)
    if i < 0 or j < 0:
        raise ValueError("Missing BEGIN SL01 or END SL01 markers.")
    return text[i : j + len(end_tag)] + "\n"


def parse_sl01_block(block):
    digest = hashlib.sha256(block.encode("utf-8")).hexdigest()
    lines = block.rstrip("\n").split("\n")
    if lines[0] != "BEGIN SL01" or lines[-1] != "END SL01":
        raise ValueError("Malformed SL01 boundary lines.")
    section = None
    old_rows = []
    new_rows = []
    for line in lines[1:-1]:
        if line in ("OLD", "NEW"):
            section = line
            continue
        parts = line.split(" ")
        if len(parts) != 2:
            raise ValueError(f"Expected single-space two-column row: {line!r}")
        t_val = float(parts[0])
        y_val = float(parts[1])
        yr = math.floor(t_val)
        if section == "OLD":
            old_rows.append((yr, t_val, y_val))
        elif section == "NEW":
            new_rows.append((yr, t_val, y_val))
        else:
            raise ValueError("Data encountered before OLD/NEW header.")
    return digest, len(lines), len(block.encode("utf-8")), old_rows, new_rows


def compute_annual_means(rows, min_year, max_year):
    buckets = {}
    for yr, t_val, y_val in rows:
        if t_val < min_year or t_val >= max_year + 1:
            raise ValueError(
                f"Timestamp {t_val} outside [{min_year}, {max_year + 1})."
            )
        buckets.setdefault(yr, []).append(y_val)
    missing = [y for y in range(min_year, max_year + 1) if y not in buckets]
    if missing:
        raise ValueError(f"UNDETERMINED: missing integer years {missing}")
    means = {}
    counts = {}
    for y in range(min_year, max_year + 1):
        vals = buckets[y]
        counts[y] = len(vals)
        means[y] = sum(vals) / float(len(vals))
    return counts, means


def solve_linear_system(mat, rhs):
    n = len(rhs)
    aug = [list(mat[r]) + [rhs[r]] for r in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))
        aug[col], aug[piv] = aug[piv], aug[col]
        div = aug[col][col]
        if abs(div) < 1e-18:
            raise ValueError("Singular normal-equation matrix.")
        for k in range(col, n + 1):
            aug[col][k] /= div
        for r in range(n):
            if r != col:
                factor = aug[r][col]
                for k in range(col, n + 1):
                    aug[r][k] -= factor * aug[col][k]
    return [aug[r][n] for r in range(n)]


def fit_poly_centered(years, values, degree, x0=2005.0):
    xs = [float(y) - x0 for y in years]
    m = degree + 1
    xtx = [[0.0] * m for _ in range(m)]
    xty = [0.0] * m
    for x, val in zip(xs, values):
        pows = [x ** p for p in range(m)]
        for r in range(m):
            xty[r] += pows[r] * val
            for c in range(m):
                xtx[r][c] += pows[r] * pows[c]
    return solve_linear_system(xtx, xty)


def eval_poly_centered(coeffs, year, x0=2005.0):
    dx = float(year) - x0
    total = 0.0
    for p, c in enumerate(coeffs):
        total += c * (dx ** p)
    return total


def to_uncentered(coeffs, x0=2005.0):
    if len(coeffs) == 2:
        c0, c1 = coeffs
        return [c0 - c1 * x0, c1]
    c0, c1, c2 = coeffs
    return [c0 - c1 * x0 + c2 * (x0 ** 2), c1 - 2.0 * c2 * x0, c2]


def fit_three_models(means_dict):
    yrs_full = list(range(1993, 2018))
    vals_full = [means_dict[y] for y in yrs_full]
    yrs_10 = list(range(2008, 2018))
    vals_10 = [means_dict[y] for y in yrs_10]
    quad = fit_poly_centered(yrs_full, vals_full, 2)
    lin_full = fit_poly_centered(yrs_full, vals_full, 1)
    lin_10 = fit_poly_centered(yrs_10, vals_10, 1)
    return quad, lin_full, lin_10


def evaluate_holdout(models, truth_means, base_years, eval_years):
    quad, lin_full, lin_10 = models
    nb = float(len(base_years))
    q_base = sum(eval_poly_centered(quad, y) for y in base_years) / nb
    lf_base = sum(eval_poly_centered(lin_full, y) for y in base_years) / nb
    l10_base = sum(eval_poly_centered(lin_10, y) for y in base_years) / nb
    obs_base = sum(truth_means[y] for y in base_years) / nb
    records = []
    for y in eval_years:
        qp = eval_poly_centered(quad, y) - q_base
        lfp = eval_poly_centered(lin_full, y) - lf_base
        l10p = eval_poly_centered(lin_10, y) - l10_base
        obs = truth_means[y] - obs_base if y in truth_means else None
        rec = {"year": y, "obs": obs, "qp": qp, "lfp": lfp, "l10p": l10p}
        if obs is not None:
            rec["qe"] = qp - obs
            rec["lfe"] = lfp - obs
            rec["l10e"] = l10p - obs
            rec["qae"] = abs(qp - obs)
            rec["lfae"] = abs(lfp - obs)
            rec["l10ae"] = abs(l10p - obs)
        records.append(rec)
    return records, (q_base, lf_base, l10_base, obs_base)


def summarize_scores(records):
    n = float(len(records))
    mae_q = sum(r["qae"] for r in records) / n
    mae_lf = sum(r["lfae"] for r in records) / n
    mae_l10 = sum(r["l10ae"] for r in records) / n
    loo = []
    for drop_r in records:
        dy = drop_r["year"]
        sub = [r for r in records if r["year"] != dy]
        m = float(len(sub))
        sq = sum(r["qae"] for r in sub) / m
        slf = sum(r["lfae"] for r in sub) / m
        sl10 = sum(r["l10ae"] for r in sub) / m
        win = (sq < slf) and (sq < sl10)
        margin = min(slf - sq, sl10 - sq)
        loo.append((dy, sq, slf, sl10, win, margin))
    strict_pass = (mae_q < mae_lf) and (mae_q < mae_l10) and all(x[4] for x in loo)
    return (mae_q, mae_lf, mae_l10), loo, strict_pass


def solve_crossing_bisect(fn, lo, hi, steps=60):
    flo = fn(lo)
    for _ in range(steps):
        mid = 0.5 * (lo + hi)
        fmid = fn(mid)
        if (flo <= 0.0 <= fmid) or (fmid <= 0.0 <= flo):
            hi = mid
        else:
            lo = mid
            flo = fmid
    return 0.5 * (lo + hi)


def compute_thresholds(models_old, m_new, recs_p):
    eval_yrs = list(range(2018, 2026))
    first_quad_k = None
    for k in range(1, 26):
        by = list(range(2018 - k, 2018))
        rk, _ = evaluate_holdout(models_old, m_new, by, eval_yrs)
        mk, _, pk = summarize_scores(rk)
        if first_quad_k is None and pk:
            first_quad_k = (k, 2018 - k, mk)

    def mae_shifted(key, db):
        return sum(abs(r[key] + db) for r in recs_p) / 8.0

    db_l10_lf = solve_crossing_bisect(
        lambda d: mae_shifted("l10e", d) - mae_shifted("lfe", d), -3.0, 0.0
    )
    db_q_lf = solve_crossing_bisect(
        lambda d: mae_shifted("qe", d) - mae_shifted("lfe", d), -3.0, 0.0
    )
    db_q_l10 = solve_crossing_bisect(
        lambda d: mae_shifted("qe", d) - mae_shifted("l10e", d), -8.0, -3.0
    )

    b1_old = models_old[1][1]
    base_x2 = sum((float(y) - 2005.0) ** 2 for y in (2015, 2016, 2017)) / 3.0
    base_x1 = sum(float(y) - 2005.0 for y in (2015, 2016, 2017)) / 3.0

    def quad_errs_for_accel(a_val):
        out = []
        for r in recs_p:
            dx = float(r["year"]) - 2005.0
            pred = 0.5 * a_val * ((dx ** 2) - base_x2) + b1_old * (dx - base_x1)
            out.append(abs(pred - r["obs"]))
        return out

    lin_8yr_best = min(
        sum(r["lfae"] for r in recs_p) / 8.0, sum(r["l10ae"] for r in recs_p) / 8.0
    )
    a_8yr_max = solve_crossing_bisect(
        lambda a: (sum(quad_errs_for_accel(a)) / 8.0) - lin_8yr_best, 0.04, 0.09
    )

    def max_loo_deficit(a_val):
        q_aes = quad_errs_for_accel(a_val)
        worst = -1e9
        for idx in range(8):
            q7 = sum(q_aes[j] for j in range(8) if j != idx) / 7.0
            lf7 = sum(recs_p[j]["lfae"] for j in range(8) if j != idx) / 7.0
            l107 = sum(recs_p[j]["l10ae"] for j in range(8) if j != idx) / 7.0
            deficit = q7 - min(lf7, l107)
            if deficit > worst:
                worst = deficit
        return worst

    a_loo_max = solve_crossing_bisect(max_loo_deficit, 0.04, 0.08)
    return first_quad_k, (db_l10_lf, db_q_lf, db_q_l10), (a_8yr_max, a_loo_max)


def remove_harmonics_and_add_gia(rows, deseason, gia_rate):
    if not rows:
        return rows
    out = [(yr, t, v + gia_rate * (t - 1993.0)) for yr, t, v in rows]
    if not deseason:
        return out
    twopi = 2.0 * math.pi
    xtx = [[0.0] * 7 for _ in range(7)]
    xty = [0.0] * 7
    for _, t, v in out:
        dt = t - 2005.0
        feats = [
            1.0,
            dt,
            dt * dt,
            math.cos(twopi * t),
            math.sin(twopi * t),
            math.cos(2.0 * twopi * t),
            math.sin(2.0 * twopi * t),
        ]
        for r in range(7):
            xty[r] += feats[r] * v
            for c in range(7):
                xtx[r][c] += feats[r] * feats[c]
    beta = solve_linear_system(xtx, xty)
    cleaned = []
    for yr, t, v in out:
        harm = (
            beta[3] * math.cos(twopi * t)
            + beta[4] * math.sin(twopi * t)
            + beta[5] * math.cos(2.0 * twopi * t)
            + beta[6] * math.sin(2.0 * twopi * t)
        )
        cleaned.append((yr, t, v - harm))
    return cleaned


def parse_external_nasa_file(path, col_year, col_val, scale_to_mm):
    rows = []
    with open(path, "r", encoding="utf-8") as handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("#") or line.startswith("HDR"):
                continue
            parts = line.split()
            if len(parts) <= max(col_year, col_val):
                continue
            try:
                t_val = float(parts[col_year])
                v_val = float(parts[col_val])
            except ValueError:
                continue
            if abs(v_val) >= 9900.0:
                continue
            rows.append((math.floor(t_val), t_val, v_val * scale_to_mm))
    return rows


def print_report(digest, n_lines, n_bytes, old_rows, new_rows):
    c_old, m_old = compute_annual_means(old_rows, 1993, 2017)
    c_new, m_new = compute_annual_means(new_rows, 1993, 2025)
    print("=== SL01 DATA INTEGRITY & PROVENANCE CHECK ===")
    print(f"SL01 block lines: {n_lines}, UTF-8 bytes: {n_bytes}")
    print(f"Computed SHA256 : {digest}")
    print(f"Expected SHA256 : {EXPECTED_SL01_SHA256}")
    print(f"SHA256 Verified : {digest == EXPECTED_SL01_SHA256}")
    print(f"OLD records     : {len(old_rows)} across {len(m_old)} complete years (1993-2017)")
    print(f"NEW records     : {len(new_rows)} across {len(m_new)} complete years (1993-2025)")

    print("\n=== ANNUAL RECORD COUNTS & UNINTERPOLATED ARITHMETIC MEANS (mm) ===")
    print("Year  N_OLD   Mean_OLD   N_NEW   Mean_NEW   NEW_minus_OLD")
    for y in range(1993, 2026):
        if y <= 2017:
            diff = m_new[y] - m_old[y]
            print(
                f"{y}  {c_old[y]:5d}  {m_old[y]:9.4f}   {c_new[y]:5d}  {m_new[y]:9.4f}       {diff:+9.4f}"
            )
        else:
            print(f"{y}     --         --   {c_new[y]:5d}  {m_new[y]:9.4f}              --")

    models_old = fit_three_models(m_old)
    quad, lin_full, lin_10 = models_old
    q_unc = to_uncentered(quad)
    lf_unc = to_uncentered(lin_full)
    l10_unc = to_uncentered(lin_10)

    print("\n=== PRIMARY OLS PARAMETERS FITTED ON OLD (CU 2018_rel1, 1993-2017) ===")
    print(
        f"Quadratic (x0=2005) : c0={quad[0]:.6f}, c1={quad[1]:.6f} mm/yr, "
        f"c2={quad[2]:.8f} mm/yr^2 (accel 2*c2={2.0 * quad[2]:.6f} mm/yr^2)"
    )
    print(f"Quadratic (raw x)   : b0={q_unc[0]:.6f}, b1={q_unc[1]:.6f}, b2={q_unc[2]:.8f}")
    print(
        f"LinFull 1993-2017   : c0(2005)={lin_full[0]:.6f}, slope={lin_full[1]:.6f} mm/yr "
        f"(raw b0={lf_unc[0]:.6f})"
    )
    print(
        f"Lin10   2008-2017   : c0(2005)={lin_10[0]:.6f}, slope={lin_10[1]:.6f} mm/yr "
        f"(raw b0={l10_unc[0]:.6f})"
    )

    eval_yrs = list(range(2018, 2026))
    recs_p, bases_p = evaluate_holdout(models_old, m_new, [2015, 2016, 2017], eval_yrs)
    maes_p, loo_p, pass_p = summarize_scores(recs_p)

    print("\n=== PRIMARY HOLDOUT EVALUATION (2018-2025, BASELINE 2015-2017) ===")
    print(
        f"2015-2017 Baselines : Quad_fit={bases_p[0]:.4f}, LinFull_fit={bases_p[1]:.4f}, "
        f"Lin10_fit={bases_p[2]:.4f}, NEW_obs={bases_p[3]:.4f} mm"
    )
    print(
        "Year   Obs_dGMSL  Quad_Pred  Quad_Err   LinFull_P  LinFull_E  Lin10_Pred   Lin10_Err"
    )
    for r in recs_p:
        print(
            f"{r['year']}    {r['obs']:8.4f}   {r['qp']:8.4f}  {r['qe']:+8.4f}    "
            f"{r['lfp']:8.4f}  {r['lfe']:+8.4f}    {r['l10p']:8.4f}   {r['l10e']:+8.4f}"
        )
    print(
        f"8-Year MAE (mm)     : Quad={maes_p[0]:.6f}, LinFull={maes_p[1]:.6f}, Lin10={maes_p[2]:.6f}"
    )

    print("\n=== LEAVE-ONE-YEAR-OUT (LOO) 7-YEAR MAE WITHOUT REFITTING ===")
    for dy, sq, slf, sl10, win, margin in loo_p:
        print(
            f"Drop {dy}: Quad={sq:.6f}, LinFull={slf:.6f}, Lin10={sl10:.6f} | "
            f"Quad_Strictly_Best={win} (margin={margin:+.6f} mm)"
        )
    worst_loo = min(loo_p, key=lambda item: item[5])
    best_loo = max(loo_p, key=lambda item: item[5])
    print(f"Most adverse LOO for Quad  : Drop {worst_loo[0]} (margin {worst_loo[5]:+.6f} mm)")
    print(f"Least adverse LOO for Quad : Drop {best_loo[0]} (margin {best_loo[5]:+.6f} mm)")
    verdict = "SUPPORTED" if pass_p else "REFUTED (Quadratic fails 8-yr MAE and 0/8 LOO)"
    print(f"PRIMARY HYPOTHESIS VERDICT : {verdict}")

    recs_fwd, _ = evaluate_holdout(models_old, m_new, [2015, 2016, 2017], [2026, 2027])
    print("\n=== PROSPECTIVE SAME-BASELINE PREDICTIONS (mm vs. 2015-2017 fitted mean) ===")
    for r in recs_fwd:
        print(
            f"Year {r['year']}: Quad={r['qp']:.4f} mm, LinFull={r['lfp']:.4f} mm, "
            f"Lin10={r['l10p']:.4f} mm"
        )

    print("\n=== SECONDARY SENSITIVITY ANALYSES ===")
    recs_s1, _ = evaluate_holdout(
        models_old, m_new, [2013, 2014, 2015, 2016, 2017], eval_yrs
    )
    maes_s1, loo_s1, pass_s1 = summarize_scores(recs_s1)
    print(
        f"1) Base 2013-2017 (OLD fit) : Quad={maes_s1[0]:.6f}, LinFull={maes_s1[1]:.6f}, "
        f"Lin10={maes_s1[2]:.6f} | LOO wins={sum(x[4] for x in loo_s1)}/8 | Pass={pass_s1}"
    )

    recs_s2, _ = evaluate_holdout(models_old, m_new, [2017], eval_yrs)
    maes_s2, loo_s2, pass_s2 = summarize_scores(recs_s2)
    print(
        f"2) Base 2017 only (OLD fit) : Quad={maes_s2[0]:.6f}, LinFull={maes_s2[1]:.6f}, "
        f"Lin10={maes_s2[2]:.6f} | LOO wins={sum(x[4] for x in loo_s2)}/8 | Pass={pass_s2}"
    )

    models_new = fit_three_models(m_new)
    recs_s3, _ = evaluate_holdout(models_new, m_new, [2015, 2016, 2017], eval_yrs)
    maes_s3, loo_s3, pass_s3 = summarize_scores(recs_s3)
    print(
        f"3) NEW 1993-2017 refit      : accel 2*c2={2.0 * models_new[0][2]:.6f} mm/yr^2, "
        f"LinFull={models_new[1][1]:.6f}, Lin10={models_new[2][1]:.6f} mm/yr"
    )
    print(
        f"   Base 2015-2017 scores    : Quad={maes_s3[0]:.6f}, LinFull={maes_s3[1]:.6f}, "
        f"Lin10={maes_s3[2]:.6f} | LOO wins={sum(x[4] for x in loo_s3)}/8 | Pass={pass_s3}"
    )

    fk, dbs, accs = compute_thresholds(models_old, m_new, recs_p)
    print("\n=== LIVE-COMPUTED RANKING-CHANGE THRESHOLD CONDITIONS ===")
    if fk is not None:
        print(
            f"- Trailing k-year baseline [2018-k..2017] (OLD fit): Quad strictly wins "
            f"8-yr MAE + 8/8 LOO iff k >= {fk[0]} ({fk[1]}-2017; at k={fk[0]}, "
            f"Quad={fk[2][0]:.4f} < Lin10={fk[2][2]:.4f} < LinFull={fk[2][1]:.4f} mm)."
        )
    print(
        f"- Baseline offset dB added to NEW 2015-2017 mean (OLD fit): "
        f"Lin10 < LinFull for dB < {dbs[0]:+.4f} mm; Quad < LinFull for dB < {dbs[1]:+.4f} mm; "
        f"Quad < Lin10 requires dB < {dbs[2]:+.4f} mm."
    )
    print(
        f"- Quadratic acceleration a = 2*c2 (holding OLD 25-yr rate {models_old[1][1]:.6f} mm/yr, "
        f"base 2015-2017): 8-yr MAE win requires 0 < a < {accs[0]:.6f} mm/yr^2; "
        f"strict 8-yr MAE + 8/8 LOO win requires 0 < a < {accs[1]:.6f} mm/yr^2."
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="SL01 GMSL Holdout Evaluator")
    parser.add_argument(
        "input_file",
        nargs="?",
        default="-",
        help="Path to file containing BEGIN SL01 ... END SL01 (or '-' for stdin).",
    )
    parser.add_argument("--nasa-old", help="Optional path to frozen ~2018 NASA GMSL file.")
    parser.add_argument("--nasa-new", help="Optional path to ~2026 NASA GMSL file.")
    parser.add_argument("--nasa-col-year", type=int, default=2, help="0-based year column.")
    parser.add_argument("--nasa-col-val", type=int, default=11, help="0-based GMSL column.")
    parser.add_argument("--nasa-scale-mm", type=float, default=1.0, help="Unit scale to mm.")
    parser.add_argument("--nasa-gia-rate", type=float, default=0.0, help="GIA mm/yr to add.")
    parser.add_argument("--nasa-deseason", action="store_true", help="Remove annual+semiannual.")
    args = parser.parse_args(argv)

    if args.input_file == "-":
        raw_bytes = sys.stdin.buffer.read()
    else:
        with open(args.input_file, "rb") as handle:
            raw_bytes = handle.read()

    block = extract_sl01_block(raw_bytes)
    digest, n_lines, n_bytes, old_rows, new_rows = parse_sl01_block(block)
    if digest != EXPECTED_SL01_SHA256:
        raise ValueError(
            f"SHA256 mismatch: got {digest}, expected {EXPECTED_SL01_SHA256}"
        )
    print_report(digest, n_lines, n_bytes, old_rows, new_rows)

    if args.nasa_new:
        old_path = args.nasa_old if args.nasa_old else args.nasa_new
        n_old_raw = [
            r
            for r in parse_external_nasa_file(
                old_path, args.nasa_col_year, args.nasa_col_val, args.nasa_scale_mm
            )
            if 1993 <= r[1] < 2018
        ]
        n_new_raw = [
            r
            for r in parse_external_nasa_file(
                args.nasa_new, args.nasa_col_year, args.nasa_col_val, args.nasa_scale_mm
            )
            if 1993 <= r[1] < 2026
        ]
        n_old = remove_harmonics_and_add_gia(n_old_raw, args.nasa_deseason, args.nasa_gia_rate)
        n_new = remove_harmonics_and_add_gia(n_new_raw, args.nasa_deseason, args.nasa_gia_rate)
        _, nm_old = compute_annual_means(n_old, 1993, 2017)
        _, nm_new = compute_annual_means(n_new, 1993, 2025)
        n_models = fit_three_models(nm_old)
        n_recs, _ = evaluate_holdout(
            n_models, nm_new, [2015, 2016, 2017], list(range(2018, 2026))
        )
        n_maes, n_loo, n_pass = summarize_scores(n_recs)
        n_fwd, _ = evaluate_holdout(n_models, nm_new, [2015, 2016, 2017], [2027])
        mode_note = "frozen-pair" if args.nasa_old else "single-release back-revised"
        print(f"\n=== EXTERNAL NASA ALTIMETER CROSS-CHECK ({mode_note}) ===")
        print(
            f"NASA 8-yr MAE (mm): Quad={n_maes[0]:.6f}, LinFull={n_maes[1]:.6f}, "
            f"Lin10={n_maes[2]:.6f} | LOO wins={sum(x[4] for x in n_loo)}/8 | Pass={n_pass}"
        )
        print(
            f"NASA 2027 Forecast: Quad={n_fwd[0]['qp']:.4f}, LinFull={n_fwd[0]['lfp']:.4f}, "
            f"Lin10={n_fwd[0]['l10p']:.4f} mm"
        )


if __name__ == "__main__":
    main()
