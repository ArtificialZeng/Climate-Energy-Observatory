import sys
import hashlib
import itertools
from fractions import Fraction
from pathlib import Path

EXPECTED_BYTES = 14294
EXPECTED_SHA256 = "54110d32ad85ca275abbb70efaea154195faa9f060a9278ab204951847a16ba8"
COLS = ("B", "P", "T", "prevB", "prevP", "prevT")


def load_ev01(filepath):
    raw_text = Path(filepath).read_text(encoding="utf-8").replace("\r\n", "\n")
    start_idx = raw_text.find("BEGIN EV01\n")
    end_marker = "END EV01"
    end_idx = raw_text.find(end_marker, start_idx)
    if start_idx < 0 or end_idx < 0:
        raise ValueError("Missing BEGIN EV01 or END EV01 markers")
    block = raw_text[start_idx:end_idx + len(end_marker)] + "\n"
    block_bytes = block.encode("utf-8")
    b_len = len(block_bytes)
    b_sha = hashlib.sha256(block_bytes).hexdigest()
    lines = block.strip().split("\n")
    if lines[1] != "source country B P T prevB prevP prevT":
        raise ValueError("Unexpected header line: " + lines[1])
    data = {}
    tables = []
    countries = []
    for line in lines[2:-1]:
        parts = line.split()
        src = parts[0]
        cnt = parts[1]
        vals = tuple(int(x) for x in parts[2:])
        if src not in data:
            data[src] = {}
            tables.append(src)
        data[src][cnt] = dict(zip(COLS, vals))
        if cnt != "EU" and cnt not in countries:
            countries.append(cnt)
    return b_len, b_sha, tables, countries, data


def reconcile_tables(tables, countries, data):
    all_ok = True
    results = []
    for src in tables:
        if len(data[src]) != 28 or "EU" not in data[src]:
            all_ok = False
        diffs = {}
        for col in COLS:
            s27 = sum(data[src][c][col] for c in countries)
            eu_row = data[src]["EU"][col]
            if s27 != eu_row:
                diffs[col] = s27 - eu_row
                all_ok = False
        results.append((src, diffs))
    return all_ok, results


def evaluate_window(countries, data, cur_terms, prev_terms):
    cur_map = {}
    prev_map = {}
    for c in countries:
        cb = sum(sgn * data[t][c][pfx + "B"] for sgn, t, pfx in cur_terms)
        cp = sum(sgn * data[t][c][pfx + "P"] for sgn, t, pfx in cur_terms)
        ct = sum(sgn * data[t][c][pfx + "T"] for sgn, t, pfx in cur_terms)
        pb = sum(sgn * data[t][c][pfx + "B"] for sgn, t, pfx in prev_terms)
        pp = sum(sgn * data[t][c][pfx + "P"] for sgn, t, pfx in prev_terms)
        pt = sum(sgn * data[t][c][pfx + "T"] for sgn, t, pfx in prev_terms)
        cur_map[c] = (cb, cp, ct)
        prev_map[c] = (pb, pp, pt)
    tot_b = sum(cur_map[c][0] for c in countries)
    tot_p = sum(cur_map[c][1] for c in countries)
    tot_t = sum(cur_map[c][2] for c in countries)
    ptot_b = sum(prev_map[c][0] for c in countries)
    ptot_p = sum(prev_map[c][1] for c in countries)
    ptot_t = sum(prev_map[c][2] for c in countries)
    big_d = tot_b - tot_p
    cur_pos_cnt = sum(1 for c in countries if cur_map[c][0] > cur_map[c][1])
    prev_pos_cnt = sum(1 for c in countries if prev_map[c][0] > prev_map[c][1])
    rows = []
    witnesses = []
    for c in countries:
        cb, cp, ct = cur_map[c]
        pb, pp, pt = prev_map[c]
        d_val = cb - cp
        s_cur = Fraction(d_val, ct)
        s_prev = Fraction(pb - pp, pt)
        deduct_d = big_d - d_val
        revert_d = Fraction(deduct_d, 1) + Fraction(ct, 1) * s_prev
        shift_eff = Fraction(d_val, 1) - Fraction(ct, 1) * s_prev
        s_crit = Fraction(d_val - big_d, ct)
        pullback_pp = Fraction(big_d, ct)
        alpha = Fraction(big_d, 1) / shift_eff if shift_eff != 0 else None
        passed = (big_d > 0) and (deduct_d > 0) and (revert_d <= 0)
        if passed:
            witnesses.append(c)
        rows.append({
            "country": c,
            "B": cb,
            "P": cp,
            "T": ct,
            "prevB": pb,
            "prevP": pp,
            "prevT": pt,
            "d": d_val,
            "deduct_D": deduct_d,
            "revert_D": revert_d,
            "shift": shift_eff,
            "s_cur": s_cur,
            "s_prev": s_prev,
            "s_crit": s_crit,
            "pullback": pullback_pp,
            "alpha": alpha,
            "passed": passed,
        })
    summary = {
        "B": tot_b,
        "P": tot_p,
        "T": tot_t,
        "D": big_d,
        "prevB": ptot_b,
        "prevP": ptot_p,
        "prevT": ptot_t,
        "prevD": ptot_b - ptot_p,
        "cur_pos_cnt": cur_pos_cnt,
        "prev_pos_cnt": prev_pos_cnt,
    }
    return summary, rows, witnesses


