import hashlib
from decimal import Decimal, getcontext
getcontext().prec = 28
FROZEN_TRANSCRIPT = """1880 -.22 -.18 -.17 -.44 -.41 -.30 .00 .05 -.04
1881 -.19 -.07 -.09 -.38 -.24 -.19 .00 .09 .00
1882 -.17 -.36 -.11 -.34 -.68 -.23 -.01 -.07 -.01
1883 -.23 -.12 -.17 -.43 -.16 -.29 -.05 -.06 -.06
1884 -.34 -.31 -.29 -.59 -.48 -.44 -.11 -.15 -.15
1885 -.24 -.11 -.34 -.39 -.13 -.45 -.11 -.10 -.24
1886 -.28 -.25 -.32 -.41 -.22 -.44 -.15 -.29 -.20
1887 -.26 -.33 -.36 -.26 -.44 -.44 -.25 -.23 -.29
1888 .02 -.05 -.18 -.01 -.24 -.24 .06 .14 -.12
1889 -.34 -.29 -.11 -.62 -.55 -.18 -.06 -.04 -.04
1890 -.44 -.32 -.36 -.64 -.48 -.39 -.26 -.17 -.33
1891 -.31 -.04 -.23 -.53 -.02 -.26 -.11 -.06 -.20
1892 -.42 -.39 -.28 -.82 -.66 -.40 -.04 -.13 -.16
1893 -.19 -.32 -.31 -.33 -.61 -.47 -.04 -.04 -.16
1894 -.26 -.21 -.31 -.47 -.35 -.39 -.04 -.07 -.22
1895 -.17 -.14 -.23 -.13 -.23 -.30 -.21 -.06 -.15
1896 -.05 -.05 -.11 -.20 -.21 -.20 .11 .12 -.03
1897 -.18 -.21 -.11 -.26 -.29 -.16 -.11 -.13 -.06
1898 -.39 -.24 -.28 -.51 -.27 -.29 -.26 -.21 -.27
1899 .12 -.27 -.18 .35 -.48 -.21 -.10 -.06 -.14
1900 -.07 -.07 -.09 -.12 -.03 -.09 .00 -.10 -.07
1901 -.17 -.27 -.16 -.19 -.40 -.13 -.14 -.15 -.19
1902 -.37 -.42 -.29 -.46 -.60 -.34 -.26 -.24 -.23
1903 -.42 -.51 -.37 -.41 -.57 -.38 -.44 -.47 -.37
1904 -.17 -.33 -.47 -.09 -.35 -.49 -.25 -.31 -.45
1905 -.07 -.13 -.26 .09 -.17 -.29 -.20 -.07 -.22
1906 -.37 -.14 -.22 -.40 .03 -.23 -.34 -.33 -.20
1907 -.46 -.47 -.38 -.55 -.58 -.47 -.36 -.35 -.29
1908 -.51 -.49 -.42 -.63 -.55 -.45 -.40 -.43 -.39
1909 -.31 -.56 -.48 -.12 -.57 -.49 -.52 -.54 -.47
1910 -.56 -.67 -.43 -.61 -.81 -.44 -.52 -.52 -.42
1911 -.21 -.21 -.44 -.20 -.30 -.42 -.22 -.12 -.46
1912 -.39 -.43 -.37 -.52 -.57 -.47 -.26 -.29 -.25
1913 -.21 -.03 -.35 -.15 .10 -.43 -.25 -.16 -.26
1914 -.16 -.05 -.16 -.22 -.06 -.20 -.08 -.03 -.12
1915 -.13 -.21 -.14 -.03 -.24 -.14 -.22 -.18 -.14
1916 -.46 -.81 -.36 -.47 -1.13 -.42 -.48 -.52 -.31
1917 -.34 -.68 -.46 -.32 -1.07 -.58 -.36 -.29 -.36
1918 -.12 -.30 -.30 -.22 -.56 -.40 .01 -.02 -.20
1919 -.41 -.42 -.28 -.48 -.55 -.35 -.35 -.28 -.21
1920 -.26 -.47 -.27 -.45 -.72 -.30 -.09 -.21 -.24
1921 -.15 -.18 -.19 -.11 -.13 -.11 -.17 -.21 -.26
1922 -.14 -.20 -.29 -.12 -.16 -.27 -.18 -.25 -.30
1923 -.03 -.04 -.27 .16 .11 -.22 -.20 -.17 -.31
1924 -.20 -.43 -.27 .12 -.37 -.18 -.53 -.51 -.36
1925 .05 .06 -.22 .23 .23 -.14 -.12 -.08 -.30
1926 -.07 -.30 -.11 .16 -.30 .01 -.28 -.28 -.22
1927 -.05 -.33 -.22 .11 -.37 -.13 -.19 -.27 -.29
1928 -.10 -.16 -.20 .03 -.04 -.10 -.22 -.29 -.29
1929 -.12 -.55 -.36 -.03 -.66 -.33 -.19 -.42 -.38
1930 .17 -.06 -.16 .44 .08 -.01 -.07 -.17 -.29
1931 -.06 -.06 -.09 .26 .10 .05 -.36 -.20 -.21
1932 -.27 -.27 -.16 -.32 -.22 -.06 -.22 -.31 -.25
1933 -.31 -.45 -.29 -.24 -.55 -.25 -.38 -.36 -.32
1934 .03 -.03 -.13 .27 .17 .00 -.20 -.22 -.25
1935 -.26 -.17 -.20 -.31 -.17 -.09 -.19 -.16 -.30
1936 .01 -.01 -.15 .14 .14 -.04 -.12 -.18 -.26
1937 .08 -.08 -.03 .23 -.01 .12 -.08 -.14 -.17
1938 .07 -.13 .00 .30 -.13 .16 -.18 -.14 -.18
1939 .07 .42 -.02 .24 .77 .08 -.11 .09 -.13
1940 .16 .31 .12 .29 .35 .17 .05 .29 .09
1941 .22 .21 .18 .17 .19 .22 .28 .25 .16
1942 .09 .11 .06 .25 .25 .12 -.09 -.04 .01
1943 .20 .23 .09 .36 .37 .18 .03 .08 -.01
1944 .11 .04 .20 .20 .00 .27 .03 .09 .14
1945 .07 -.07 .09 .09 -.21 .11 .07 .08 .09
1946 -.05 -.31 -.07 .07 -.45 .03 -.18 -.15 -.17
1947 .02 -.13 -.03 .19 -.05 .08 -.15 -.22 -.13
1948 -.13 -.23 -.11 .03 -.39 -.02 -.28 -.08 -.20
1949 -.10 -.18 -.11 .05 -.14 -.03 -.25 -.22 -.20
1950 -.34 -.22 -.17 -.34 -.13 -.15 -.35 -.32 -.21
1951 -.01 .15 -.07 .08 .38 .04 -.09 -.06 -.18
1952 -.13 -.02 .01 -.21 .01 .06 -.05 -.04 -.04
1953 -.03 .05 .08 .09 .23 .24 -.12 -.12 -.08
1954 .08 -.18 -.13 .34 -.11 -.02 -.20 -.27 -.25
1955 -.25 -.28 -.14 -.34 -.28 -.09 -.19 -.29 -.20
1956 -.15 -.06 -.19 -.26 -.11 -.23 -.05 -.03 -.16
1957 .08 .15 .05 .12 .24 .04 .04 .06 .05
1958 .02 .01 .06 .03 .18 .15 .02 -.15 -.03
1959 -.08 .00 .03 .03 .10 .13 -.18 -.10 -.06
1960 -.11 .19 -.02 -.08 .40 .08 -.14 -.02 -.13
1961 .03 -.16 .06 .08 -.17 .09 -.01 -.16 .03
1962 .06 -.03 .03 .12 .10 .13 .00 -.15 -.06
1963 .15 -.03 .05 .43 .03 .14 -.12 -.08 -.03
1964 -.21 -.30 -.20 -.21 -.27 -.19 -.21 -.33 -.20
1965 -.06 -.08 -.11 .04 -.08 -.14 -.15 -.06 -.07
1966 -.01 -.02 -.06 .02 -.03 -.02 -.03 -.02 -.09
1967 -.05 -.05 -.02 .04 .02 .03 -.14 -.12 -.08
1968 -.05 -.14 -.08 -.21 -.33 -.07 .13 .05 -.09
1969 .12 .24 .05 .15 .31 -.03 .11 .19 .14
1970 .02 -.12 .03 .01 -.31 -.04 .02 .06 .09
1971 -.07 -.08 -.08 -.02 -.14 -.15 -.13 -.04 -.01
1972 .02 .18 .01 -.20 -.04 -.18 .25 .42 .20
1973 .04 -.07 .16 -.10 -.04 .09 .18 -.10 .23
1974 -.08 -.08 -.07 -.21 -.27 -.18 .05 .09 .03
1975 -.17 -.17 -.01 -.30 -.22 -.06 -.05 -.13 .02
1976 -.06 .11 -.10 -.32 -.26 -.21 .21 .47 .01
1977 .16 .03 .18 .27 .01 .12 .06 .04 .24
1978 .13 .08 .07 .16 .02 .02 .11 .13 .11
1979 .28 .47 .16 .24 .54 .08 .33 .41 .25
1980 .30 .21 .26 .20 .08 .17 .38 .34 .35
1981 .23 .41 .32 .35 .54 .37 .11 .28 .27
1982 .18 .43 .14 -.11 .38 .05 .47 .48 .23
1983 .30 .17 .31 .49 .11 .25 .12 .23 .39
1984 .06 -.04 .16 -.11 -.42 .03 .23 .34 .28
1985 .05 .14 .12 .02 .16 .00 .09 .12 .24
1986 .10 .13 .18 .03 .06 .13 .17 .21 .23
1987 .29 .46 .32 .10 .50 .24 .49 .43 .41
1988 .12 .29 .39 .05 .42 .37 .19 .15 .41
1989 .20 .37 .27 .11 .33 .26 .28 .40 .28
1990 .46 .40 .45 .45 .38 .52 .47 .43 .37
1991 .30 .32 .41 .32 .20 .41 .27 .43 .40
1992 .03 .22 .22 -.09 .21 .13 .14 .22 .31
1993 .03 .18 .23 -.21 .22 .19 .29 .15 .28
1994 .44 .39 .31 .50 .36 .37 .39 .42 .26
1995 .45 .26 .45 .57 .27 .58 .33 .25 .32
1996 .42 .37 .33 .35 .35 .26 .48 .39 .40
1997 .64 .59 .47 .59 .51 .52 .71 .68 .42
1998 .43 .55 .61 .49 .74 .71 .37 .35 .52
1999 .37 .41 .38 .53 .67 .48 .21 .14 .28
2000 .31 .28 .39 .20 .27 .50 .41 .29 .29
2001 .72 .56 .54 .97 .66 .64 .47 .46 .43
2002 .59 .45 .63 .79 .43 .72 .41 .48 .55
2003 .53 .75 .62 .66 .98 .75 .41 .52 .49
2004 .73 .51 .54 .98 .45 .66 .49 .58 .41
2005 .75 .68 .68 1.06 .83 .86 .44 .52 .51
2006 .74 .80 .64 .94 1.16 .82 .54 .43 .47
2007 .59 .50 .67 .82 .78 .85 .36 .22 .48
2008 .70 .54 .55 .97 .65 .68 .43 .43 .41
2009 .80 .68 .66 .84 .67 .73 .76 .69 .60
2010 .82 .46 .73 1.22 .52 .90 .42 .39 .55
2011 .60 .61 .61 .66 .88 .74 .53 .33 .48
2012 .78 .52 .65 .96 .44 .80 .61 .61 .49
2013 .84 .70 .68 1.13 .84 .80 .55 .56 .56
2014 .68 .79 .75 .82 1.10 .92 .54 .48 .58
2015 1.06 1.17 .90 1.36 1.53 1.17 .77 .81 .63
2016 .92 .86 1.01 1.11 1.04 1.30 .73 .69 .73
2017 .87 .93 .92 1.20 1.36 1.16 .54 .49 .67
2018 .83 .92 .85 .96 1.09 1.04 .71 .76 .67
2019 .99 1.12 .98 1.18 1.40 1.21 .81 .83 .75
2020 1.09 .80 1.01 1.56 1.18 1.34 .60 .42 .67
2021 .93 .88 .85 1.29 1.17 1.14 .56 .58 .56
2022 .73 .80 .89 1.09 1.06 1.15 .37 .53 .62
2023 1.40 1.35 1.17 1.96 1.85 1.49 .86 .87 .86
2024 1.29 1.26 1.28 1.88 1.69 1.65 .72 .83 .92
2025 1.21 1.05 1.19 1.67 1.40 1.47 .74 .69 .90
2026 1.08 1.23 1.30 1.16 1.13 1.17 1.24 1.44 1.39 1.54 1.72 1.38 1.57 1.58 1.37 1.29 1.44 1.53 1.66 1.78 1.91 2.36 .77 .89 1.03 .96 .97 .92 .98 1.23 1.02 1.19 1.10
"""
EXPECTED_BYTES = 6879
EXPECTED_SHA256 = "711c33fe06ee96420d1f0b0709df362f5331dbf84174fd0366a4830b769a8834"
def evaluate_table(hist_map, m26_map):
    regions = ("GLB", "NH", "SH")
    col_idx = {"GLB": (0, 1, 2), "NH": (3, 4, 5), "SH": (6, 7, 8)}
    years = sorted(hist_map.keys())
    sum11 = {r: sum(m26_map[r]) for r in regions}
    nov26 = {r: m26_map[r][10] for r in regions}
    max_jd = {r: max(hist_map[y][col_idx[r][2]] for y in years) for r in regions}
    thr_dec = {r: Decimal(12) * max_jd[r] - sum11[r] for r in regions}
    rows = []
    for y in years:
        entry = {"year": y}
        for r in regions:
            ni, di, _ = col_idx[r]
            delta = hist_map[y][di] - hist_map[y][ni]
            h_dec = nov26[r] + delta
            sum12 = sum11[r] + h_dec
            margin = sum12 - Decimal(12) * max_jd[r]
            entry[r] = {
                "delta": delta,
                "h_dec": h_dec,
                "sum12": sum12,
                "mean12": sum12 / Decimal(12),
                "margin": margin,
                "rec": margin > Decimal(0),
            }
        g_flag = int(entry["GLB"]["rec"])
        n_flag = int(entry["NH"]["rec"])
        s_flag = int(entry["SH"]["rec"])
        entry["code"] = f"G{g_flag}N{n_flag}S{s_flag}"
        rows.append(entry)
    return sum11, nov26, max_jd, thr_dec, rows
