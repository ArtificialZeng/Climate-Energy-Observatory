#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Research CO27 / 01 - Locked Verification, Backtest & Self-Check Script
# Data attribution:
#   1. NOAA Global Monitoring Laboratory (Dr. Xin Lan, NOAA/GML) & Scripps Institution
#      of Oceanography (Dr. Ralph Keeling, UC San Diego): co2_mm_mlo.txt (1958-03..2026-11)
#   2. NOAA Physical Sciences Laboratory (PSL) / NOAA NCEI: nina34.anom.data
#      (ERSST V6, 1981-2010 base period anomalies, deg C, 1958..2026)

import argparse
import hashlib
import io
import math
import os
import sys
import numpy as np
import pandas as pd
from scipy import stats

EXPECTED_GML_SHA256 = "645e4508cd6a5fcb543a5248dc294bedf924614dbb455f8ed630c3506632107f"
EXPECTED_PSL_SHA256 = "e3572ef7d0539e1bf274e56a34e970041eaa3f667013bb9356ee10c8ee7c3f5e"
GML_HEADER = "year,month,average,ndays,sdev,unc"
PSL_HEADER = "year,jan,feb,mar,apr,may,jun,jul,aug,sep,oct,nov,dec"

def extract_sealed_blocks(raw_text):
    if "BEGIN_GML" in raw_text and "BEGIN_PSL" in raw_text:
        part1 = raw_text.split("BEGIN_GML", 1)[1]
        gml_str, part2 = part1.split("BEGIN_PSL", 1)
        if "END_CO27" in part2:
            psl_str = part2.split("END_CO27", 1)[0]
        else:
            psl_str = part2
        return gml_str.strip(), psl_str.strip()
    if GML_HEADER in raw_text and PSL_HEADER in raw_text:
        part1 = raw_text.split(GML_HEADER, 1)[1]
        gml_body, part2 = part1.split(PSL_HEADER, 1)
        if "END_CO27" in part2:
            part2 = part2.split("END_CO27", 1)[0]
        gml_lines = [GML_HEADER] + [ln.strip() for ln in gml_body.strip().splitlines() if ln.strip() and ln.strip()[0].isdigit()]
        psl_lines = [PSL_HEADER] + [ln.strip() for ln in part2.strip().splitlines() if ln.strip() and ln.strip()[0].isdigit()]
        return "\n".join(gml_lines), "\n".join(psl_lines)
    raise ValueError("Input text must contain BEGIN_GML..BEGIN_PSL..END_CO27 or both GML and PSL CSV headers.")

def load_archived_inputs(argv=None):
    parser = argparse.ArgumentParser(description="CO27/01 Locked Algorithm & Self-Check")
    parser.add_argument("archive", nargs="?", default=None, help="Path to file containing the two CSV blocks")
    parser.add_argument("--gml", default=None, help="Optional path to standalone GML CSV file")
    parser.add_argument("--psl", default=None, help="Optional path to standalone PSL CSV file")
    args = parser.parse_args(argv)
    if args.gml and args.psl:
        with open(args.gml, "r", encoding="utf-8") as f1, open(args.psl, "r", encoding="utf-8") as f2:
            return f1.read().strip(), f2.read().strip()
    if args.archive and os.path.exists(args.archive):
        with open(args.archive, "r", encoding="utf-8") as f:
            return extract_sealed_blocks(f.read())
    for candidate in ("co27_sealed_input.txt", "co27_archive.txt", "prompt.txt"):
        if os.path.exists(candidate):
            with open(candidate, "r", encoding="utf-8") as f:
                return extract_sealed_blocks(f.read())
    if os.path.exists("gml.csv") and os.path.exists("psl.csv"):
        with open("gml.csv", "r", encoding="utf-8") as f1, open("psl.csv", "r", encoding="utf-8") as f2:
            return f1.read().strip(), f2.read().strip()
    if not sys.stdin.isatty():
        stdin_data = sys.stdin.read()
        if stdin_data.strip():
            return extract_sealed_blocks(stdin_data)
    raise FileNotFoundError("Provide archive file path (BEGIN_GML..END_CO27 or two CSV blocks), --gml/--psl, or pipe via stdin.")

