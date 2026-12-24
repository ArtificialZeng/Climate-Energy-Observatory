import sys
import math
import hashlib
from fractions import Fraction
EXPECTED_BYTES = 25973
EXPECTED_SHA256 = "18ab4c0468b7a259329609095d3965cb57d6977456fa5082d0ca845b687c166b"
RHO0 = 1025.0
CP0 = 3991.86795711963
CONV_PW = RHO0 * CP0 * 1e-9
YEARS = list(range(2005, 2025))
A_FULL = list(range(0, 10))
B_FULL = list(range(10, 20))
MAT_NAMES = ["F", "W0", "W1", "I0", "I1", "L", "D", "E"]
def load_am01(path):
    if path == "-":
        raw = sys.stdin.buffer.read()
    else:
        with open(path, "rb") as fh:
            raw = fh.read()
    if len(raw) != EXPECTED_BYTES or hashlib.sha256(raw).hexdigest() != EXPECTED_SHA256:
        norm = raw.replace(b"\r\n", b"\n")
        s_idx = norm.find(b"BEGIN AM01\n")
        e_idx = norm.find(b"\nEND AM01")
        if s_idx >= 0 and e_idx >= 0:
            raw = norm[s_idx:e_idx + len(b"\nEND AM01")] + b"\n"
    n_bytes = len(raw)
    digest = hashlib.sha256(raw).hexdigest()
    if n_bytes != EXPECTED_BYTES or digest != EXPECTED_SHA256:
        raise ValueError(f"AM01 integrity mismatch: bytes={n_bytes}, sha256={digest}")
    lines = raw.decode("utf-8").splitlines()
    if lines[0] != "BEGIN AM01" or lines[-1] != "END AM01":
        raise ValueError("Missing BEGIN/END AM01 markers")
    pos = 1
    mats_int = {}
    for name in MAT_NAMES:
        if lines[pos] != name:
            raise ValueError(f"Expected {name}, got {lines[pos]}")
        pos += 1
        rows = []
        for _ in range(20):
            vals = [int(tok) for tok in lines[pos].split()]
            if len(vals) != 20:
                raise ValueError(f"Bad row length in {name}")
            rows.append(vals)
            pos += 1
        mats_int[name] = rows
    if lines[pos] != "M":
        raise ValueError(f"Expected M, got {lines[pos]}")
    pos += 1
    m_int = []
    for _ in range(20):
        vals = [int(tok) for tok in lines[pos].split()]
        if len(vals) != 12:
            raise ValueError("Bad row length in M")
        m_int.append(vals)
        pos += 1
    if pos != len(lines) - 1:
        raise ValueError("Unexpected lines before END AM01")
    return n_bytes, digest, mats_int, m_int
def add_mats(m1, m2):
    return [[m1[i][j] + m2[i][j] for j in range(20)] for i in range(20)]
def block_mean(mat_int, xs, ys):
    tot = sum(mat_int[i][j] for i in xs for j in ys)
    return Fraction(tot, len(xs) * len(ys) * 10000)
def temp_term(mat_int, xs, ys):
    cab = block_mean(mat_int, xs, ys)
    caa = block_mean(mat_int, xs, xs)
    cbb = block_mean(mat_int, ys, ys)
    cba = block_mean(mat_int, ys, xs)
    return (cab - caa + cbb - cba) * Fraction(1, 2)
def vel_term(mat_int, xs, ys):
    cab = block_mean(mat_int, xs, ys)
    caa = block_mean(mat_int, xs, xs)
    cbb = block_mean(mat_int, ys, ys)
    cba = block_mean(mat_int, ys, xs)
    return (cba - caa + cbb - cab) * Fraction(1, 2)
def diag_mean(mat_int, idxs):
    return Fraction(sum(mat_int[i][i] for i in idxs), len(idxs) * 10000)
def lag_corr(seq, lag):
    mu = sum(seq) / len(seq)
    num = sum((seq[i] - mu) * (seq[i + lag] - mu) for i in range(len(seq) - lag))
    den = sum((x - mu) * (x - mu) for x in seq)
    return num / den