def run_verification():
    raw_bytes = FROZEN_TRANSCRIPT.encode("ascii")
    actual_len = len(raw_bytes)
    actual_sha = hashlib.sha256(raw_bytes).hexdigest()
    assert actual_len == EXPECTED_BYTES, f"Byte count mismatch: {actual_len}"
    assert actual_sha == EXPECTED_SHA256, f"SHA256 mismatch: {actual_sha}"
    print(f"TRANSCRIPT_CHECK bytes={actual_len} sha256={actual_sha} status=PASS")
    lines = FROZEN_TRANSCRIPT.strip().splitlines()
    hist = {}
    for line in lines[:-1]:
        parts = line.split()
        yr = int(parts[0])
        vals = [Decimal(x) for x in parts[1:]]
        assert len(vals) == 9
        hist[yr] = vals
    years = sorted(hist.keys())
    assert years == list(range(1880, 2026))
    p26 = lines[-1].split()
    assert int(p26[0]) == 2026 and len(p26) == 34
    v26 = [Decimal(x) for x in p26[1:]]
    m26 = {"GLB": v26[0:11], "NH": v26[11:22], "SH": v26[22:33]}
    regions = ("GLB", "NH", "SH")
    col_idx = {"GLB": (0, 1, 2), "NH": (3, 4, 5), "SH": (6, 7, 8)}
    sum11, nov26, max_jd, thr_dec, rows = evaluate_table(hist, m26)
    eps = Decimal("0.005")
    replay_bound = Decimal(26) * eps
    obs_bound = Decimal(24) * eps
    for r in regions:
        ji = col_idx[r][2]
        ranked = sorted(((hist[y][ji], y) for y in years), reverse=True)
        top_val = ranked[0][0]
        ties = [y for val, y in ranked if val == top_val]
        second_val, _ = ranked[1]
        gap_round = (top_val - eps) - (second_val + eps)
        assert gap_round > Decimal(0)
        top5_str = ",".join(f"{yr}:{val:.2f}" for val, yr in ranked[:5])
        print(
            f"THRESHOLD region={r} sum_jan_nov={sum11[r]:.2f} mean_jan_nov={sum11[r]/Decimal(11):.4f} "
            f"nov_2026={nov26[r]:.2f} hist_max_jd={top_val:.2f} max_years={ties} top5_jd={top5_str} "
            f"unique_pm0005_gap={gap_round:.3f} strict_dec_gt={thr_dec[r]:.2f} "
            f"grid001_dec_ge={thr_dec[r] + Decimal('0.01'):.2f} "
            f"req_delta_gt={thr_dec[r] - nov26[r]:.2f} "
            f"replay_guar_dec_gt={thr_dec[r] + replay_bound:.3f} "
            f"obs_guar_dec_gt={thr_dec[r] + obs_bound:.3f}"
        )
    hist_low = {}
    hist_high = {}
    for y in years:
        v = hist[y]
        low_row = []
        high_row = []
        for idx in range(9):
            if idx in (0, 3, 6):
                low_row.append(v[idx] + eps)
                high_row.append(v[idx] - eps)
            elif idx in (1, 4, 7):
                low_row.append(v[idx] - eps)
                high_row.append(v[idx] + eps)
            else:
                low_row.append(v[idx] + eps)
                high_row.append(v[idx] - eps if y == 2024 else v[idx] + eps)
        hist_low[y] = low_row
        hist_high[y] = high_row
    m26_low = {r: [x - eps for x in m26[r]] for r in regions}
    m26_high = {r: [x + eps for x in m26[r]] for r in regions}
    _, _, _, _, rows_low = evaluate_table(hist_low, m26_low)
    _, _, _, _, rows_high = evaluate_table(hist_high, m26_high)
    for i, row in enumerate(rows):
        for r in regions:
            assert rows_low[i][r]["margin"] == row[r]["margin"] - replay_bound
            assert rows_high[i][r]["margin"] == row[r]["margin"] + replay_bound
    print("SHARED_NOV2026_PERTURBATION_CHECK status=PASS replay_bound=0.130 obs_bound=0.120")
    windows = (
        ("ALL_1880_2025", 1880, 2025),
        ("POST1980_1980_2025", 1980, 2025),
        ("LAST30_1996_2025", 1996, 2025),
    )
    for wname, y0, y1 in windows:
        idx_list = [i for i, r in enumerate(rows) if y0 <= r["year"] <= y1]
        sub_rows = [rows[i] for i in idx_list]
        n_tot = len(idx_list)
        c_g1n1s1 = sum(1 for i in idx_list if rows[i]["code"] == "G1N1S1")
        c_g1n0s1 = sum(1 for i in idx_list if rows[i]["code"] == "G1N0S1")
        c_support = sum(1 for i in idx_list if rows[i]["code"] == "G1N1S0")
        c_no_glb = sum(1 for i in idx_list if not rows[i]["GLB"]["rec"])
        g_guar = sum(1 for i in idx_list if rows_low[i]["GLB"]["rec"])
        s_guar = sum(1 for i in idx_list if rows_low[i]["SH"]["rec"])
        n_min = sum(1 for i in idx_list if rows_low[i]["NH"]["rec"])
        n_max = sum(1 for i in idx_list if rows_high[i]["NH"]["rec"])
        n_guar_false = sum(1 for i in idx_list if not rows_high[i]["NH"]["rec"])
        verdict = "FALSIFIED_DISPLAY_AND_ROUNDING_GUARANTEED"
        assert g_guar == n_tot and s_guar == n_tot and c_support == 0 and c_no_glb == 0
        print(
            f"WINDOW name={wname} total={n_tot} G1N1S1={c_g1n1s1} G1N0S1={c_g1n0s1} "
            f"G1N1S0_support={c_support} G0_vacuous={c_no_glb} "
            f"GLB_guar_true={g_guar} SH_guar_true={s_guar} "
            f"NH_true_range={n_min}..{n_max} NH_guar_false={n_guar_false} verdict={verdict}"
        )
        for r in regions:
            near = sorted(sub_rows, key=lambda x: (abs(x[r]["margin"]), x["year"]))[:5]
            desc = ",".join(
                f"{x['year']}(dec={x[r]['h_dec']:.2f},m={x[r]['margin']:+.2f},rec={int(x[r]['rec'])})"
                for x in near
            )
            print(f"CLOSEST_FLIP window={wname} region={r} top5={desc}")
    double_ce = [x for x in rows if x["code"] == "G1N0S1"]
    double_ranked = sorted(
        double_ce,
        key=lambda x: (min(x["GLB"]["margin"], -x["NH"]["margin"], x["SH"]["margin"]), -x["year"]),
        reverse=True,
    )
    top_dce = ",".join(
        f"{x['year']}(mG={x['GLB']['margin']:+.2f},mN={x['NH']['margin']:+.2f},mS={x['SH']['margin']:+.2f})"
        for x in double_ranked
    )
    print(f"DOUBLE_CE_ALL count={len(double_ce)} items={top_dce}")
    print("FORECAST_GLB_UNCONDITIONAL rule=Dec_GLB_2026_gt_0.96 tier=ROUNDING_GUARANTEED_IN_HISTORICAL_ENVELOPE")
    print("FORECAST_CONDITIONAL_H0 status=REFUTED_IN_SAMPLE_146_OF_146 out_of_sample_vacuous_if=Dec_GLB_2026_le_0.96")
    print("FORECAST_CONDITIONAL_SH_GIVEN_GLB rule=If_Dec_GLB_2026_gt_0.96_then_Dec_SH_2026_gt_-0.02 tier=ROUNDING_GUARANTEED")
    print("FORECAST_CONDITIONAL_NH_GIVEN_GLB rule=Dec_NH_2026_gt_1.93 tier=DISPLAY_VALUE_ONLY_NON_DETERMINISTIC")
    print("SCENARIO_TABLE_BEGIN")
    for i, x in enumerate(rows):
        g = x["GLB"]
        n = x["NH"]
        s = x["SH"]
        r_tag = "ROBUST" if (rows_low[i]["NH"]["rec"] == rows_high[i]["NH"]["rec"]) else "NH_AMB"
        print(
            f"{x['year']} {x['code']} {r_tag} "
            f"dG={g['delta']:+.2f} decG={g['h_dec']:.2f} meanG={g['mean12']:.4f} mG={g['margin']:+.2f} "
            f"dN={n['delta']:+.2f} decN={n['h_dec']:.2f} meanN={n['mean12']:.4f} mN={n['margin']:+.2f} "
            f"dS={s['delta']:+.2f} decS={s['h_dec']:.2f} meanS={s['mean12']:.4f} mS={s['margin']:+.2f}"
        )
    print("SCENARIO_TABLE_END")
if __name__ == "__main__":
    run_verification()