def min_joint_revert(rows, big_d, exclude_set):
    pool = [r for r in rows if r["country"] not in exclude_set]
    for k in range(1, len(pool) + 1):
        rev_hits = []
        dual_hits = []
        for comb in itertools.combinations(pool, k):
            sh_sum = sum(r["shift"] for r in comb)
            if sh_sum >= big_d:
                names = tuple(r["country"] for r in comb)
                rem_rev = Fraction(big_d, 1) - sh_sum
                rem_ded = big_d - sum(r["d"] for r in comb)
                rev_hits.append((names, rem_rev, rem_ded))
                if rem_ded > 0:
                    dual_hits.append((names, rem_rev, rem_ded))
        if rev_hits:
            rev_hits.sort(key=lambda x: x[1])
            dual_hits.sort(key=lambda x: x[1])
            return k, rev_hits, dual_hits
    return None, [], []


def print_window_report(title, summary, rows, witnesses, full_table):
    print("=" * 88)
    print(title)
    print(
        f"EU27 Current: B={summary['B']} P={summary['P']} T={summary['T']} "
        f"D={summary['D']} (BEV>Petrol in {summary['cur_pos_cnt']}/27 states)"
    )
    print(
        f"EU27 Prior  : B={summary['prevB']} P={summary['prevP']} T={summary['prevT']} "
        f"prevD={summary['prevD']} (BEV>Petrol in {summary['prev_pos_cnt']}/27 states)"
    )
    print(f"Single-country witnesses (D>0 & D-d>0 & D-d+T*s<=0): {witnesses}")
    if full_table:
        print("-" * 88)
        print(
            "Country | d | D-d | D-d+T*s | Shift_1y | "
            " s_cur% | s_prev% | s_crit% | alpha | Pass"
        )
        print("-" * 88)
        for r in rows:
            alp = f"{float(r['alpha']):7.4f}" if r["alpha"] is not None else "    N/A"
            print(
                f"{r['country']:13s} | {r['d']:8d} | {r['deduct_D']:8d} | "
                f"{float(r['revert_D']):10.2f} | {float(r['shift']):10.2f} | "
                f"{float(r['s_cur']) * 100:7.2f} | {float(r['s_prev']) * 100:7.2f} | "
                f"{float(r['s_crit']) * 100:7.2f} | {alp} | {str(r['passed'])}"
            )
    print("-" * 88)
    print("Exact rational D-d+T*s for top 4 lowest share-revert balances:")
    for r in sorted(rows, key=lambda x: x["revert_D"])[:4]:
        rev = r["revert_D"]
        alp = r["alpha"]
        print(
            f"  {r['country']:11s}: D-d={r['deduct_D']:8d}, "
            f"D-d+T*s = {rev.numerator}/{rev.denominator} ({float(rev):.2f}), "
            f"alpha = {alp.numerator}/{alp.denominator} ({float(alp):.6f})"
        )
    k_all, rev_all, dual_all = min_joint_revert(rows, summary["D"], set())
    print(
        f"Min countries to erase D (all EU27): k={k_all}, "
        f"revert_sets={len(rev_all)}, dual_pass_sets={len(dual_all)}"
    )
    k_node, rev_node, dual_node = min_joint_revert(rows, summary["D"], {"Germany"})
    print(
        f"Min countries to erase D (excl. Germany): k={k_node}, "
        f"revert_sets={len(rev_node)}, dual_pass_sets={len(dual_node)}, "
        f"strongest={rev_node[0][0]} (revert_D={float(rev_node[0][1]):.2f}, D-sum_d={rev_node[0][2]})"
    )
    if not dual_node:
        for k2 in range(k_node + 1, 5):
            pool = [r for r in rows if r["country"] != "Germany"]
            dh = []
            for comb in itertools.combinations(pool, k2):
                sh_sum = sum(r["shift"] for r in comb)
                rem_ded = summary["D"] - sum(r["d"] for r in comb)
                if sh_sum >= summary["D"] and rem_ded > 0:
                    dh.append((tuple(r["country"] for r in comb), float(Fraction(summary["D"], 1) - sh_sum), rem_ded))
            if dh:
                dh.sort(key=lambda x: x[1])
                print(
                    f"Min dual-pass countries (excl. Germany): k={k2}, count={len(dh)}, "
                    f"strongest={dh[0][0]} (revert_D={dh[0][1]:.2f}, D-sum_d={dh[0][2]})"
                )
                break