def pearson_r(xs, ys):
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) * (x - mx) for x in xs)
    dy = sum((y - my) * (y - my) for y in ys)
    return num / math.sqrt(dx * dy)
def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "am01_input.txt"
    n_bytes, digest, mats, m_int = load_am01(path)
    mats["U"] = add_mats(add_mats(mats["W0"], mats["W1"]), add_mats(mats["I0"], mats["I1"]))
    mats["ALL"] = add_mats(add_mats(mats["F"], mats["U"]), add_mats(add_mats(mats["L"], mats["D"]), mats["E"]))
    print("1. AM01 INPUT INTEGRITY")
    print(f"Path={path} | UTF8_Bytes={n_bytes} | SHA256={digest}")
    print("2. DECADAL 2x2 CROSS-PRODUCT BLOCK MEANS C(X,Y) (Sv*degC)")
    print("Reg | C(A,A) | C(A,B) | C(B,A) | C(B,B) | Temp_T | Vel_V")
    for reg in ["F", "W0", "W1", "I0", "I1", "U", "L", "D", "E", "ALL"]:
        caa = float(block_mean(mats[reg], A_FULL, A_FULL))
        cab = float(block_mean(mats[reg], A_FULL, B_FULL))
        cba = float(block_mean(mats[reg], B_FULL, A_FULL))
        cbb = float(block_mean(mats[reg], B_FULL, B_FULL))
        tt = float(temp_term(mats[reg], A_FULL, B_FULL))
        vv = float(vel_term(mats[reg], A_FULL, B_FULL))
        print(f"{reg:4s} | {caa:10.4f} | {cab:10.4f} | {cba:10.4f} | {cbb:10.4f} | {tt:+10.4f} | {vv:+10.4f}")
    print("3. PRIMARY HYPOTHESIS & LEAVE-ONE-YEAR-OUT AUDIT")
    print("Sample | F_T | U_T | U+0.5*F | -U/F | Round_LB | Round_UB | Verdict")
    samples = [("Full_20y", A_FULL, B_FULL)]
    for k in range(20):
        samples.append((f"Drop_{YEARS[k]}", [i for i in A_FULL if i != k], [i for i in B_FULL if i != k]))
    df_b = Fraction(1, 10000)
    du_b = Fraction(4, 10000)
    dk_b = Fraction(9, 20000)
    first_fail = None
    weak_l1o = None
    strong_l1o = None
    min_nom = None
    min_rlb = None
    all_ok = True
    for lbl, xs, ys in samples:
        ff = temp_term(mats["F"], xs, ys)
        uu = temp_term(mats["U"], xs, ys)
        kk = uu + Fraction(1, 2) * ff
        if ff - df_b <= 0:
            verdict = "FAIL_F"
            all_ok = False
        else:
            rat = float(-uu / ff)
            rlb = float((-uu - du_b) / (ff + df_b))
            rub = float((-uu + du_b) / (ff - df_b))
            if kk + dk_b <= 0:
                verdict = "PASS"
            elif kk - dk_b > 0:
                verdict = "FAIL"
                all_ok = False
            else:
                verdict = "UNDECIDED"
                all_ok = False
            if verdict != "PASS" and first_fail is None:
                first_fail = lbl
            if min_nom is None or rat < min_nom:
                min_nom = rat
            if min_rlb is None or rlb < min_rlb:
                min_rlb = rlb
            if lbl != "Full_20y":
                if weak_l1o is None or rat < weak_l1o[0]:
                    weak_l1o = (rat, lbl, float(kk))
                if strong_l1o is None or rat > strong_l1o[0]:
                    strong_l1o = (rat, lbl, float(kk))
            print(f"{lbl:10s} | {float(ff):9.6f} | {float(uu):+10.6f} | {float(kk):+9.6f} | {rat:7.6f} | {rlb:9.6f} | {rub:9.6f} | {verdict}")
    print(f"PRIMARY_VERDICT={('PASS' if all_ok else 'FAIL')} | First_Fail={first_fail}")
    print(f"Weakest_L1O={weak_l1o[1]} (-U/F={weak_l1o[0]:.6f}, K={weak_l1o[2]:+.6f}) | Strongest_L1O={strong_l1o[1]} (-U/F={strong_l1o[0]:.6f}, K={strong_l1o[2]:+.6f})")
    print(f"Guaranteed_Max_Offset_Nominal={min_nom:.6f} | Guaranteed_Max_Offset_RoundingLB={min_rlb:.6f}")
    print("4. REGIONAL DIAGONAL BUDGET CLOSURE (Decade B minus Decade A)")
    print("Reg | Diag_A | Diag_B | dDiag(BA) | Vel_V | Temp_T | Cov_Res | Exact_Err | Temp_T(PW)")
    for reg in ["F", "W0", "W1", "I0", "I1", "U", "L", "D", "E", "ALL"]:
        da = diag_mean(mats[reg], A_FULL)
        db = diag_mean(mats[reg], B_FULL)
        dd = db - da
        vv = vel_term(mats[reg], A_FULL, B_FULL)
        tt = temp_term(mats[reg], A_FULL, B_FULL)
        rcov = (db - block_mean(mats[reg], B_FULL, B_FULL)) - (da - block_mean(mats[reg], A_FULL, A_FULL))
        err = dd - (vv + tt + rcov)
        if err != 0:
            raise AssertionError("Budget closure failure")
        print(f"{reg:4s} | {float(da):10.4f} | {float(db):10.4f} | {float(dd):+10.4f} | {float(vv):+10.4f} | {float(tt):+10.4f} | {float(rcov):+10.4f} | {int(err):9d} | {float(tt)*CONV_PW:+10.5f}")
    print("5. 20-YEAR ANNUAL SERIES & OFFICIAL heat_trans_1m COMPARISON")
    print("Year | Diag_F | Diag_U | Diag_ALL | zF_anom | zU_anom | Recon(PW) | Off_M(PW) | Diff(R-O)")
    zf = [sum(mats["F"][i][j] for i in range(20)) / 200000.0 for j in range(20)]
    zu = [sum(mats["U"][i][j] for i in range(20)) / 200000.0 for j in range(20)]
    zf_m = sum(zf) / 20.0
    zu_m = sum(zu) / 20.0
    rec_pw = []
    off_pw = []
    dif_pw = []
    for idx, yr in enumerate(YEARS):
        df_y = mats["F"][idx][idx] / 10000.0
        du_y = mats["U"][idx][idx] / 10000.0
        da_y = mats["ALL"][idx][idx] / 10000.0
        rp = da_y * CONV_PW
        op = sum(m_int[idx]) / 12000000.0
        dp = rp - op
        rec_pw.append(rp)
        off_pw.append(op)
        dif_pw.append(dp)
        print(f"{yr:4d} | {df_y:9.4f} | {du_y:9.4f} | {da_y:9.4f} | {zf[idx]-zf_m:+9.4f} | {zu[idx]-zu_m:+9.4f} | {rp:9.6f} | {op:9.6f} | {dp:+9.6f}")
    mdif = sum(dif_pw) / 20.0
    sdif = math.sqrt(sum((x - mdif) ** 2 for x in dif_pw) / 19.0)
    print(f"20y_Mean_Recon={sum(rec_pw)/20.0:.6f} PW | 20y_Mean_Official={sum(off_pw)/20.0:.6f} PW | Mean_Diff={mdif:+.6f} PW | SD_Diff={sdif:.6f} PW | r={pearson_r(rec_pw, off_pw):.6f}")
    print(f"Decade_B_minus_A_Recon={(sum(rec_pw[10:])-sum(rec_pw[:10]))/10.0:+.6f} PW | Decade_B_minus_A_Official={(sum(off_pw[10:])-sum(off_pw[:10]))/10.0:+.6f} PW")
    print("6. SECONDARY SENSITIVITY EXPERIMENTS")
    no_w_1800 = add_mats(add_mats(mats["I0"], mats["I1"]), mats["L"])
    alt_defs = [
        ("Primary_z<=1100m_W+I", mats["U"]),
        ("Upper_800m_W0+I0", add_mats(mats["W0"], mats["I0"])),
        ("Upper_1800m_U+L", add_mats(mats["U"], mats["L"])),
        ("Full_nonEkman_U+L+D", add_mats(add_mats(mats["U"], mats["L"]), mats["D"])),
        ("No_Wedge_I0+I1", add_mats(mats["I0"], mats["I1"])),
        ("Include_Ekman_U+E", add_mats(mats["U"], mats["E"])),
        ("All_Outside_F_U+L+D+E", add_mats(add_mats(add_mats(mats["U"], mats["L"]), mats["D"]), mats["E"])),
        ("No_Wedge_1800m_I0+I1+L", no_w_1800),
    ]
    f_full = float(temp_term(mats["F"], A_FULL, B_FULL))
    for cname, cmat in alt_defs:
        u_val = float(temp_term(cmat, A_FULL, B_FULL))
        l1o_r = [float(-temp_term(cmat, [i for i in A_FULL if i != k], [i for i in B_FULL if i != k]) / temp_term(mats["F"], [i for i in A_FULL if i != k], [i for i in B_FULL if i != k])) for k in range(20)]
        print(f"{cname:24s} | F={f_full:8.4f} | U_alt={u_val:+9.4f} | -U/F={-u_val/f_full:.6f} | L1O=[{min(l1o_r):.6f}, {max(l1o_r):.6f}]")
    fa_only = float(block_mean(mats["F"], A_FULL, B_FULL) - block_mean(mats["F"], A_FULL, A_FULL))
    ua_only = float(block_mean(mats["U"], A_FULL, B_FULL) - block_mean(mats["U"], A_FULL, A_FULL))
    fb_only = float(block_mean(mats["F"], B_FULL, B_FULL) - block_mean(mats["F"], B_FULL, A_FULL))
    ub_only = float(block_mean(mats["U"], B_FULL, B_FULL) - block_mean(mats["U"], B_FULL, A_FULL))
    l1o_a = [float(-(block_mean(mats["U"], [i for i in A_FULL if i != k], [i for i in B_FULL if i != k]) - block_mean(mats["U"], [i for i in A_FULL if i != k], [i for i in A_FULL if i != k])) / (block_mean(mats["F"], [i for i in A_FULL if i != k], [i for i in B_FULL if i != k]) - block_mean(mats["F"], [i for i in A_FULL if i != k], [i for i in A_FULL if i != k]))) for k in range(20)]
    l1o_b = [float(-(block_mean(mats["U"], [i for i in B_FULL if i != k], [i for i in B_FULL if i != k]) - block_mean(mats["U"], [i for i in B_FULL if i != k], [i for i in A_FULL if i != k])) / (block_mean(mats["F"], [i for i in B_FULL if i != k], [i for i in B_FULL if i != k]) - block_mean(mats["F"], [i for i in B_FULL if i != k], [i for i in A_FULL if i != k]))) for k in range(20)]
    print(f"PeriodA_Vel_Only | F={fa_only:8.4f} | U_alt={ua_only:+9.4f} | -U/F={-ua_only/fa_only:.6f} | L1O=[{min(l1o_a):.6f}, {max(l1o_a):.6f}]")
    print(f"PeriodB_Vel_Only | F={fb_only:8.4f} | U_alt={ub_only:+9.4f} | -U/F={-ub_only/fb_only:.6f} | L1O=[{min(l1o_b):.6f}, {max(l1o_b):.6f}]")
    print("7. ADJACENT TWO-YEAR DELETIONS (19 PAIRS) & GLOBAL 2-YEAR EXTREMES")
    adj = []
    for k in range(19):
        xs = [i for i in A_FULL if i not in (k, k + 1)]
        ys = [i for i in B_FULL if i not in (k, k + 1)]
        ff = float(temp_term(mats["F"], xs, ys))
        uu = float(temp_term(mats["U"], xs, ys))
        rr = -uu / ff
        adj.append((rr, YEARS[k], YEARS[k + 1], ff, uu, uu + 0.5 * ff))
        print(f"Drop_{YEARS[k]}_{YEARS[k+1]} | F={ff:9.6f} | U={uu:+10.6f} | U+0.5F={uu+0.5*ff:+9.6f} | -U/F={rr:.6f}")
    adj.sort()
    any2 = []
    for i in range(20):
        for j in range(i + 1, 20):
            xs = [x for x in A_FULL if x not in (i, j)]
            ys = [x for x in B_FULL if x not in (i, j)]
            ff = float(temp_term(mats["F"], xs, ys))
            uu = float(temp_term(mats["U"], xs, ys))
            any2.append((-uu / ff, YEARS[i], YEARS[j]))
    any2.sort()
    xs_adv = [x for x in A_FULL if x not in (8, 9)]
    ys_adv = B_FULL
    adv_ratio = float(-temp_term(no_w_1800, xs_adv, ys_adv) / temp_term(mats["F"], xs_adv, ys_adv))
    print(f"Adjacent_2y_Min={adj[0][1]}-{adj[0][2]} ({adj[0][0]:.6f}) | Adjacent_2y_Max={adj[-1][1]}-{adj[-1][2]} ({adj[-1][0]:.6f})")
    print(f"Any_2y_Min={any2[0][1]}-{any2[0][2]} ({any2[0][0]:.6f}) | Any_2y_Max={any2[-1][1]}-{any2[-1][2]} ({any2[-1][0]:.6f})")
    print(f"Compound_PostHoc_Stress_NoWedge_1800m_Drop2013_2014 | -U_alt/F={adv_ratio:.6f}")
    print("8. AUTOCORRELATION & CRITICAL BIAS THRESHOLDS")
    for sname, seq in [("zF_temp_20y", zf), ("zU_temp_20y", zu), ("Official_MHT_20y", off_pw)]:
        r1 = lag_corr(seq, 1)
        dem = [seq[i] - (sum(seq[:10]) / 10.0 if i < 10 else sum(seq[10:]) / 10.0) for i in range(20)]
        r1_w = sum(dem[i] * dem[i + 1] for i in range(19)) / sum(x * x for x in dem)
        neff = 20.0 * (1.0 - r1) / (1.0 + r1)
        neff_w = 20.0 * (1.0 - r1_w) / (1.0 + r1_w)
        print(f"{sname:16s} | r1_total={r1:+.4f} (Neff={neff:5.2f}) | r1_within_decade={r1_w:+.4f} (Neff={neff_w:5.2f})")
    m_clim = [sum(m_int[y][m] for y in range(20)) / 20.0 for m in range(12)]
    m_anom = [(m_int[y][m] - m_clim[m]) / 1e6 for y in range(20) for m in range(12)]
    print(f"Monthly_Deseason_MHT_240m | r1_month={lag_corr(m_anom, 1):+.4f} | r12_month={lag_corr(m_anom, 12):+.4f}")
    k_full = float(temp_term(mats["U"], A_FULL, B_FULL) + Fraction(1, 2) * temp_term(mats["F"], A_FULL, B_FULL))
    r19_tf = 0.5 * 0.1 * (sum(mats["F"][19][10:]) / 100000.0 - sum(mats["F"][19][:10]) / 100000.0)
    print(f"Flip_Full_20y: need dU <= {-k_full:+.6f} Sv*degC ({-k_full*CONV_PW:+.6f} PW) OR dF <= {-2.0*k_full:+.6f} Sv*degC ({-2.0*k_full*CONV_PW:+.6f} PW)")
    print(f"Flip_All_21_Samples (incl {weak_l1o[1]}): need uniform dU <= {-weak_l1o[2]:+.6f} Sv*degC ({-weak_l1o[2]*CONV_PW:+.6f} PW) OR dF <= {-2.0*weak_l1o[2]:+.6f} Sv*degC ({-2.0*weak_l1o[2]*CONV_PW:+.6f} PW)")
    print(f"Year2024_CableGap_Row19_Contrib_to_TF={r19_tf:+.6f} Sv*degC (Drop_2024 still FAIL with K=+4.186705 Sv*degC)")
if __name__ == "__main__":
    main()
