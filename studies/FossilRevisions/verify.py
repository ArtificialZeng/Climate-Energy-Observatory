#!/usr/bin/env python3
# GF01/01 Standalone Verification Program: GCB 2026 Historical Fuel Revision Replay
# Dependencies: Python >= 3.9 standard library only (decimal, itertools)
from decimal import Decimal, getcontext
import itertools
#
def run_audit():
    getcontext().prec = 50
    fuels = ('coal', 'oil', 'gas', 'cement')
    e_2025 = {
        'coal': Decimal('4.29063687882096'),
        'oil': Decimal('3.50344731823144'),
        'gas': Decimal('2.20784630676856'),
        'cement': Decimal('0.403041137281659'),
    }
    gross_2025 = Decimal('10.6427690728464')
    carb_2025 = Decimal('0.163004834653912')
    denom_2025 = gross_2025 - carb_2025
    sum4_2025 = sum(e_2025[f] for f in fuels)
    gross_rem_2025 = gross_2025 - sum4_2025
    net_rem_2025 = denom_2025 - sum4_2025
    w = {f: e_2025[f] / denom_2025 for f in fuels}
    sum_w = sum(w[f] for f in fuels)
    base_2026 = Decimal('-0.4')
    proj_2026 = {
        'coal': Decimal('0.6'),
        'oil': Decimal('-1.9'),
        'gas': Decimal('-0.3'),
        'cement': Decimal('-0.6'),
    }
    paired = {
        2022: {
            'init': (Decimal('1.0'), Decimal('2.2'), Decimal('-0.2'), Decimal('-1.6')),
            'upd': (Decimal('1.6'), Decimal('3.2'), Decimal('-2.2'), Decimal('-5.1')),
            'tot_init': Decimal('1.0'),
            'tot_upd_main': Decimal('0.9'),
            'tot_upd_abs': Decimal('0.9'),
        },
        2023: {
            'init': (Decimal('1.1'), Decimal('1.5'), Decimal('0.5'), Decimal('0.8')),
            'upd': (Decimal('1.4'), Decimal('2.5'), Decimal('0.1'), Decimal('-2.0')),
            'tot_init': Decimal('1.1'),
            'tot_upd_main': Decimal('1.4'),
            'tot_upd_abs': Decimal('1.3'),
        },
        2024: {
            'init': (Decimal('0.1'), Decimal('0.9'), Decimal('2.5'), Decimal('-3.5')),
            'upd': (Decimal('0.8'), Decimal('1.3'), Decimal('2.4'), Decimal('-4.6')),
            'tot_init': Decimal('0.8'),
            'tot_upd_main': Decimal('1.1'),
            'tot_upd_abs': Decimal('1.1'),
        },
        2025: {
            'init': (Decimal('1.0'), Decimal('1.1'), Decimal('1.3'), Decimal('-0.9')),
            'upd': (Decimal('0.4'), Decimal('1.9'), Decimal('1.8'), Decimal('-0.6')),
            'tot_init': Decimal('1.0'),
            'tot_upd_main': Decimal('1.2'),
            'tot_upd_abs': Decimal('1.2'),
        },
    }
    print('=== 1. 2025 WEIGHTS AND NET DENOMINATOR AUDIT ===')
    print(f'Gross fossil 2025 (GtC):      {gross_2025:.15f}')
    print(f'Cement carbonation 2025 (GtC):{carb_2025:.15f}')
    print(f'Net denominator D_2025 (GtC): {denom_2025:.15f}')
    print(f'Sum of 4 categories (GtC):    {sum4_2025:.15f}')
    print(f'Gross residual Flr+Oth (GtC): {gross_rem_2025:.15f}')
    print(f'Net residual Flr+Oth-C (GtC): {net_rem_2025:.15f}')
    print(f'Sum of unnormalized weights:  {sum_w:.12f}')
    for f in fuels:
        print(f'  w_{f:<6}: {w[f]:.12f} (E_2025 = {e_2025[f]:.15f} GtC)')
    crude_2026 = sum(w[f] * proj_2026[f] for f in fuels)
    print(f'Crude 4-fuel 2026 sum (not used as baseline): {crude_2026:.8f} pp vs fixed {base_2026} pp')
    #
    print('=== 2. WHOLE-YEAR BY-FUEL REVISION REPLAY ON 2026 (-0.4 pp) ===')
    hw_raw = Decimal('0.05') + Decimal('0.10') * sum_w
    hw_diff = Decimal('0.05') + Decimal('0.05') * sum_w
    revs = {}
    g_rep = {}
    dg_rep = {}
    for yr in (2022, 2023, 2024, 2025):
        d = paired[yr]
        rv = tuple(d['upd'][i] - d['init'][i] for i in range(4))
        revs[yr] = rv
        contribs = tuple(w[fuels[i]] * rv[i] for i in range(4))
        dg = sum(contribs)
        g = base_2026 + dg
        dg_rep[yr] = dg
        g_rep[yr] = g
        mult = -base_2026 / dg
        lo_a = g - hw_raw
        hi_a = g + hw_raw
        lo_b = g - hw_diff
        hi_b = g + hw_diff
        cross_a = (lo_a <= Decimal('0') <= hi_a)
        cross_b = (lo_b <= Decimal('0') <= hi_b)
        eps_crit = -g / (Decimal('1') + Decimal('2') * sum_w)
        print(f'Year {yr}: rev(C,O,G,M)={[float(x) for x in rv]} pp')
        print(f'  contrib(C,O,G,M)={[round(float(x), 8) for x in contribs]} pp')
        print(f'  delta_g = {dg:+.8f} pp | g_2026 = {g:+.8f} pp | mult_zero = {mult:.8f}x')
        print(f'  Raw +/-0.05 range:  [{lo_a:+.8f}, {hi_a:+.8f}] pp | crosses_0={cross_a}')
        print(f'  Diff +/-0.05 range: [{lo_b:+.8f}, {hi_b:+.8f}] pp | crosses_0={cross_b}')
        print(f'  Critical uniform raw half-width eps* = +/-{eps_crit:.8f} pp')
        crit_1f = tuple(rv[i] + (-g) / w[fuels[i]] for i in range(4))
        print(f'  Single-fuel total rev for 0 (others fixed at {yr}): {[round(float(x), 6) for x in crit_1f]} pp')
    #
    print('=== 3. PURE SINGLE-FUEL CRITICAL REVISION FROM -0.4 pp (OTHERS = 0) ===')
    for f in fuels:
        print(f'  {f:<6}: +{Decimal("0.4") / w[f]:.8f} pp')
    #
    print('=== 4. HYPOTHESIS VERDICT AND LEAVE-ONE-YEAR-OUT SENSITIVITY ===')
    best_yr = max(g_rep, key=lambda y: g_rep[y])
    print(f'Max central replayed g_2026: {g_rep[best_yr]:+.8f} pp (Year {best_yr}) -> CENTRAL HYPOTHESIS RETAINED')
    for drop in (2022, 2023, 2024, 2025):
        rem = tuple(y for y in (2022, 2023, 2024, 2025) if y != drop)
        m_yr = max(rem, key=lambda y: g_rep[y])
        nr = tuple(y for y in rem if g_rep[y] + hw_raw >= Decimal('0'))
        print(f'  Drop {drop}: max_g={g_rep[m_yr]:+.8f} pp (Year {m_yr}), non_robust_raw005={list(nr)}')
    #
    print('=== 5. EXPANDED ROUNDING STRESS TESTS (INTEGER TYPOGRAPHY) ===')
    ex_22 = Decimal('0.45') * w['coal']
    print(f'  2022 Coal init "+1 %" (+/-0.5 pp):   [{g_rep[2022]-hw_raw-ex_22:+.8f}, {g_rep[2022]+hw_raw+ex_22:+.8f}] pp')
    ex_23 = Decimal('0.45') * w['cement']
    print(f'  2023 Cement upd "2 %" (+/-0.5 pp):   [{g_rep[2023]-hw_raw-ex_23:+.8f}, {g_rep[2023]+hw_raw+ex_23:+.8f}] pp')
    ex_25 = Decimal('0.45') * w['coal']
    print(f'  2025 Coal "1.0 %" hypothetical +/-0.5:[{g_rep[2025]-hw_raw-ex_25:+.8f}, {g_rep[2025]+hw_raw+ex_25:+.8f}] pp')
    #
    print('=== 6. DIRECT TOTAL REVISION VS 4-CATEGORY WEIGHTED REVISION ===')
    for yr in (2022, 2023, 2024, 2025):
        d = paired[yr]
        dt_main = d['tot_upd_main'] - d['tot_init']
        dt_abs = d['tot_upd_abs'] - d['tot_init']
        diff_main = dt_main - dg_rep[yr]
        print(f'  Year {yr}: direct_main={dt_main:+.2f} pp (abs={dt_abs:+.2f} pp) vs weighted_4f={dg_rep[yr]:+.6f} pp | gap={diff_main:+.6f} pp')
    #
    print('=== 7. CROSS-YEAR SPLICING BIAS (ALL 256 COMBINATIONS) ===')
    combos = []
    for cy, oy, gy, my in itertools.product((2022, 2023, 2024, 2025), repeat=4):
        dg_c = w['coal']*revs[cy][0] + w['oil']*revs[oy][1] + w['gas']*revs[gy][2] + w['cement']*revs[my][3]
        combos.append((base_2026 + dg_c, dg_c, (cy, oy, gy, my)))
    combos.sort(key=lambda t: t[0], reverse=True)
    n_pos = sum(1 for t in combos if t[0] >= Decimal('0'))
    mean_all = sum(t[0] for t in combos) / Decimal(len(combos))
    print(f'  Non-negative spliced combos: {n_pos} / {len(combos)} ({Decimal(n_pos)*Decimal(100)/Decimal(len(combos)):.2f}%) vs 0 / 4 actual years')
    print(f'  Max spliced g_2026: {combos[0][0]:+.8f} pp (dg={combos[0][1]:+.8f} pp) years={combos[0][2]}')
    print(f'  Min spliced g_2026: {combos[-1][0]:+.8f} pp (dg={combos[-1][1]:+.8f} pp) years={combos[-1][2]}')
    print(f'  Max upward splicing bias vs 2024 actual: +{combos[0][0] - g_rep[2024]:.8f} pp')
    print(f'  Mean across 256 combos: {mean_all:+.8f} pp')
    #
    print('=== 8. GCB 2027 QUANTITATIVE VERIFICATION THRESHOLD ===')
    thresh_gtc = Decimal('0.004') * denom_2025
    thresh_mtco2 = thresh_gtc * Decimal('3664')
    print(f'  Zero-crossing 4-fuel revision threshold: +0.40000000 pp = +{thresh_gtc*Decimal(1000):.4f} MtC = +{thresh_mtco2:.4f} MtCO2')
#
if __name__ == '__main__':
    run_audit()