def fit_ols_and_predict(X_train, y_train, x_new):
    n, p = X_train.shape
    beta, _, rank, _ = np.linalg.lstsq(X_train, y_train, rcond=None)
    assert rank == p, f"Rank deficiency in OLS design matrix: rank={rank} < p={p}"
    resid = y_train - (X_train @ beta)
    ortho_err = float(np.max(np.abs(X_train.T @ resid)))
    assert ortho_err < 1e-10, f"OLS normal-equation orthogonality check failed: {ortho_err}"
    dof = n - p
    s2 = float(np.sum(resid ** 2) / dof)
    xtx_inv = np.linalg.inv(X_train.T @ X_train)
    leverage = float(x_new @ xtx_inv @ x_new)
    se_pred = math.sqrt(s2 * (1.0 + leverage))
    point_pred = float(x_new @ beta)
    return point_pred, se_pred, leverage, dof, beta, math.sqrt(s2)

def main(argv=None):
    gml_str, psl_str = load_archived_inputs(argv)
    gml_sha = hashlib.sha256(gml_str.encode("utf-8")).hexdigest()
    psl_sha = hashlib.sha256(psl_str.encode("utf-8")).hexdigest()
    assert gml_sha == EXPECTED_GML_SHA256, f"GML SHA256 mismatch: {gml_sha}"
    assert psl_sha == EXPECTED_PSL_SHA256, f"PSL SHA256 mismatch: {psl_sha}"
    gml = pd.read_csv(io.StringIO(gml_str))
    psl_raw = pd.read_csv(io.StringIO(psl_str))

    # 1. Automated Data Integrity & Cutoff Self-Checks
    assert list(gml.columns) == ["year", "month", "average", "ndays", "sdev", "unc"], "Unexpected GML columns"
    assert len(gml) == 825, f"Expected 825 GML rows, found {len(gml)}"
    exp_ym = [(y, m) for y in range(1958, 2027) for m in range(1, 13) if not (y == 1958 and m < 3) and not (y == 2026 and m > 11)]
    assert list(zip(gml["year"], gml["month"])) == exp_ym, "GML chronological continuity check failed"
    assert bool((gml["average"] > 300.0).all() and (gml["average"] < 450.0).all()), "Invalid CO2 mole fraction detected"
    assert not bool(((gml["year"] == 2026) & (gml["month"] >= 12)).any()), "Forbidden >=2026-12 GML data present"

    month_cols = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    assert list(psl_raw.columns) == ["year"] + month_cols, "Unexpected PSL columns"
    assert len(psl_raw) == 69, f"Expected 69 PSL rows (1958-2026), found {len(psl_raw)}"
    assert list(psl_raw["year"]) == list(range(1958, 2027)), "PSL year sequence check failed"
    assert float(psl_raw.loc[psl_raw["year"] == 2026, "dec"].iloc[0]) == -99.99, "Expected -99.99 sentinel in 2026 dec"
    psl = psl_raw.copy()
    for c in month_cols:
        psl[c] = psl[c].where(psl[c] > -90.0, np.nan)
    assert int(psl[month_cols].isna().sum().sum()) == 1, "Expected exactly 1 missing PSL cell (2026 dec)"
    assert pd.isna(psl.loc[psl["year"] == 2026, "dec"].iloc[0]), "Failed to mask -99.99 as NaN"

    # Verify negative ancillary precision flags are NOT dropped as missing CO2 months
    sio_early = gml[(gml["year"] < 1974) | ((gml["year"] == 1974) & (gml["month"] <= 4))]
    post_1974 = gml[(gml["year"] > 1974) | ((gml["year"] == 1974) & (gml["month"] >= 5))]
    noaa_interp = post_1974[(post_1974["ndays"] < 0) | (post_1974["sdev"] < 0) | (post_1974["unc"] <= 0)]
    assert len(sio_early) == 194, "Expected 194 early Scripps rows (1958-03..1974-04)"
    assert list(zip(noaa_interp["year"], noaa_interp["month"])) == [(1975, 12), (1984, 4)], "Unexpected NOAA interpolated months"

    # 2. Construct H_t (Jan-Jun equal-weighted mean) and y_t (1960..2026)
    h1_grp = gml[gml["month"].isin([1, 2, 3, 4, 5, 6])].groupby("year")["average"]
    h1_means = h1_grp.mean()[h1_grp.count() == 6]
    assert list(h1_means.index) == list(range(1959, 2027)), "Expected full H1 means for 1959..2026"
    y_dict = {t: float(h1_means.loc[t] - h1_means.loc[t - 1]) for t in range(1960, 2027)}
    y_series = pd.Series(y_dict, name="y")
    assert len(y_series) == 67, "Expected 67 historical y_t values (1960..2026)"

    # 3. Construct locked predictors B_t, X_t, Z_t for u = 1970..2027 (cutoff: Nov of t-1)
    son_co2_grp = gml[gml["month"].isin([9, 10, 11])].groupby("year")["average"]
    assert bool((son_co2_grp.count() == 3).all()), "Incomplete Sep-Nov CO2 months"
    son_co2 = son_co2_grp.mean()
    psl_idx = psl.set_index("year")
    son_nino = psl_idx[["sep", "oct", "nov"]].mean(axis=1)
    assert not bool(son_nino.isna().any()), "Unexpected NaN in Sep-Nov Nino3.4"

    feat_rows = []
    for t in range(1970, 2028):
        prior_10 = [y_dict[k] for k in range(t - 10, t)]
        assert len(prior_10) == 10, "B_t must average exactly 10 prior y values"
        B_t = float(np.mean(prior_10))
        telescopic = float((h1_means.loc[t - 1] - h1_means.loc[t - 11]) / 10.0)
        assert abs(B_t - telescopic) < 1e-11, f"Telescopic B_t check failed at {t}"
        X_t = float(son_nino.loc[t - 1])
        Z_t = float((son_co2.loc[t - 1] - son_co2.loc[t - 2]) - B_t)
        y_t = y_dict.get(t, np.nan)
        d_t = float(y_t - B_t) if not np.isnan(y_t) else np.nan
        feat_rows.append({"year": t, "y": y_t, "B": B_t, "X": X_t, "Z": Z_t, "d": d_t})
    df = pd.DataFrame(feat_rows).set_index("year")

    # 4. Strictly Causal Rolling OLS Backtest for t = 1990..2027 (training u = 1970..t-1)
    bt_rows = []
    for t in range(1990, 2028):
        train = df.loc[1970:t - 1]
        assert int(train.index.min()) == 1970 and int(train.index.max()) == t - 1, "Training window leakage!"
        assert len(train) == t - 1970, "Unexpected training row count"
        d_tr = train["d"].to_numpy(dtype=float)
        B_t = float(df.loc[t, "B"])
        X_t = float(df.loc[t, "X"])
        Z_t = float(df.loc[t, "Z"])

        X1_tr = np.column_stack([np.ones(len(train)), train["X"].to_numpy(dtype=float)])
        x1_new = np.array([1.0, X_t], dtype=float)
        dhat1, se1, lev1, dof1, b1, s1 = fit_ols_and_predict(X1_tr, d_tr, x1_new)
        pred1 = B_t + dhat1

        X2_tr = np.column_stack([np.ones(len(train)), train["X"].to_numpy(dtype=float), train["Z"].to_numpy(dtype=float)])
        x2_new = np.array([1.0, X_t, Z_t], dtype=float)
        dhat2, se2, lev2, dof2, b2, s2 = fit_ols_and_predict(X2_tr, d_tr, x2_new)
        pred2 = B_t + dhat2

        t90 = float(stats.t.ppf(0.95, df=dof2))
        t95 = float(stats.t.ppf(0.975, df=dof2))
        actual = float(df.loc[t, "y"]) if not np.isnan(df.loc[t, "y"]) else np.nan
        bt_rows.append({
            "year": t, "n_train": len(train), "B": B_t, "X": X_t, "Z": Z_t,
            "pred_B": B_t, "pred_M1": pred1, "pred_M2": pred2, "actual": actual,
            "err_B": actual - B_t if not np.isnan(actual) else np.nan,
            "err_M1": actual - pred1 if not np.isnan(actual) else np.nan,
            "err_M2": actual - pred2 if not np.isnan(actual) else np.nan,
            "se_M2": se2, "lev_M2": lev2,
            "pi90_lo_M2": pred2 - t90 * se2, "pi90_hi_M2": pred2 + t90 * se2,
            "pi95_lo_M2": pred2 - t95 * se2, "pi95_hi_M2": pred2 + t95 * se2,
            "b2_0": float(b2[0]), "b2_X": float(b2[1]), "b2_Z": float(b2[2]), "resid_sd_M2": s2
        })
    res = pd.DataFrame(bt_rows).set_index("year")

    # 5. Unrounded Evaluation of the Four Simultaneous Claim Criteria
    ev = res.loc[1990:2026]
    assert len(ev) == 37, "Evaluation window 1990..2026 must have 37 years"
    mae_B = float(ev["err_B"].abs().mean())
    mae_M1 = float(ev["err_M1"].abs().mean())
    mae_M2 = float(ev["err_M2"].abs().mean())
    ratio_M2_M1 = mae_M2 / mae_M1
    max_hist_y = float(y_series.max())
    max_hist_yr = int(y_series.idxmax())
    pred_2027_M2 = float(res.loc[2027, "pred_M2"])
    pred_2027_M1 = float(res.loc[2027, "pred_M1"])

    c1_pass = bool(mae_M2 <= 0.90 * mae_M1)
    c2_pass = bool(mae_M2 < mae_B)
    c3_pass = bool(max_hist_y <= 4.00)
    c4_pass = bool(pred_2027_M2 > 4.00)
    claim_pass = bool(c1_pass and c2_pass and c3_pass and c4_pass)

    print("==============================================================================")
    print("[CO27 / 01] AUTOMATED SELF-CHECK & LOCKED ALGORITHM EXECUTION LOG")
    print("==============================================================================")
    print(f"GML Archive Rows : {len(gml)} (1958-03..2026-11) | SHA256_match={gml_sha == EXPECTED_GML_SHA256}")
    print(f"PSL Archive Rows : {len(psl)} (1958..2026, 2026-12=-99.99->NaN) | SHA256_match={psl_sha == EXPECTED_PSL_SHA256}")
    print(f"Early SIO Rows   : {len(sio_early)} (1958-03..1974-04) | Post-1974 NOAA Interp: [(1975,12), (1984,4)]")
    print("All Integrity, No-Leakage, Telescopic & OLS Orthogonality Assertions: PASSED")
    print("------------------------------------------------------------------------------")
    print("FOUR SIMULTANEOUS CLAIM CRITERIA (UNROUNDED FLOATING-POINT):")
    print(f"  [C1] MAE_M2 <= 0.90 * MAE_M1 : {mae_M2:.12f} <= {0.90 * mae_M1:.12f} (ratio={ratio_M2_M1:.12f}, rel_imp={(1.0 - ratio_M2_M1)*100:.6f}%) -> {'PASS' if c1_pass else 'FAIL'}")
    print(f"  [C2] MAE_M2 <  MAE_Baseline  : {mae_M2:.12f} <  {mae_B:.12f} (rel_imp={(1.0 - mae_M2/mae_B)*100:.6f}%) -> {'PASS' if c2_pass else 'FAIL'}")
    print(f"  [C3] max_[1960..2026] y <= 4 : max={max_hist_y:.12f} ppm (in {max_hist_yr}) <= 4.00 -> {'PASS' if c3_pass else 'FAIL'}")
    print(f"  [C4] pred_2027_M2 > 4.00 ppm : pred_M2={pred_2027_M2:.12f} ppm (pred_M1={pred_2027_M1:.12f} ppm) > 4.00 -> {'PASS' if c4_pass else 'FAIL'}")
    print(f"OVERALL CLAIM DECISION         : {'CANDIDATE FORECAST (PENDING 2027-06)' if claim_pass else 'CLAIM REJECTED / TERMINATED (FAILED C4)'}")
    print("------------------------------------------------------------------------------")

    # 6. Historical Extremes (Top 5 and Bottom 3)
    print("HISTORICAL H1 YoY INCREMENT EXTREMES (1960-2026, n=67):")
    for yr, val in y_series.sort_values(ascending=False).head(5).items():
        print(f"  MAX-RANK: {yr} -> y={val:.6f} ppm (H1_{yr}={h1_means.loc[yr]:.6f}, H1_{yr-1}={h1_means.loc[yr-1]:.6f})")
    for yr, val in y_series.sort_values(ascending=True).head(3).items():
        print(f"  MIN-RANK: {yr} -> y={val:.6f} ppm (H1_{yr}={h1_means.loc[yr]:.6f}, H1_{yr-1}={h1_means.loc[yr-1]:.6f})")

    # 7. Year-by-Year Comparison Table (1990-2027)
    print("------------------------------------------------------------------------------")
    print("YEAR-BY-YEAR INPUTS, FORECASTS, ACTUALS & RESIDUALS (e_t = actual - pred):")
    hdr = f"{'Year':>4s} {'B_t':>8s} {'X_t':>8s} {'Z_t':>8s} {'Pred_B':>8s} {'Pred_M1':>8s} {'Pred_M2':>8s} {'Actual':>8s} {'Err_B':>8s} {'Err_M1':>8s} {'Err_M2':>8s}"
    print(hdr)
    for t in range(1990, 2028):
        r = res.loc[t]
        act_s = f"{r['actual']:8.4f}" if not np.isnan(r["actual"]) else "      NA"
        eb_s = f"{r['err_B']:+8.4f}" if not np.isnan(r["err_B"]) else "      NA"
        e1_s = f"{r['err_M1']:+8.4f}" if not np.isnan(r["err_M1"]) else "      NA"
        e2_s = f"{r['err_M2']:+8.4f}" if not np.isnan(r["err_M2"]) else "      NA"
        print(f"{t:4d} {r['B']:8.4f} {r['X']:+8.4f} {r['Z']:+8.4f} {r['pred_B']:8.4f} {r['pred_M1']:8.4f} {r['pred_M2']:8.4f} {act_s} {eb_s} {e1_s} {e2_s}")

    # 8. Extreme Years, Subset Sensitivity, Intervals & 2027 OOD Diagnostics
    print("------------------------------------------------------------------------------")
    print("SUBSET SENSITIVITY CHECKS (1990-2026 EVALUATION WINDOW):")
    subsets = [
        ("Full 1990-2026 (n=37)", set()),
        ("Only Extreme El Nino {1998,2016,2024} (n=3)", set(range(1990, 2027)) - {1998, 2016, 2024}),
        ("Drop Extreme {1998,2016,2024} (n=34)", {1998, 2016, 2024}),
        ("Drop Volcano Direct {2023,2024} (n=35)", {2023, 2024}),
        ("Drop Volcano Post-2022 {2023..2026} (n=33)", {2023, 2024, 2025, 2026}),
        ("Drop 1984-Interp B_t Window {1990..1995} (n=31)", {1990, 1991, 1992, 1993, 1994, 1995}),
        ("Drop All Flagged {1990..95,98,16,23..26} (n=25)", {1990, 1991, 1992, 1993, 1994, 1995, 1998, 2016, 2023, 2024, 2025, 2026}),
    ]
    for label, drop_yrs in subsets:
        keep = [yr for yr in range(1990, 2027) if yr not in drop_yrs]
        sub = res.loc[keep]
        mb, m1, m2 = float(sub["err_B"].abs().mean()), float(sub["err_M1"].abs().mean()), float(sub["err_M2"].abs().mean())
        print(f"  {label:49s} | B={mb:.4f} M1={m1:.4f} M2={m2:.4f} | M2/M1={m2/m1:.4f} | M2<B={m2<mb}")

    abs_e2 = np.sort(ev["err_M2"].abs().to_numpy(dtype=float))
    q80 = float(abs_e2[int(math.ceil(38 * 0.80)) - 1])
    q90 = float(abs_e2[int(math.ceil(38 * 0.90)) - 1])
    q95 = float(abs_e2[int(math.ceil(38 * 0.95)) - 1])
    se27 = float(res.loc[2027, "se_M2"])
    t80 = float(stats.t.ppf(0.90, df=54))
    cov90 = float(((ev["actual"] >= ev["pi90_lo_M2"]) & (ev["actual"] <= ev["pi90_hi_M2"])).mean())
    cov95 = float(((ev["actual"] >= ev["pi95_lo_M2"]) & (ev["actual"] <= ev["pi95_hi_M2"])).mean())

    tr57 = df.loc[1970:2026]
    xz_tr = tr57[["X", "Z"]].to_numpy(dtype=float)
    mu_xz = xz_tr.mean(axis=0)
    inv_cov = np.linalg.inv(np.cov(xz_tr, rowvar=False, ddof=1))
    vec27 = np.array([float(df.loc[2027, "X"]), float(df.loc[2027, "Z"])]) - mu_xz
    mahal_27 = math.sqrt(float(vec27 @ inv_cov @ vec27))

    print("------------------------------------------------------------------------------")
    print("2027 PREDICTION INTERVALS & OUT-OF-DISTRIBUTION DIAGNOSTICS:")
    print(f"  2027 Inputs        : B={df.loc[2027,'B']:.6f} ppm, X={df.loc[2027,'X']:+.6f} C (train max={tr57['X'].max():+.6f} C), Z={df.loc[2027,'Z']:+.6f} ppm")
    print(f"  2027 Leverage/OOD  : hat_h={res.loc[2027,'lev_M2']:.4f} (3p/n={9/57:.4f}), Mahalanobis_D={mahal_27:.4f}, X_excess=+{df.loc[2027,'X']-tr57['X'].max():.6f} C")
    print(f"  Model 2 2027 Coefs : b0={res.loc[2027,'b2_0']:+.6f}, bX={res.loc[2027,'b2_X']:+.6f}, bZ={res.loc[2027,'b2_Z']:+.6f} (resid_SD={res.loc[2027,'resid_sd_M2']:.6f})")
    print(f"  Parametric Student-t PIs (df=54, SE_pred={se27:.6f}; 1990-2026 cov: 90%->{cov90*100:.1f}%, 95%->{cov95*100:.1f}%):")
    print(f"    80% PI: [{pred_2027_M2 - t80*se27:.4f}, {pred_2027_M2 + t80*se27:.4f}] | 90% PI: [{res.loc[2027,'pi90_lo_M2']:.4f}, {res.loc[2027,'pi90_hi_M2']:.4f}] | 95% PI: [{res.loc[2027,'pi95_lo_M2']:.4f}, {res.loc[2027,'pi95_hi_M2']:.4f}]")
    print(f"  Causal Conformal OOS Residual PIs (from 1990-2026 |e_t|, n=37):")
    print(f"    80% PI: [{pred_2027_M2 - q80:.4f}, {pred_2027_M2 + q80:.4f}] | 90% PI: [{pred_2027_M2 - q90:.4f}, {pred_2027_M2 + q90:.4f}] | 95% PI: [{pred_2027_M2 - q95:.4f}, {pred_2027_M2 + q95:.4f}]")
    print("==============================================================================")

if __name__ == "__main__":
    main()