def print_spec_comparison(label, rows_ref, rows_alt):
    print("=" * 88)
    print(f"COUNTRY-BY-COUNTRY COMPARISON: {label}")
    print("Country | Ref D-d+T*s | Alt D-d+T*s | Diff(Alt-Ref) | Ref_Pass | Alt_Pass")
    print("-" * 88)
    for r1, r2 in zip(rows_ref, rows_alt):
        diff = r2["revert_D"] - r1["revert_D"]
        print(
            f"{r1['country']:13s} | {float(r1['revert_D']):11.2f} | {float(r2['revert_D']):11.2f} | "
            f"{float(diff):+13.2f} | {str(r1['passed']):8s} | {str(r2['passed']):8s}"
        )


def audit_revisions(countries, data):
    print("=" * 88)
    print("CROSS-RELEASE REVISION AUDIT")
    checks = [
        ("N61_prev vs N51_cur (Nov 2025 rev vs init)", [(1, "N61", "prev")], [(1, "N51", "")]),
        ("D52_prev vs D42_cur (FY 2024 rev vs init)", [(1, "D52", "prev")], [(1, "D42", "")]),
        ("(N62_cur-O62_cur) vs N61_cur (Jan-Oct 2026 rev)", [(1, "N62", ""), (-1, "O62", "")], [(1, "N61", "")]),
        ("(D52_cur-N52_cur) vs D51_cur (Spec C Nov diff)", [(1, "D52", ""), (-1, "N52", "")], [(1, "D51", "")]),
        ("(D52_cur-O52_cur) vs (N51_cur+D51_cur) (Spec C Oct diff)", [(1, "D52", ""), (-1, "O52", "")], [(1, "N51", ""), (1, "D51", "")]),
        ("(D52_prev-N52_prev) vs D51_prev (Spec C Dec24 tail)", [(1, "D52", "prev"), (-1, "N52", "prev")], [(1, "D51", "prev")]),
    ]
    for label, e1, e2 in checks:
        changed = []
        for c in countries:
            db = sum(s * data[t][c][p + "B"] for s, t, p in e1) - sum(s * data[t][c][p + "B"] for s, t, p in e2)
            dp = sum(s * data[t][c][p + "P"] for s, t, p in e1) - sum(s * data[t][c][p + "P"] for s, t, p in e2)
            dt = sum(s * data[t][c][p + "T"] for s, t, p in e1) - sum(s * data[t][c][p + "T"] for s, t, p in e2)
            if db != 0 or dp != 0 or dt != 0:
                changed.append((c, db, dp, dt))
        eu_db = sum(x[1] for x in changed)
        eu_dp = sum(x[2] for x in changed)
        eu_dt = sum(x[3] for x in changed)
        de_flag = any(x[0] == "Germany" for x in changed)
        print(
            f"  {label}: {len(changed)} states revised | "
            f"EU delta(B,P,T)=({eu_db:+d},{eu_dp:+d},{eu_dt:+d}) | "
            f"delta(B-P)={eu_db - eu_dp:+d} | Germany_revised={de_flag}"
        )


