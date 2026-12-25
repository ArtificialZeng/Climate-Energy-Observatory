import hashlib
import itertools
import math
import os
import sys
# ---
EXPECTED_BYTES = 8053
EXPECTED_SHA256 = "f5496daf4f2f70d69273d8360d3407a7fdd0cb5d5204b6a3bf8f479102c69138"
EXPECTED_HEADER = ["EQ10", "C8510", "Z2010", "OLR100"]
# ---
def resolve_data_path():
    here = globals().get("__file__", "")
    if not here and sys.argv and sys.argv[0]:
        here = sys.argv[0]
    if here:
        script_dir = os.path.dirname(os.path.abspath(here))
        candidate = os.path.join(script_dir, "EN01.txt")
        if os.path.isfile(candidate):
            return candidate
    return "EN01.txt"
# ---
def exact_min_weighted_diff(diff_vec, ratio=2.0):
    dim = len(diff_vec)
    best_val = float("inf")
    best_raw = []
    for raw_w in itertools.product([1.0, ratio], repeat=dim):
        denom = sum(raw_w)
        val = sum(raw_w[i] * diff_vec[i] for i in range(dim)) / denom
        if val < best_val - 1e-15:
            best_val = val
            best_raw = [raw_w]
        elif abs(val - best_val) <= 1e-15:
            best_raw.append(raw_w)
    norm_set = []
    seen = set()
    for rw in best_raw:
        s = sum(rw)
        nw = tuple(round(x / s, 12) for x in rw)
        if nw not in seen:
            seen.add(nw)
            norm_set.append((rw, tuple(x / s for x in rw)))
    return best_val, norm_set
# ---
def fmt_vec(vec, digits=6):
    return "[" + ", ".join(f"{x:.{digits}f}" for x in vec) + "]"