def main():
    in_path = sys.argv[1] if len(sys.argv) > 1 else "ev01_input.txt"
    b_len, b_sha, tables, countries, data = load_ev01(in_path)
    print(f"EV01 Block Bytes : {b_len} (expected {EXPECTED_BYTES}, match={b_len == EXPECTED_BYTES})")
    print(f"EV01 Block SHA256: {b_sha}")
    print(f"SHA256 Match     : {b_sha == EXPECTED_SHA256}")
    rec_ok, rec_list = reconcile_tables(tables, countries, data)
    print(f"EU27 vs EU Row Reconciliation across {len(tables)} tables x 6 cols (66 sums): ALL_EXACT={rec_ok}")
    if not rec_ok:
        for src, diffs in rec_list:
            if diffs:
                print(f"  DISCREPANCY in {src}: {diffs}")
        print("FINAL VERDICT: INCONCLUSIVE (reconciliation failure)")
        return

    s_ao, r_ao, w_ao = evaluate_window(
        countries, data,
        [(1, "O62", ""), (1, "N51", ""), (1, "D51", "")],
        [(1, "O62", "prev"), (1, "N51", "prev"), (1, "D51", "prev")],
    )
    s_an, r_an, w_an = evaluate_window(
        countries, data,
        [(1, "N62", ""), (1, "D51", "")],
        [(1, "N62", "prev"), (1, "D51", "prev")],
    )
    s_bo, r_bo, w_bo = evaluate_window(
        countries, data,
        [(1, "O62", ""), (1, "N51", ""), (1, "D51", "")],
        [(1, "O52", ""), (1, "N41", ""), (1, "D41", "")],
    )
    s_bn, r_bn, w_bn = evaluate_window(
        countries, data,
        [(1, "N62", ""), (1, "D51", "")],
        [(1, "N52", ""), (1, "D41", "")],
    )
    s_co, r_co, w_co = evaluate_window(
        countries, data,
        [(1, "O62", ""), (1, "D52", ""), (-1, "O52", "")],
        [(1, "O62", "prev"), (1, "D52", "prev"), (-1, "O52", "prev")],
    )
    s_cn, r_cn, w_cn = evaluate_window(
        countries, data,
        [(1, "N62", ""), (1, "D52", ""), (-1, "N52", "")],
        [(1, "N62", "prev"), (1, "D52", "prev"), (-1, "N52", "prev")],
    )

    print_window_report("SPEC A - WINDOW 1: 12M ENDING OCT 2026 (O62 + N51 + D51, in-table prev)", s_ao, r_ao, w_ao, True)
    print_window_report("SPEC A - WINDOW 2: 12M ENDING NOV 2026 (N62 + D51, in-table prev)", s_an, r_an, w_an, True)
    print_window_report("SPEC B - WINDOW 1: 12M ENDING OCT 2026 (first-release baseline O52+N41+D41)", s_bo, r_bo, w_bo, False)
    print_window_report("SPEC B - WINDOW 2: 12M ENDING NOV 2026 (first-release baseline N52+D41)", s_bn, r_bn, w_bn, False)
    print_window_report("SPEC C - WINDOW 1: 12M ENDING OCT 2026 (cumulative diff O62+D52-O52)", s_co, r_co, w_co, False)
    print_window_report("SPEC C - WINDOW 2: 12M ENDING NOV 2026 (cumulative diff N62+D52-N52)", s_cn, r_cn, w_cn, False)

    print_spec_comparison("OCT 2026 SPEC A (Ref) vs SPEC B (Alt)", r_ao, r_bo)
    print_spec_comparison("NOV 2026 SPEC A (Ref) vs SPEC B (Alt)", r_an, r_bn)
    print_spec_comparison("OCT 2026 SPEC A (Ref) vs SPEC C (Alt)", r_ao, r_co)
    print_spec_comparison("NOV 2026 SPEC A (Ref) vs SPEC C (Alt)", r_an, r_cn)

    audit_revisions(countries, data)

    s_st, r_st, w_st = evaluate_window(
        countries, data,
        [(1, "O62", ""), (1, "N61", "prev"), (1, "D51", "")],
        [(1, "O62", "prev"), (1, "N51", "prev"), (1, "D51", "prev")],
    )
    print(f"Revision Stress-Test (Oct 2026 replacing N51_cur with N61_prev): D={s_st['D']}, witnesses={w_st}")

    w_a = sorted(set(w_ao) & set(w_an))
    w_b = sorted(set(w_bo) & set(w_bn))
    w_c = sorted(set(w_co) & set(w_cn))
    w_ab = sorted(set(w_a) & set(w_b))
    a_pass = len(w_a) > 0
    b_pass = len(w_b) > 0
    if a_pass and b_pass and len(w_ab) > 0:
        verdict = "ROBUSTLY SUPPORTED"
    elif (not a_pass) and (not b_pass):
        verdict = "FAILED"
    else:
        verdict = "INCONCLUSIVE"

    print("=" * 88)
    print("FROZEN DECISION SUMMARY")
    print(f"  Spec A 2-window intersection W_A : {w_a} (truth={a_pass})")
    print(f"  Spec B 2-window intersection W_B : {w_b} (truth={b_pass})")
    print(f"  Joint intersection W_A cap W_B   : {w_ab}")
    print(f"  Secondary Spec C intersection W_C: {w_c}")
    print(f"  FINAL PRE-FROZEN VERDICT         : {verdict}")

    d_11m = data["N62"]["EU"]["B"] - data["N62"]["EU"]["P"]
    d_de_11m = data["N62"]["Germany"]["B"] - data["N62"]["Germany"]["P"]
    t_de_11m = data["N62"]["Germany"]["T"]
    s_de_25 = Fraction(data["D52"]["Germany"]["B"] - data["D52"]["Germany"]["P"], data["D52"]["Germany"]["T"])
    print("=" * 88)
    print("DEC 2026 (FULL-YEAR 2026) CONTINUATION / FALSIFICATION CONSTANTS (Spec B baseline)")
    print(f"  Jan-Nov 2026 EU27 net D_11m={d_11m}, Germany d_DE_11m={d_de_11m}, EU26_excl_DE={d_11m - d_de_11m}")
    print(f"  Germany T_DE_11m={t_de_11m}, FY2025 s_DE_2025={s_de_25.numerator}/{s_de_25.denominator} ({float(s_de_25) * 100:.6f}%)")


if __name__ == "__main__":
    main()