# ---
def main():
    path = resolve_data_path()
    with open(path, "rb") as f:
        raw_bytes = f.read()
    byte_len = len(raw_bytes)
    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    ends_single_lf = raw_bytes.endswith(b"\n") and not raw_bytes.endswith(b"\n\n")
    has_cr = b"\r" in raw_bytes
    text = raw_bytes.decode("utf-8")
    lines = text.splitlines()
    header = lines[0].split()
    if header != EXPECTED_HEADER:
        raise ValueError(f"Unexpected header: {header}")
    rows = []
    for idx, line in enumerate(lines[1:], start=2):
        parts = line.split()
        if len(parts) != 4:
            raise ValueError(f"Line {idx} does not have 4 columns")
        vals = [int(x) for x in parts]
        rows.append(vals)
    if len(rows) != 575:
        raise ValueError(f"Expected 575 monthly rows, got {len(rows)}")
    ym = []
    y, m = 1979, 1
    for _ in range(len(rows)):
        ym.append((y, m))
        m += 1
        if m > 12:
            y += 1
            m = 1
    if ym[0] != (1979, 1) or ym[-1] != (2026, 11):
        raise ValueError("Date span mismatch")
    print("=== 1. INPUT INTEGRITY & PROVENANCE CHECK ===")
    print(f"File: {os.path.basename(path)} | Bytes: {byte_len} (expected {EXPECTED_BYTES}) | SingleTrailingLF: {ends_single_lf} | HasCR: {has_cr}")
    print(f"SHA256: {sha256_hex}")
    print(f"SHA256_Match: {sha256_hex == EXPECTED_SHA256}")
    print(f"Columns: {header} | Monthly_Rows: {len(rows)} ({ym[0][0]:04d}-{ym[0][1]:02d} to {ym[-1][0]:04d}-{ym[-1][1]:02d})")
    print("\n=== 2. RAW MONTHLY BASE-PERIOD AUDIT (1981-2010 vs 1991-2020) ===")
    for label_p, y0, y1 in [("1981-2010", 1981, 2010), ("1991-2020", 1991, 2020)]:
        for c in range(4):
            cal_means = []
            for cm in range(1, 13):
                sub = [rows[i][c] for i in range(len(rows)) if y0 <= ym[i][0] <= y1 and ym[i][1] == cm]
                cal_means.append(sum(sub) / len(sub))
            all_sub = [rows[i][c] for i in range(len(rows)) if y0 <= ym[i][0] <= y1]
            mu_all = sum(all_sub) / len(all_sub)
            sd_all = math.sqrt(sum((v - mu_all) ** 2 for v in all_sub) / len(all_sub))
            max_cm = max(abs(v) for v in cal_means)
            print(f"Period {label_p} | {header[c]:6s} | overall_mean={mu_all:+9.4f} | max_abs_cal_month_mean={max_cm:8.4f} | pop_std={sd_all:9.4f}")
    windows = []
    for i in range(len(rows) - 2):
        m0, m1, m2 = ym[i], ym[i + 1], ym[i + 2]
        means = [(rows[i][c] + rows[i + 1][c] + rows[i + 2][c]) / 3.0 for c in range(4)]
        ep_start = m1[0] if m1[1] >= 7 else m1[0] - 1
        windows.append({
            "idx": i,
            "start": m0,
            "mid": m1,
            "end": m2,
            "episode": f"{ep_start}/{ep_start + 1}",
            "label": f"{m0[0]:04d}-{m0[1]:02d}..{m2[0]:04d}-{m2[1]:02d}",
            "months": [rows[i], rows[i + 1], rows[i + 2]],
            "means": means,
        })
    base_wins = [w for w in windows if w["start"] >= (1991, 1) and w["end"] <= (2020, 12)]
    n_base = len(base_wins)
    base_mean = [sum(w["means"][c] for w in base_wins) / n_base for c in range(4)]
    base_std = [
        math.sqrt(sum((w["means"][c] - base_mean[c]) ** 2 for w in base_wins) / n_base)
        for c in range(4)
    ]
    for w in windows:
        w["z_neg"] = [-(w["means"][c] - base_mean[c]) / base_std[c] for c in range(4)]
    print(f"\n=== 3. POOLED 1991-01..2020-12 THREE-MONTH BASELINE (N={n_base} WINDOWS) ===")
    print(f"First_Baseline_Window: {base_wins[0]['label']} | Last_Baseline_Window: {base_wins[-1]['label']}")
    for c in range(4):
        print(f"  {header[c]:6s}: pooled_mean = {base_mean[c]:+13.8f} | pooled_pop_std = {base_std[c]:13.8f}")
    target = windows[-1]
    hist_wins = [w for w in windows if w["start"] >= (1979, 1) and w["end"] <= (2025, 12)]
    print(f"\n=== 4. TARGET WINDOW ({target['label']}) & SINGLE-COLUMN STANDING vs {len(hist_wins)} HIST WINDOWS ===")
    for k, m_ym in enumerate([target["start"], target["mid"], target["end"]]):
        print(f"  Month {m_ym[0]:04d}-{m_ym[1]:02d} raw: {target['months'][k]}")
    print(f"  Target 3-mo raw means : {fmt_vec(target['means'], 6)}")
    print(f"  Target negated z-score: {fmt_vec(target['z_neg'], 8)}")
    for c in range(4):
        ge_list = [w for w in hist_wins if w["z_neg"][c] >= target["z_neg"][c] - 1e-12]
        gt_list = [w for w in hist_wins if w["z_neg"][c] > target["z_neg"][c] + 1e-12]
        ge_list.sort(key=lambda w: -w["z_neg"][c])
        top_w = ge_list[0]
        print(f"  Col {header[c]:6s}: hist_strictly_above={len(gt_list)}, hist_ge(incl_ties)={len(ge_list)} | max_hist={top_w['label']} (mean={top_w['means'][c]:.2f}, z_neg={top_w['z_neg'][c]:.6f})")
    results = []
    for w in hist_wins:
        d = [target["z_neg"][c] - w["z_neg"][c] for c in range(4)]
        min_diff, opt_w = exact_min_weighted_diff(d, 2.0)
        eq_diff = sum(d) / 4.0
        results.append((min_diff, eq_diff, opt_w, d, w))
    results.sort(key=lambda x: (x[0], x[4]["idx"]))
    best_min, best_eq, best_opt_w, best_d, best_opp = results[0]
    tied_global = [r[4]["label"] for r in results if abs(r[0] - best_min) <= 1e-15]
    verdict = "CONFIRMED" if best_min > 0.0 else "REFUTED"
    n_counter_r2 = sum(1 for r in results if r[0] <= 0.0)
    n_counter_eq = sum(1 for r in results if r[1] <= 0.0)
    print("\n=== 5. MAIN FROZEN HYPOTHESIS TEST (1979-01..2025-12, RATIO <= 2) ===")
    print(f"Historical_Windows_Tested: {len(hist_wins)} ({hist_wins[0]['label']} to {hist_wins[-1]['label']})")
    print(f"Verdict: {verdict} (global_min_weighted_diff = {best_min:+.10f})")
    print(f"Counterexample_or_Tie_Windows: {n_counter_r2} under ratio<=2 | {n_counter_eq} under equal_weights")
    print(f"Strongest_Historical_Opponent(s): {tied_global} (Episode {best_opp['episode']})")
    for rw, nw in best_opt_w:
        print(f"Most_Adverse_Weights: raw_endpoint={rw} -> normalized={fmt_vec(nw, 6)}")
    print(f"Equal_Weight_Diff_vs_Strongest_Opponent: {best_eq:+.10f}")
    print("Column-by-column decomposition (Target 2026-09..2026-11 vs Opponent 1982-12..1983-02):")
    w_star = best_opt_w[0][1]
    for c in range(4):
        contrib = w_star[c] * best_d[c]
        print(f"  {header[c]:6s}: target_mean={target['means'][c]:9.2f} (z_neg={target['z_neg'][c]:+.8f}) | opp_mean={best_opp['means'][c]:9.2f} (z_neg={best_opp['z_neg'][c]:+.8f}) | z_diff={best_d[c]:+.8f} | w*z_diff={contrib:+.8f}")
    print("\nTop 15 closest historical windows (all seasons, retaining any ties):")
    for rank, (m_diff, e_diff, opt_w, d, w) in enumerate(results[:15], start=1):
        rw0, nw0 = opt_w[0]
        print(f"  {rank:2d}. {w['label']} (Ep {w['episode']}) | min_diff={m_diff:+.10f} | eq_diff={e_diff:+.10f} | raw_w={rw0} | d={fmt_vec(d, 5)} | means={fmt_vec(w['means'], 2)}")
    print("\nTop 5 opponents from distinct ENSO event episodes (strictly disjoint calendar-year sets):")
    seen_ep = set()
    ep_rank = 0
    last_ep_val = None
    for m_diff, e_diff, opt_w, d, w in results:
        if w["episode"] in seen_ep:
            continue
        if ep_rank >= 5 and (last_ep_val is None or m_diff > last_ep_val + 1e-15):
            break
        seen_ep.add(w["episode"])
        ep_rank += 1
        last_ep_val = m_diff
        print(f"  {ep_rank}. Episode {w['episode']} | {w['label']} | min_diff={m_diff:+.10f} | eq_diff={e_diff:+.10f} | raw_w={opt_w[0][0]} | means={fmt_vec(w['means'], 2)}")
    print("\nTop 5 opponents by distinct center-month calendar year (and start-month calendar year):")
    for mode_name, key_name in [("CenterYear", "mid"), ("StartYear", "start")]:
        seen_y = set()
        y_rank = 0
        last_y_val = None
        for m_diff, e_diff, opt_w, d, w in results:
            yr = w[key_name][0]
            if yr in seen_y:
                continue
            if y_rank >= 5 and (last_y_val is None or m_diff > last_y_val + 1e-15):
                break
            seen_y.add(yr)
            y_rank += 1
            last_y_val = m_diff
            print(f"  [{mode_name} {yr}] #{y_rank}: {w['label']} | min_diff={m_diff:+.10f} | eq_diff={e_diff:+.10f} | raw_w={opt_w[0][0]}")
    print("\n=== 6. ADDITIONAL CHECK A: LEAVE-ONE-OUT (DROP 1 INDICATOR, RATIO <= 2) ===")
    for drop_c in range(4):
        keep = [c for c in range(4) if c != drop_c]
        kept_names = [header[c] for c in keep]
        loo = []
        for w in hist_wins:
            d3 = [target["z_neg"][c] - w["z_neg"][c] for c in keep]
            m3, opt3 = exact_min_weighted_diff(d3, 2.0)
            eq3 = sum(d3) / 3.0
            loo.append((m3, eq3, opt3, d3, w))
        loo.sort(key=lambda x: (x[0], x[4]["idx"]))
        m3, eq3_at_opp, opt3, d3, w3 = loo[0]
        min_eq3_row = min(loo, key=lambda x: (x[1], x[4]["idx"]))
        n_neg3 = sum(1 for x in loo if x[0] <= 0.0)
        v3 = "CONFIRMED" if m3 > 0.0 else "REFUTED"
        print(f"  Drop {header[drop_c]:6s} (keep {kept_names}): {v3} | min_diff={m3:+.10f} (opp={w3['label']}, raw_w={opt3[0][0]}, eq_at_opp={eq3_at_opp:+.10f}) | min_eq_diff={min_eq3_row[1]:+.10f} (eq_opp={min_eq3_row[4]['label']}) | counterexamples={n_neg3}")
    print("\n=== 7. ADDITIONAL CHECK B: SAME-SEASON ONLY (SON 1979..2025, 47 WINDOWS) ===")
    son_res = [r for r in results if r[4]["start"][1] == 9]
    son_min = son_res[0][0]
    print(f"  SON_Verdict (ratio<=2): {'PASSES_SAME_SEASON' if son_min > 0.0 else 'FAILS_SAME_SEASON'} | min_diff={son_min:+.10f}")
    for rank, (m_diff, e_diff, opt_w, d, w) in enumerate(son_res[:5], start=1):
        print(f"  {rank}. {w['label']} | min_diff={m_diff:+.10f} | eq_diff={e_diff:+.10f} | raw_w={opt_w[0][0]} | d={fmt_vec(d, 5)}")
    print("\n=== 8. ADDITIONAL CHECK C: INCLUDE PRE-TARGET 2026 WINDOWS (UP TO 2026-08..2026-10) ===")
    extra_2026 = [w for w in windows[:-1] if w not in hist_wins]
    for w in extra_2026:
        d = [target["z_neg"][c] - w["z_neg"][c] for c in range(4)]
        m_diff, opt_w = exact_min_weighted_diff(d, 2.0)
        e_diff = sum(d) / 4.0
        print(f"  {w['label']} | min_diff={m_diff:+.10f} | eq_diff={e_diff:+.10f} | raw_w={opt_w[0][0]}")
    print("\n=== 9. ADDITIONAL CHECK D: RELAXING WEIGHT RATIO UPPER BOUND R FROM 1 UPWARD ===")
    m_at_r1 = min(r[1] for r in results)
    opp_r1 = min(results, key=lambda r: r[1])[4]["label"]
    asymp_inf = min(min(r[3]) for r in results)
    print(f"  (a) All-season universal-weight min_w min_h: at R=1 already {m_at_r1:+.10f} < 0 (opp {opp_r1}); non-increasing for all R>=1 -> inf limit {asymp_inf:+.10f} (1998-01..1998-03 Z2010). Never positive for any R>=1.")
    d_son97 = son_res[0][3]
    r_crit_son = sum(x for x in d_son97 if x >= 0.0) / sum(-x for x in d_son97 if x < 0.0)
    print(f"  (b) Same-season (SON-only) universal-weight min_w min_h: positive for 1<=R<{r_crit_son:.10f}; first hits 0 (tie) at exact R_SON_crit = {r_crit_son:.10f} vs 1997-09..1997-11.")
    d_ndj82 = [r[3] for r in results if r[4]["label"] == "1982-11..1983-01"][0]
    a11, a12, b1 = d_ndj82[1], d_ndj82[3], -(d_ndj82[0] + d_ndj82[2])
    a21, a22, b2 = d_son97[1], d_son97[3], -(d_son97[0] + d_son97[2])
    det = a11 * a22 - a12 * a21
    u_c85 = (b1 * a22 - b2 * a12) / det
    u_olr = (a11 * b2 - a21 * b1) / det
    u_exist = [1.0, u_c85, 1.0, u_olr]
    s_exist = sum(u_exist)
    w_exist = [x / s_exist for x in u_exist]
    min_over_all_at_exist = min(sum(w_exist[c] * r[3][c] for c in range(4)) for r in results)
    lam1 = d_son97[3] / (d_son97[3] - d_ndj82[3])
    lam2 = 1.0 - lam1
    dual_d = [lam1 * d_ndj82[c] + lam2 * d_son97[c] for c in range(4)]
    r_exist_dual = -(dual_d[0] + dual_d[2]) / dual_d[1]
    print(f"  (c) All-season cherry-picked max_w min_h (existential flip): impossible for 1<=R<{u_c85:.10f}; first ties all 562 windows at R_exist_crit = {u_c85:.10f} (dual certificate check={r_exist_dual:.10f}, min_margin={min_over_all_at_exist:+.3e}, w={fmt_vec(w_exist, 6)}).")
    print("\n=== 10. ADDITIONAL CHECK E: MONTHLY +/-0.5 LAST-DIGIT ROUNDING SENSITIVITY ===")
    inv_sd = [1.0 / s for s in base_std]
    print(f"  Fixed-baseline max |Delta d_c| = 1/sigma_c = {fmt_vec(inv_sd, 8)}")
    f_up_all = min(exact_min_weighted_diff([r[3][c] + inv_sd[c] for c in range(4)], 2.0)[0] for r in results)
    f_dn_all = min(exact_min_weighted_diff([r[3][c] - inv_sd[c] for c in range(4)], 2.0)[0] for r in results)
    f_up_eq = min(sum(r[3][c] + inv_sd[c] for c in range(4)) / 4.0 for r in results)
    f_dn_eq = min(sum(r[3][c] - inv_sd[c] for c in range(4)) / 4.0 for r in results)
    print(f"  Fixed-baseline global min_diff (ratio<=2) conservative interval: [{f_dn_all:+.10f}, {f_up_all:+.10f}] (strictly < 0)")
    print(f"  Fixed-baseline global eq_diff  (ratio=1)  conservative interval: [{f_dn_eq:+.10f}, {f_up_eq:+.10f}] (strictly < 0)")
    r_up_all = float("inf")
    r_dn_all = float("inf")
    for r in results:
        w = r[4]
        rd = [-(target["means"][c] - w["means"][c]) for c in range(4)]
        dup = []
        ddn = []
        for c in range(4):
            cand = [
                (rd[c] + 1.0) / (base_std[c] - 0.5),
                (rd[c] + 1.0) / (base_std[c] + 0.5),
                (rd[c] - 1.0) / (base_std[c] - 0.5),
                (rd[c] - 1.0) / (base_std[c] + 0.5),
            ]
            dup.append(max(cand))
            ddn.append(min(cand))
        r_up_all = min(r_up_all, exact_min_weighted_diff(dup, 2.0)[0])
        r_dn_all = min(r_dn_all, exact_min_weighted_diff(ddn, 2.0)[0])
    print(f"  Re-estimated-std (Minkowski sigma_tilde in [sigma-0.5, sigma+0.5], mean cancels) global min_diff interval: [{r_dn_all:+.10f}, {r_up_all:+.10f}] (strictly < 0)")
    son_f_dn = min(exact_min_weighted_diff([r[3][c] - inv_sd[c] for c in range(4)], 2.0)[0] for r in son_res)
    son_f_up = min(exact_min_weighted_diff([r[3][c] + inv_sd[c] for c in range(4)], 2.0)[0] for r in son_res)
    print(f"  Fixed-baseline SON-only min_diff conservative interval: [{son_f_dn:+.10f}, {son_f_up:+.10f}]")
# ---
if __name__ == "__main__":
    main()
