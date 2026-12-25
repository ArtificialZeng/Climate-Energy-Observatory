#!/usr/bin/env python3
"""Self-contained offline bilingual HTML generator for ScopeLens (English default, Chinese toggle)."""

from __future__ import annotations

import json
from pathlib import Path


def build_html_document(
    tables: dict[str, list[dict[str, str]]],
    raw_csv_texts: dict[str, str],
) -> str:
    payload = {
        "annual": tables["annual"],
        "windows": tables["windows"],
        "revisions": tables["revisions"],
        "sources": tables["sources"],
        "csv_files": raw_csv_texts,
    }
    json_blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ScopeLens — Big Tech Scope 2 Direction &amp; Falsification Audit (2022–2025)</title>
<style>
  :root {
    --bg: #f6f7f9;
    --surface: #ffffff;
    --surface-alt: #f0f3f7;
    --ink: #111827;
    --ink-muted: #4b5563;
    --ink-subtle: #6b7280;
    --border: #d8dee6;
    --border-strong: #9ca3af;
    --accent: #0f4c81;
    --accent-soft: #e6f0f9;
    --same-bg: #e7f6f2;
    --same-ink: #0b5d4b;
    --same-border: #86d3c1;
    --opp-bg: #fff1ed;
    --opp-ink: #9a2c13;
    --opp-border: #f2a38e;
    --unk-bg: #f3f4f6;
    --unk-ink: #374151;
    --unk-border: #9ca3af;
    --warn-bg: #fef7e6;
    --warn-ink: #854d0e;
    --warn-border: #eab308;
    --lbm-color: #1d4ed8;
    --mbm-color: #b45309;
    --pre-color: #7c3aed;
    --ey-color: #0d9488;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    line-height: 1.5;
    font-size: 14px;
  }
  .container {
    max-width: 1320px;
    margin: 0 auto;
    padding: 18px 20px 48px;
  }
  .topbar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-start;
    gap: 14px;
    padding-bottom: 14px;
    border-bottom: 2px solid var(--ink);
    margin-bottom: 14px;
  }
  .eyebrow {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 4px;
  }
  h1 {
    font-size: 23px;
    line-height: 1.24;
    margin: 0 0 6px;
    font-weight: 800;
    letter-spacing: -0.01em;
  }
  .subtitle {
    margin: 0;
    color: var(--ink-muted);
    max-width: 920px;
    font-size: 13.5px;
  }
  .top-actions {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }
  button {
    cursor: pointer;
    font-family: inherit;
    font-size: 12.5px;
    border-radius: 6px;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--ink);
    padding: 6px 11px;
    font-weight: 600;
    transition: background 0.12s, border-color 0.12s;
  }
  button:hover {
    background: var(--surface-alt);
  }
  button.active, button.primary-btn {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }
  .controls-bar {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 12px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    box-shadow: var(--shadow);
  }
  .control-group {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .control-label {
    font-size: 12px;
    font-weight: 700;
    color: var(--ink-muted);
    margin-right: 4px;
  }
  .win-btn.full-win {
    border-width: 1.5px;
  }
  .verdict-strip {
    display: grid;
    grid-template-columns: repeat(5, minmax(170px, 1fr));
    gap: 10px;
    margin-bottom: 14px;
  }
  @media (max-width: 1024px) {
    .verdict-strip { grid-template-columns: repeat(2, 1fr); }
  }
  .kpi-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px 12px;
    box-shadow: var(--shadow);
  }
  .kpi-box.alert {
    background: var(--opp-bg);
    border-color: var(--opp-border);
  }
  .kpi-title {
    font-size: 11.5px;
    color: var(--ink-muted);
    font-weight: 600;
    margin-bottom: 3px;
  }
  .kpi-val {
    font-size: 19px;
    font-weight: 800;
    color: var(--ink);
  }
  .kpi-box.alert .kpi-val { color: var(--opp-ink); }
  .kpi-sub {
    font-size: 11.5px;
    color: var(--ink-subtle);
    margin-top: 2px;
  }
  .cards-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(260px, 1fr));
    gap: 12px;
    margin-bottom: 18px;
  }
  @media (max-width: 1140px) {
    .cards-grid { grid-template-columns: repeat(2, 1fr); }
  }
  @media (max-width: 680px) {
    .cards-grid { grid-template-columns: 1fr; }
  }
  .company-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: 9px;
    padding: 13px 14px;
    box-shadow: var(--shadow);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .company-card.status-same { border-top: 4px solid var(--same-ink); }
  .company-card.status-opp { border-top: 4px solid var(--opp-ink); background: #fffdfb; }
  .company-card.status-unk { border-top: 4px dashed var(--unk-border); }
  .card-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
    margin-bottom: 8px;
  }
  .company-name {
    font-size: 15.5px;
    font-weight: 800;
    margin: 0;
  }
  .meta-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-top: 4px;
  }
  .tag {
    font-size: 10.5px;
    padding: 1.5px 6px;
    border-radius: 4px;
    background: var(--surface-alt);
    color: var(--ink-muted);
    font-weight: 600;
    border: 1px solid var(--border);
  }
  .tag.fy-tag { background: #eef2ff; color: #3730a3; border-color: #c7d2fe; }
  .tag.warn-tag { background: var(--warn-bg); color: var(--warn-ink); border-color: var(--warn-border); }
  .status-pill {
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 999px;
    white-space: nowrap;
  }
  .pill-same { background: var(--same-bg); color: var(--same-ink); border: 1px solid var(--same-border); }
  .pill-opp { background: var(--opp-bg); color: var(--opp-ink); border: 1px solid var(--opp-border); }
  .pill-unk { background: var(--unk-bg); color: var(--unk-ink); border: 1px dashed var(--unk-border); }
  .metric-block {
    border-top: 1px solid var(--border);
    padding-top: 8px;
    margin-top: 8px;
  }
  .metric-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    display: flex;
    justify-content: space-between;
  }
  .metric-label.mbm { color: var(--mbm-color); }
  .metric-label.lbm { color: var(--lbm-color); }
  .metric-nums {
    font-size: 13px;
    font-weight: 700;
    margin-top: 2px;
    font-variant-numeric: tabular-nums;
  }
  .metric-delta {
    font-size: 12px;
    color: var(--ink-muted);
    font-variant-numeric: tabular-nums;
  }
  .dir-up { color: #b91c1c; font-weight: 700; }
  .dir-down { color: #047857; font-weight: 700; }
  .dir-unk { color: #6b7280; font-style: italic; }
  .card-foot {
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px dashed var(--border);
    font-size: 11.2px;
    color: var(--ink-subtle);
  }
  .section-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 16px 18px;
    margin-bottom: 18px;
    box-shadow: var(--shadow);
  }
  .section-box h2 {
    margin: 0 0 6px;
    font-size: 17px;
    font-weight: 800;
  }
  .section-lead {
    margin: 0 0 12px;
    color: var(--ink-muted);
    font-size: 13px;
  }
  .counter-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }
  @media (max-width: 980px) {
    .counter-grid { grid-template-columns: 1fr; }
  }
  .counter-card {
    border: 1px solid var(--border);
    border-left: 4px solid var(--opp-ink);
    border-radius: 7px;
    padding: 11px 13px;
    background: #fffaf8;
  }
  .counter-card.cat2 { border-left-color: var(--lbm-color); background: #f8faff; }
  .counter-card.cat3 { border-left-color: var(--pre-color); background: #fbf9ff; }
  .counter-cat {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--ink-muted);
    margin-bottom: 4px;
  }
  .counter-title {
    font-size: 14px;
    font-weight: 800;
    margin: 0 0 6px;
  }
  .counter-body {
    font-size: 12.5px;
    color: var(--ink);
    margin: 0;
  }
  .meta-reconstruct {
    margin-top: 12px;
    background: var(--surface-alt);
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 12px 14px;
  }
  .charts-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 14px;
  }
  @media (max-width: 980px) {
    .charts-grid { grid-template-columns: 1fr; }
  }
  .chart-panel {
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px 14px;
    background: #fff;
  }
  .chart-title-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
    margin-bottom: 6px;
  }
  .chart-title {
    font-size: 14.5px;
    font-weight: 800;
    margin: 0;
  }
  .chart-unit-note {
    font-size: 11px;
    color: var(--ink-subtle);
    font-weight: 600;
  }
  .svg-wrap {
    width: 100%;
    overflow-x: auto;
  }
  .elec-strip {
    margin-top: 6px;
    font-size: 11.5px;
    color: var(--ink-muted);
    background: var(--surface-alt);
    padding: 5px 8px;
    border-radius: 5px;
    font-variant-numeric: tabular-nums;
  }
  .legend-row {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    font-size: 12px;
    margin-bottom: 10px;
    color: var(--ink-muted);
    font-weight: 600;
  }
  .leg-swatch {
    display: inline-block;
    width: 14px;
    height: 3px;
    vertical-align: middle;
    margin-right: 5px;
  }
  .tabs-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 10px;
    align-items: center;
    justify-content: space-between;
  }
  .table-wrap {
    overflow-x: auto;
    border: 1px solid var(--border);
    border-radius: 7px;
    max-height: 480px;
    overflow-y: auto;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
    font-variant-numeric: tabular-nums;
  }
  th, td {
    padding: 7px 9px;
    border-bottom: 1px solid var(--border);
    text-align: left;
    vertical-align: top;
  }
  th {
    position: sticky;
    top: 0;
    background: var(--surface-alt);
    font-weight: 700;
    z-index: 1;
    white-space: nowrap;
  }
  td.num, th.num { text-align: right; white-space: nowrap; }
  tr:hover td { background: #f9fafb; }
  .blank-cell {
    color: #9ca3af;
    font-style: italic;
    font-size: 11px;
  }
  .guardrails {
    background: #f8fafc;
    border: 1px solid var(--border-strong);
    border-left: 4px solid var(--accent);
    border-radius: 8px;
    padding: 13px 16px;
    font-size: 12.5px;
    color: var(--ink-muted);
  }
  .guardrails ul {
    margin: 6px 0 0;
    padding-left: 18px;
  }
  .guardrails li { margin-bottom: 4px; }
</style>
</head>
<body>
<div class="container">
  <header class="topbar">
    <div>
      <div class="eyebrow" id="ui-eyebrow">SCOPELENS · OFFLINE FALSIFIABLE CORPORATE SCOPE 2 AUDIT (2022–2025)</div>
      <h1 id="ui-title">All 4 Tech Giants' Market-Based Scope 2 Rose from 2022 to 2025—Yet Only 1 Rose Every Year</h1>
      <p class="subtitle" id="ui-subtitle">
        Corporate-wide operational-control audit of Alphabet (CY), Microsoft (FY Jul–Jun), Meta (CY), and Amazon (CY). No cross-company summing, no dual-axis distortion, no AI attribution, and strict separation of time-window shifts, method switches, and edition restatements.
      </p>
    </div>
    <div class="top-actions">
      <button id="btn-lang" class="primary-btn" onclick="toggleLang()">中文 / EN</button>
    </div>
  </header>

  <section class="controls-bar" aria-label="Interactive Controls">
    <div class="control-group">
      <span class="control-label" id="lbl-window">Start → End Window (6 Combinations):</span>
      <div id="window-buttons" class="control-group"></div>
    </div>
    <div class="control-group">
      <span class="control-label" id="lbl-unit">Primary Display Unit:</span>
      <button id="unit-dual" class="active" onclick="setUnit('dual')">tCO2e + MMT</button>
      <button id="unit-t" onclick="setUnit('tco2e')">tCO2e</button>
      <button id="unit-mmt" onclick="setUnit('mmt')">MMT CO2e</button>
    </div>
  </section>

  <section class="verdict-strip" id="verdict-strip"></section>

  <section class="cards-grid" id="company-cards"></section>

  <section class="section-box">
    <h2 id="sec-counter-title">Counterexamples First: Three Mechanisms That Flip the Headline</h2>
    <p class="section-lead" id="sec-counter-lead">
      While 2022→2025 market-based endpoints rose 4/4, "sustained/continuous increase" is falsified (only 1/4 rose monotonically). Changing the time window, switching accounting methods on the same window, or updating to a restated edition flips directional claims.
    </p>
    <div class="counter-grid" id="counter-grid"></div>
    <div class="meta-reconstruct" id="meta-reconstruct"></div>
  </section>

  <section class="section-box">
    <h2 id="sec-chart-title">Single-Axis Corporate Trajectories (2022–2025, No Dual Axes, No Cross-Company Sum)</h2>
    <p class="section-lead" id="sec-chart-lead">
      Each panel plots Location-Based and Market-Based Scope 2 on the same vertical tonnage scale (0 to company peak). Shaded band marks the selected start→end window. Meta includes a single-axis tonnage zoom inset for its &lt;11,000 tCO2e residual market-based series; Amazon leaves undisclosed LBM years blank rather than zero.
    </p>
    <div class="legend-row" id="chart-legend"></div>
    <div class="charts-grid" id="charts-grid"></div>
  </section>

  <section class="section-box">
    <div class="tabs-bar">
      <div class="control-group">
        <span class="control-label" id="lbl-tables">Offline Verified Tables:</span>
        <button id="tab-annual" class="active" onclick="setTab('annual')">annual.csv (21)</button>
        <button id="tab-windows" onclick="setTab('windows')">windows.csv (28)</button>
        <button id="tab-revisions" onclick="setTab('revisions')">revisions.csv (8)</button>
        <button id="tab-sources" onclick="setTab('sources')">sources.csv (18)</button>
      </div>
      <div class="control-group" id="download-buttons">
        <button onclick="downloadCsv('annual.csv')">&#8681; annual.csv</button>
        <button onclick="downloadCsv('windows.csv')">&#8681; windows.csv</button>
        <button onclick="downloadCsv('revisions.csv')">&#8681; revisions.csv</button>
        <button onclick="downloadCsv('sources.csv')">&#8681; sources.csv</button>
      </div>
    </div>
    <div class="table-wrap" id="table-container"></div>
  </section>

  <section class="guardrails" id="guardrails-box"></section>
</div>

<script id="scopelens-data" type="application/json">__JSON_BLOB__</script>
<script>
const DATA = JSON.parse(document.getElementById('scopelens-data').textContent);

let state = {
  lang: 'en',
  windowKey: '2022-2025',
  unitMode: 'dual',
  activeTab: 'annual'
};

const WINDOW_LIST = [
  { key: '2022-2025', y0: 2022, y1: 2025, full: true, en: '2022 → 2025 (Full Span)', zh: '2022 → 2025（完整首尾）' },
  { key: '2022-2024', y0: 2022, y1: 2024, full: false, en: '2022 → 2024 (2-Yr)', zh: '2022 → 2024（前两年）' },
  { key: '2023-2025', y0: 2023, y1: 2025, full: false, en: '2023 → 2025 (2-Yr)', zh: '2023 → 2025（后两年）' },
  { key: '2022-2023', y0: 2022, y1: 2023, full: false, en: '2022 → 2023 (1-Yr)', zh: '2022 → 2023（相邻年）' },
  { key: '2023-2024', y0: 2023, y1: 2024, full: false, en: '2023 → 2024 (1-Yr)', zh: '2023 → 2024（相邻年）' },
  { key: '2024-2025', y0: 2024, y1: 2025, full: false, en: '2024 → 2025 (1-Yr)', zh: '2024 → 2025（相邻年）' }
];

const PRIMARY_SERIES = [
  'ALPHABET_2026_ENV_REPORT',
  'MICROSOFT_2026_FACT_SHEET',
  'META_2026_SUST_REPORT',
  'AMAZON_2025_SUST_REPORT'
];

const I18N = {
  en: {
    eyebrow: 'SCOPELENS · OFFLINE FALSIFIABLE CORPORATE SCOPE 2 AUDIT (2022–2025)',
    title: "All 4 Tech Giants' Market-Based Scope 2 Rose from 2022 to 2025—Yet Only 1 Rose Every Year",
    subtitle: 'Corporate-wide operational-control audit of Alphabet (CY), Microsoft (FY Jul–Jun), Meta (CY), and Amazon (CY). No cross-company summing, no dual-axis distortion, no AI attribution, and strict separation of time-window shifts, method switches, and edition restatements.',
    lblWindow: 'Start → End Window (All 6 Combinations):',
    lblUnit: 'Display Unit:',
    lblTables: 'Offline Verified Tables:',
    secCounterTitle: 'Counterexamples First: Three Mechanisms That Flip the Headline',
    secCounterLead: 'While 2022→2025 market-based endpoints rose 4/4, "sustained/continuous increase" is falsified (only 1/4 rose monotonically, and 0/4 before Meta\'s 2026 error-correction restatement). Switching the window, method, or edition reverses headlines:',
    secChartTitle: 'Single-Axis Corporate Trajectories (2022–2025 · No Dual Axes · No Cross-Company Sum)',
    secChartLead: 'Each panel plots Location-Based and Market-Based Scope 2 on one shared tonnage scale (0 to company max). Shaded region highlights the active window. Meta pairs its unified-scale chart with a single-axis tonnage zoom inset (<12,000 tCO2e); Amazon leaves undisclosed LBM years blank.',
    pillSame: 'SAME DIRECTION',
    pillOpp: 'OPPOSITE DIRECTION',
    pillUnk: 'UNKNOWN (MISSING LBM)',
    mbmLabel: 'Market-Based Scope 2',
    lbmLabel: 'Location-Based Scope 2',
    dirUp: '▲ UP',
    dirDown: '▼ DOWN',
    dirRound: '≈ ROUNDING BAND',
    dirMissing: '— UNDISCLOSED (BLANK)',
    guardTitle: 'Methodological & Editorial Guardrails (Strict Interpretive Boundaries)',
    guardItems: [
      'Scope 2 breadth: Under the GHG Protocol, Scope 2 covers indirect emissions from purchased electricity, steam, heat, and cooling (e.g., Microsoft explicitly includes chilled water and steam)—it is not synonymous with electricity use alone.',
      'Accounting spread ≠ physical reduction: The numerical gap between Location-Based and Market-Based Scope 2 reflects grid-average emission factors versus contractual instruments (PPAs, EACs, residual mix) and must never be described as physical smokestack reductions.',
      'Calendar & policy alignment: Alphabet, Meta, and Amazon report calendar years (Jan 1–Dec 31); Microsoft reports fiscal years (Jul 1–Jun 30) and discontinued short-term unbundled spot EACs starting FY25 (Feb 2025) without recalculating FY22–FY24.',
      'Missing ≠ zero & no splicing: Amazon\'s 2025 Report/Accessible Tables report 2022–2025 market-based Scope 2 (3.06, 2.76, 2.80, 3.74 MMT) without corporate LBM or MWh; standalone EY reviews cover only 2023 (15.67 LBM / 2.79 MBM Mmt, pre-restatement) and 2024 (17.76 / 2.80 Mmt) and are never spliced into the restated series.',
      'Strict non-inference: These corporate totals do not isolate AI or data-center-only emissions, and provide no basis to allege concealment, fraud, greenwashing, physical grid impact, or climate-pledge fulfillment/breach.'
    ]
  },
  zh: {
    eyebrow: 'SCOPELENS · 四大科技企业范围二双口径可证伪离线核查（2022–2025）',
    title: '四家科技巨头 2022 至 2025 市场法范围二首尾全部上升，但“持续上升”被证伪（仅重述后 Meta 逐年单调上升）',
    subtitle: '严格基于本地离线材料的全公司运营控制权核查：Alphabet（自然年 CY）、Microsoft（7 月至次年 6 月财年 FY）、Meta（自然年 CY）、Amazon（自然年 CY）。不跨公司加总、不用双轴、不归因 AI，严格区分换时间窗口、换核算方法与换重述版本。',
    lblWindow: '切换起止年组合（全部 6 个窗口）：',
    lblUnit: '主显示单位：',
    lblTables: '离线核查数据表：',
    secCounterTitle: '反例优先：最能改写新闻标题的三类变化机制',
    secCounterLead: '尽管 2022→2025 市场法首尾 4/4 上升，但 3/4 家在中间年份出现市场法绝对下降（Meta 在 2026 差错重述前也曾于 2023→2024 下降），“持续上升”不成立。换时间窗口、换核算方法或换重述版本均会翻转方向结论：',
    secChartTitle: '分企业单轴轨迹图（2022–2025 · 严禁双轴 · 不跨公司加总）',
    secChartLead: '每家公司使用单一纵轴（0 至该公司峰值吨数）同时绘制所在地法与市场法范围二；浅色高亮带对应当前所选起止窗口。Meta 极小残余市场法基数（<1.1 万吨）同步标注精确整数并提供单轴放大插图；Amazon 未披露所在地法年份严格留空。',
    pillSame: '双口径同向',
    pillOpp: '双口径反向（反例）',
    pillUnk: '未知（缺所在地法）',
    mbmLabel: '市场法 Market-Based',
    lbmLabel: '所在地法 Location-Based',
    dirUp: '▲ 上升',
    dirDown: '▼ 下降',
    dirRound: '≈ 舍入不确定带',
    dirMissing: '— 官方表未披露（留空）',
    guardTitle: '核算边界与新闻解释红线（严禁过度推断）',
    guardItems: [
      '范围二不等于纯电力：按 GHG Protocol，范围二涵盖外购电力、蒸汽、供热与制冷（如 Microsoft 明确含冷冻水与蒸汽），不能等同于单一电力指标。',
      '两列之差不是真实物理减排量：所在地法与市场法差值反映区域电网平均因子与购电合同/证书（PPA、EAC、残余电网因子）的核算分配差异，严禁表述为物理减排量。',
      '财年错位与证书规则变更：Alphabet、Meta、Amazon 为自然年（1–12 月）；Microsoft 为财年（7 月至次年 6 月），且自 FY25（2025 年 2 月）起停用存量项目短期现货非捆绑 EACs 并采用欧盟 AIB 2024 残余因子、未重算 FY22–FY24。',
      '缺失不作零、重述不拼接：Amazon 2025 报告给出 2022–2025 同版重述市场法（3.06、2.76、2.80、3.74 MMT），但未披露 2022/2025 及重述后 2023 所在地法与总用电量；安永独立审阅仅含 2023（重述前 15.67/2.79 Mmt）与 2024（17.76/2.80 Mmt），绝不跨版拼接。',
      '禁止越界归因：全公司口径合并了全部云、广告、办公、零售与硬件设施，禁止推断隐瞒、作假、AI 或数据中心单一归因、真实物理排放轨迹或评判气候承诺是否兑现。'
    ]
  }
};

function fmtNum(valStr, seriesId, forceMode) {
  if (valStr === '' || valStr === null || valStr === undefined) return null;
  const n = Number(valStr);
  const isAmz = seriesId.indexOf('AMAZON') === 0;
  const mmtDec = isAmz ? 2 : (n < 50000 ? 6 : 4);
  const tStr = n.toLocaleString('en-US') + ' tCO2e';
  const mStr = (n / 1e6).toFixed(mmtDec) + ' MMT';
  const mode = forceMode || state.unitMode;
  if (mode === 'tco2e') return tStr;
  if (mode === 'mmt') return mStr;
  return isAmz ? `${mStr} (${n.toLocaleString('en-US')} t)` : `${tStr} (${(n / 1e6).toFixed(n < 50000 ? 4 : 2)} MMT)`;
}

function fmtSigned(valStr, seriesId, pctStr) {
  if (valStr === '' || valStr === null || valStr === undefined) return '';
  const n = Number(valStr);
  const sign = n > 0 ? '+' : '';
  const isAmz = seriesId.indexOf('AMAZON') === 0;
  const tPart = `${sign}${n.toLocaleString('en-US')} tCO2e`;
  const mPart = `${sign}${(n / 1e6).toFixed(isAmz ? 2 : (Math.abs(n) < 50000 ? 4 : 2))} MMT`;
  const pctPart = pctStr ? ` [${pctStr}]` : '';
  if (state.unitMode === 'tco2e') return tPart + pctPart;
  if (state.unitMode === 'mmt') return mPart + pctPart;
  return `${tPart} / ${mPart}${pctPart}`;
}

function getWindowRow(seriesId, y0, y1) {
  return DATA.windows.find(r => r.series_id === seriesId && Number(r.start_year) === y0 && Number(r.end_year) === y1);
}

function getSeriesAnnual(seriesId) {
  return DATA.annual
    .filter(r => r.series_id === seriesId)
    .sort((a, b) => Number(a.year) - Number(b.year));
}

function toggleLang() {
  state.lang = state.lang === 'en' ? 'zh' : 'en';
  document.documentElement.lang = state.lang === 'zh' ? 'zh-CN' : 'en';
  renderAll();
}

function setWindow(key) {
  state.windowKey = key;
  renderAll();
}

function setUnit(mode) {
  state.unitMode = mode;
  ['dual', 'tco2e', 'mmt'].forEach(m => {
    const id = m === 'tco2e' ? 'unit-t' : (m === 'mmt' ? 'unit-mmt' : 'unit-dual');
    document.getElementById(id).classList.toggle('active', m === mode);
  });
  renderAll();
}

function setTab(tab) {
  state.activeTab = tab;
  ['annual', 'windows', 'revisions', 'sources'].forEach(t => {
    document.getElementById('tab-' + t).classList.toggle('active', t === tab);
  });
  renderTable();
}

function renderControls() {
  const t = I18N[state.lang];
  document.getElementById('ui-eyebrow').textContent = t.eyebrow;
  document.getElementById('ui-title').textContent = t.title;
  document.getElementById('ui-subtitle').textContent = t.subtitle;
  document.getElementById('lbl-window').textContent = t.lblWindow;
  document.getElementById('lbl-unit').textContent = t.lblUnit;
  document.getElementById('lbl-tables').textContent = t.lblTables;
  document.getElementById('sec-counter-title').textContent = t.secCounterTitle;
  document.getElementById('sec-counter-lead').textContent = t.secCounterLead;
  document.getElementById('sec-chart-title').textContent = t.secChartTitle;
  document.getElementById('sec-chart-lead').textContent = t.secChartLead;

  const wrap = document.getElementById('window-buttons');
  wrap.innerHTML = WINDOW_LIST.map(w => {
    const cls = ['win-btn', w.full ? 'full-win' : '', w.key === state.windowKey ? 'active' : ''].join(' ').trim();
    const label = state.lang === 'zh' ? w.zh : w.en;
    return `<button class="${cls}" onclick="setWindow('${w.key}')">${label}</button>`;
  }).join('');
}

function renderVerdictStrip(wObj) {
  const rows = PRIMARY_SERIES.map(sid => getWindowRow(sid, wObj.y0, wObj.y1));
  const mbmUp = rows.filter(r => r.market_direction === 'UP').length;
  const mbmDown = rows.filter(r => r.market_direction === 'DOWN').length;
  const sameCnt = rows.filter(r => r.directions_opposite === 'NO').length;
  const oppCnt = rows.filter(r => r.directions_opposite === 'YES').length;
  const unkCnt = rows.filter(r => r.directions_opposite === 'UNKNOWN').length;
  const zh = state.lang === 'zh';

  const boxes = [
    {
      alert: false,
      title: zh ? `当前窗口 (${wObj.y0}→${wObj.y1}) 市场法上升家数` : `Selected Window (${wObj.y0}→${wObj.y1}) Market-Based UP`,
      val: `${mbmUp} / 4`,
      sub: zh ? `${mbmDown} 家市场法下降` : `${mbmDown} of 4 fell under Market-Based`
    },
    {
      alert: false,
      title: zh ? '所在地法与市场法同向（完整数据企业）' : 'Same LBM & MBM Direction (Complete Data)',
      val: `${sameCnt} / 3 (${sameCnt}/4)`,
      sub: zh ? '有完整所在地法的 3 家中同向数（Amazon 缺项）' : 'Among 3 firms with complete LBM (Amazon LBM missing)'
    },
    {
      alert: oppCnt > 0,
      title: zh ? '双口径方向相反（反例企业数）' : 'Opposite LBM vs. MBM Direction',
      val: `${oppCnt} / 4`,
      sub: oppCnt > 0
        ? (zh ? '所在地法上升、市场法下降' : 'Location-Based UP while Market-Based DOWN')
        : (zh ? '当前起止年无已证实反向（切换至 2023→2025 查看反例）' : 'None in this window (switch to 2023→2025 or 2023→2024)')
    },
    {
      alert: false,
      title: zh ? '双口径方向未知 / 无法判定' : 'Unknown Dual-Method Alignment',
      val: `${unkCnt} / 4`,
      sub: zh ? 'Amazon 缺 2022/2025 及重述后 2023 所在地法' : 'Amazon lacks 2022/2025 & restated 2023 corporate LBM'
    },
    {
      alert: true,
      title: zh ? '2022–2025 四年逐年持续上升（市场法）' : 'Sustained Every-Year MBM Rise (2022–2025)',
      val: zh ? '仅 1 / 4（证伪）' : '1 / 4 ONLY (Falsified)',
      sub: zh ? '仅重述后 Meta 逐年升；Alphabet/Microsoft/Amazon 均曾下降' : 'Only restated Meta; Alphabet, Microsoft & Amazon all dipped'
    }
  ];

  document.getElementById('verdict-strip').innerHTML = boxes.map(b => `
    <div class="kpi-box ${b.alert ? 'alert' : ''}">
      <div class="kpi-title">${b.title}</div>
      <div class="kpi-val">${b.val}</div>
      <div class="kpi-sub">${b.sub}</div>
    </div>
  `).join('');
}

function renderCompanyCards(wObj) {
  const t = I18N[state.lang];
  const zh = state.lang === 'zh';
  const amzEy = (wObj.y0 === 2023 && wObj.y1 === 2024) ? getWindowRow('AMAZON_EY_REVIEW_POINT_IN_TIME', 2023, 2024) : null;
  const metaPre = (wObj.y0 >= 2022 && wObj.y1 <= 2024) ? getWindowRow('META_2025_ENV_DATA_INDEX_PRERESTATED', wObj.y0, wObj.y1) : null;

  const html = PRIMARY_SERIES.map(sid => {
    const r = getWindowRow(sid, wObj.y0, wObj.y1);
    const annRows = getSeriesAnnual(sid);
    const r0 = annRows.find(a => Number(a.year) === wObj.y0);
    const r1 = annRows.find(a => Number(a.year) === wObj.y1);

    let cardCls = 'status-unk';
    let pillCls = 'pill-unk';
    let pillTxt = t.pillUnk;
    if (r.directions_opposite === 'NO') {
      cardCls = 'status-same';
      pillCls = 'pill-same';
      pillTxt = t.pillSame;
    } else if (r.directions_opposite === 'YES') {
      cardCls = 'status-opp';
      pillCls = 'pill-opp';
      pillTxt = t.pillOpp;
    }

    const calBadge = r.calendar_type === 'FY_JUL_JUN'
      ? `<span class="tag fy-tag">${zh ? '财年 FY (7月–次年6月)' : 'FY (Jul 1–Jun 30)'}</span>`
      : `<span class="tag">${zh ? '自然年 CY (1–12月)' : 'CY (Jan 1–Dec 31)'}</span>`;

    const precMap = {
      'ALPHABET_2026_ENV_REPORT': zh ? '精度: 百吨 (±100 t)' : 'Nearest 100 tCO2e',
      'MICROSOFT_2026_FACT_SHEET': zh ? '精度: 精确至 1 mtCO2e' : 'Exact 1 mtCO2e',
      'META_2026_SUST_REPORT': zh ? '精度: 精确至 1 tCO2e（极小基数）' : 'Exact 1 tCO2e (Tiny Base)',
      'AMAZON_2025_SUST_REPORT': zh ? '精度: 0.01 MMT (±10,000 t 差值带)' : '0.01 MMT (±10k t band)'
    };

    let warnBadge = '';
    if (sid === 'MICROSOFT_2026_FACT_SHEET' && wObj.y1 === 2025) {
      warnBadge = `<span class="tag warn-tag">${zh ? 'FY25 停用现货 EAC（未重算往年）' : 'FY25 Spot-EAC Cut (Unrestated)'}</span>`;
    } else if (sid === 'META_2026_SUST_REPORT' && wObj.y0 === 2023 && wObj.y1 === 2024) {
      warnBadge = `<span class="tag warn-tag">${zh ? '2026 差错重述翻转方向' : '2026 Restatement Flipped Sign'}</span>`;
    } else if (sid === 'META_2026_SUST_REPORT') {
      warnBadge = `<span class="tag warn-tag">${zh ? '低残余基数：看绝对吨数' : 'Tiny Base: Read Absolute Tonnes'}</span>`;
    } else if (sid === 'AMAZON_2025_SUST_REPORT') {
      warnBadge = `<span class="tag warn-tag">${zh ? '缺同版所在地法与总用电量' : 'No Report LBM or MWh'}</span>`;
    }

    const dirBadge = (d) => {
      if (d === 'UP') return `<span class="dir-up">${t.dirUp}</span>`;
      if (d === 'DOWN') return `<span class="dir-down">${t.dirDown}</span>`;
      if (d === 'INDETERMINATE_ROUNDING') return `<span class="dir-unk">${t.dirRound}</span>`;
      return `<span class="dir-unk">${t.dirMissing}</span>`;
    };

    const mStart = fmtNum(r.market_start_tco2e, sid, 'tco2e');
    const mEnd = fmtNum(r.market_end_tco2e, sid, 'tco2e');
    const showPctM = r.market_low_base_flag === 'false' ? r.market_pct_change : (zh ? '低基数不夸大%' : 'low-base: see tCO2e');
    const mDelta = fmtSigned(r.market_delta_tco2e, sid, showPctM);

    let lBody = '';
    if (r.location_direction === 'UNKNOWN_MISSING') {
      lBody = `<div class="metric-nums dir-unk">${zh ? '空白 — 所查 2025 报告表未披露所在地法' : 'Blank — Undisclosed in 2025 Report tables'}</div>`;
      if (amzEy) {
        lBody += `<div class="metric-delta">${zh
          ? '附独立安永当期审阅 (非同版重述): 2023 LBM 15.67 → 2024 LBM 17.76 Mmt (+2.09 Mmt ▲)，同期未重述 MBM 2.79→2.80 Mmt (+0.01 Mmt 落入 ±0.01 Mmt 舍入带)'
          : 'Point-in-time EY Reviews (non-restated): 2023 LBM 15.67 → 2024 LBM 17.76 Mmt (+2.09 Mmt ▲) vs un-restated MBM 2.79→2.80 Mmt (+0.01 Mmt inside ±0.01 rounding band)'}</div>`;
      } else if (wObj.y0 === 2024 || wObj.y1 === 2024) {
        lBody += `<div class="metric-delta">${zh
          ? '注：2024 安永审阅披露当年 LBM = 17.76 MmtCO2e，但另一端点缺同口径 LBM，禁止强行判定。'
          : 'Note: FY24 EY Review reports 2024 LBM = 17.76 MmtCO2e, but paired endpoint LBM is undisclosed.'}</div>`;
      }
    } else {
      const lStart = fmtNum(r.location_start_tco2e, sid, 'tco2e');
      const lEnd = fmtNum(r.location_end_tco2e, sid, 'tco2e');
      const lDelta = fmtSigned(r.location_delta_tco2e, sid, r.location_pct_change);
      lBody = `
        <div class="metric-nums">${r0.period_label}: ${lStart} → ${r1.period_label}: ${lEnd}</div>
        <div class="metric-delta">Δ = ${lDelta}</div>
      `;
    }

    let extraNote = '';
    if (sid === 'META_2026_SUST_REPORT' && metaPre) {
      extraNote = `<div class="metric-delta" style="color:#6d28d9;margin-top:3px;">${zh
        ? `对照 2025 旧版索引同窗口 MBM: ${Number(metaPre.market_start_tco2e).toLocaleString()} → ${Number(metaPre.market_end_tco2e).toLocaleString()} tCO2e (Δ = ${Number(metaPre.market_delta_tco2e) > 0 ? '+' : ''}${Number(metaPre.market_delta_tco2e).toLocaleString()} tCO2e)`
        : `2025 Index pre-restatement MBM: ${Number(metaPre.market_start_tco2e).toLocaleString()} → ${Number(metaPre.market_end_tco2e).toLocaleString()} tCO2e (Δ = ${Number(metaPre.market_delta_tco2e) > 0 ? '+' : ''}${Number(metaPre.market_delta_tco2e).toLocaleString()} tCO2e)`}</div>`;
    }

    return `
      <article class="company-card ${cardCls}">
        <div>
          <div class="card-head">
            <div>
              <h3 class="company-name">${r.entity}</h3>
              <div class="meta-tags">
                ${calBadge}
                <span class="tag">${precMap[sid]}</span>
                ${warnBadge}
              </div>
            </div>
            <span class="status-pill ${pillCls}">${pillTxt}</span>
          </div>

          <div class="metric-block">
            <div class="metric-label mbm"><span>${t.mbmLabel}</span>${dirBadge(r.market_direction)}</div>
            <div class="metric-nums">${r0.period_label}: ${mStart} → ${r1.period_label}: ${mEnd}</div>
            <div class="metric-delta">Δ = ${mDelta}</div>
            ${extraNote}
          </div>

          <div class="metric-block">
            <div class="metric-label lbm"><span>${t.lbmLabel}</span>${dirBadge(r.location_direction)}</div>
            ${lBody}
          </div>
        </div>

        <div class="card-foot">
          <div><strong>${zh ? '版本' : 'Edition'}:</strong> ${r1.report_edition}</div>
          <div><strong>${zh ? '定位' : 'Locator'}:</strong> ${r1.locator}</div>
        </div>
      </article>
    `;
  }).join('');

  document.getElementById('company-cards').innerHTML = html;
}

function renderCounterexamples() {
  const zh = state.lang === 'zh';
  const cards = [
    {
      cls: 'cat1',
      cat: zh ? '第一类：换一个时间窗口（同公司、同版本、同市场法）' : 'Category 1 · Shift the Time Window (Same Firm, Edition & Method)',
      title: zh ? 'Alphabet：起点从 2022 移至 2023，市场法由 +15.83% 翻转为 -14.39%' : 'Alphabet: Shifting Start 2022 → 2023 Flips MBM from +15.83% UP to -14.39% DOWN',
      body: zh
        ? '在《Google 2026 Environmental Report》同一市场法列中，CY2022→CY2025 为 +384,800 tCO2e（2,430,200→2,815,000）上升；但 CY2023→CY2025 连续两年下降（3,288,000→2,898,600→2,815,000，累计 -473,000 tCO2e）。同理，Amazon 在 2022→2024 净降 -260,000 tCO2e（3.06→2.80 MMT），Microsoft 在 FY22→FY24 净降 -28,939 tCO2e。'
        : 'In Google\'s 2026 Report MBM series, CY2022→CY2025 is +384,800 tCO2e UP (2,430,200→2,815,000), yet CY2023→CY2025 fell two straight years (-473,000 tCO2e: 3,288,000→2,898,600→2,815,000). Likewise, Amazon MBM fell -260,000 tCO2e over 2022→2024 (3.06→2.80 MMT) and Microsoft fell -28,939 tCO2e over FY22→FY24.'
    },
    {
      cls: 'cat2',
      cat: zh ? '第二类：同一段时间换核算方法（同窗口、同版本：所在地法 vs 市场法）' : 'Category 2 · Switch Accounting Method on Same Window (LBM vs. MBM)',
      title: zh ? 'Alphabet (2023→2025) 与 Microsoft (FY22→FY24) 双口径持续反向' : 'Alphabet (2023→2025) & Microsoft (FY22→FY24) Move in Opposite Directions',
      body: zh
        ? '同一 CY2023→CY2025 时段内，Alphabet 所在地法激增 +6,063,000 tCO2e（+66.73%），市场法却下降 -473,000 tCO2e（-14.39%），连续两年反向。Microsoft 在 FY22→FY24 所在地法上升 +3,574,118 tCO2e（+56.01%），市场法下降 -28,939 tCO2e（FY23→FY24 为 +1,877,965 对 -134,044 tCO2e）。'
        : 'Over the exact same CY2023→CY2025 window, Alphabet\'s Location-Based Scope 2 surged +6,063,000 tCO2e (+66.73%) while Market-Based fell -473,000 tCO2e (-14.39%). Over FY22→FY24, Microsoft\'s Location-Based rose +3,574,118 tCO2e (+56.01%) while Market-Based fell -28,939 tCO2e (-134,044 in FY23→FY24).'
    },
    {
      cls: 'cat3',
      cat: zh ? '第三类：同一段时间换成重述后版本 / 证书规则变更' : 'Category 3 · Switch to Restated Edition & Unrestated Certificate Rule Break',
      title: zh ? 'Meta 2026 差错重述翻转 2023→2024 方向；Microsoft FY25 停用现货证书未重算往年' : 'Meta 2026 Error Correction Flipped 2023→2024 Sign; Microsoft Cut Spot EACs in FY25',
      body: zh
        ? 'Meta 2026 差错更正重述直接将 CY2023→CY2024 全公司市场法由 -300 tCO2e（下降）翻转为 +1,964 tCO2e（上升）。而 Microsoft 对 FY22–FY24 零重述，却在 FY25 停用短期现货 EACs 并引入欧盟 AIB 2024 残余因子，使 FY24→FY25 的 +2,448,338 tCO2e 跳升同时混入负荷增长与证书口径收紧。'
        : 'Meta\'s 2026 error-correction restatement flipped CY2023→CY2024 corporate MBM from -300 tCO2e DOWN to +1,964 tCO2e UP. Conversely, Microsoft kept FY22–FY24 unrestated when discontinuing short-term spot EACs in FY25, mixing load growth with a stricter certificate rule in its +2,448,338 tCO2e FY25 jump.'
    }
  ];

  document.getElementById('counter-grid').innerHTML = cards.map(c => `
    <div class="counter-card ${c.cls}">
      <div class="counter-cat">${c.cat}</div>
      <h3 class="counter-title">${c.title}</h3>
      <p class="counter-body">${c.body}</p>
    </div>
  `).join('');

  document.getElementById('meta-reconstruct').innerHTML = zh
    ? `<strong>专门还原 · Meta 2023→2024 重述前 vs 重述后同版两点核查（证据充足，非未知）：</strong>
       ① <strong>重述前同版两点</strong>（《Meta 2025 Environmental Data Index》2025-10 第 4 页，全公司 <code>Total facilities</code>）：CY2023 MBM = <code>1,658 tCO2e</code> → CY2024 MBM = <code>1,358 tCO2e</code>，变化 <strong><code>-300 tCO2e</code>（下降，与同期所在地法 <code>5,141,350 → 5,967,348</code> 即 <code>+825,998 tCO2e</code> 上升反向）</strong>；
       ② <strong>重述后同版两点</strong>（《2026 Meta Sustainability Report》第 71–72 页及安永《FY2025 Review Report》第 7、22、24 页附注 43 差错更正：补入既往遗漏及误分类源，2023 年 <code>+4,254</code>、2024 年 <code>+6,518 tCO2e</code>）：CY2023 MBM = <code>5,912 tCO2e</code> → CY2024 MBM = <code>7,876 tCO2e</code>，变化 <strong><code>+1,964 tCO2e</code>（上升，改为与所在地法同向）</strong>。结论：<strong>确因差错更正重述而改向</strong>。（注：2026 同版表内 <code>Data centers total</code> 子项在 2023→2024 仍为 <code>733 → 484 tCO2e</code> 下降，全公司上升由办公室子项修正驱动，严禁混用子项。）`
    : `<strong>Dedicated Reconstruction · Meta CY2023→CY2024 Pre- vs. Post-Restatement Same-Edition Two-Point Audit (Verified Exact Integers):</strong>
       (1) <strong>Pre-restatement same-edition pair</strong> (<em>Meta 2025 Environmental Data Index</em>, Oct 2025, p. 4, corporate <code>Total facilities</code>): CY2023 MBM = <code>1,658 tCO2e</code> → CY2024 MBM = <code>1,358 tCO2e</code>, Δ = <strong><code>-300 tCO2e</code> DOWN (OPPOSITE to Location-Based <code>5,141,350 → 5,967,348</code>, <code>+825,998 tCO2e</code> UP)</strong>.
       (2) <strong>Post-restatement same-edition pair</strong> (<em>2026 Meta Sustainability Report</em> pp. 71–72 &amp; EY <em>FY2025 Review Report</em> pp. 7, 22, 24 Note 43 error correction for excluded/misclassified sources: <code>+4,254</code> in 2023, <code>+6,518 tCO2e</code> in 2024): CY2023 MBM = <code>5,912 tCO2e</code> → CY2024 MBM = <code>7,876 tCO2e</code>, Δ = <strong><code>+1,964 tCO2e</code> UP (FLIPPED to SAME upward direction as Location-Based)</strong>. (Note: within the 2026 Report p. 72, the standalone <code>Data centers total</code> sub-item still fell <code>733 → 484 tCO2e</code> in 2023→2024; corporate-wide totals must never be mixed with DC sub-items.)`;
}

function buildSingleAxisSvg(sid, wObj) {
  const zh = state.lang === 'zh';
  const rows = getSeriesAnnual(sid);
  const years = [2022, 2023, 2024, 2025];
  const isMeta = sid === 'META_2026_SUST_REPORT';
  const isAmz = sid === 'AMAZON_2025_SUST_REPORT';

  const amzEyRows = isAmz ? getSeriesAnnual('AMAZON_EY_REVIEW_POINT_IN_TIME') : [];
  const metaPreRows = isMeta ? getSeriesAnnual('META_2025_ENV_DATA_INDEX_PRERESTATED') : [];

  let maxVal = 0;
  rows.forEach(r => {
    if (r.location_tco2e !== '') maxVal = Math.max(maxVal, Number(r.location_tco2e));
    if (r.market_tco2e !== '') maxVal = Math.max(maxVal, Number(r.market_tco2e));
  });
  amzEyRows.forEach(r => {
    if (r.location_tco2e !== '') maxVal = Math.max(maxVal, Number(r.location_tco2e));
  });
  const yMax = Math.ceil((maxVal * 1.12) / 1000000) * 1000000;

  const W = isMeta ? 580 : 560;
  const H = 230;
  const padL = 62, padR = isMeta ? 235 : 26, padT = 20, padB = 36;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;

  const xPos = (yr) => padL + ((yr - 2022) / 3) * plotW;
  const yPos = (v) => padT + plotH - (v / yMax) * plotH;

  const x0 = xPos(wObj.y0);
  const x1 = xPos(wObj.y1);

  let grid = '';
  for (let i = 0; i <= 4; i++) {
    const val = (yMax / 4) * i;
    const y = yPos(val);
    const lbl = state.unitMode === 'tco2e'
      ? (val === 0 ? '0' : (val / 1e6).toFixed(1) + 'M t')
      : (val / 1e6).toFixed(1) + ' MMT';
    grid += `<line x1="${padL}" y1="${y}" x2="${padL + plotW}" y2="${y}" stroke="#e5e7eb" stroke-width="1"/>`;
    grid += `<text x="${padL - 7}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="#6b7280">${lbl}</text>`;
  }

  let xLabels = years.map(yr => {
    const r = rows.find(a => Number(a.year) === yr);
    const x = xPos(yr);
    return `<text x="${x}" y="${padT + plotH + 18}" text-anchor="middle" font-size="11" font-weight="700" fill="#374151">${r.period_label}</text>`;
  }).join('');

  const buildPath = (pts) => pts.map((p, idx) => `${idx === 0 ? 'M' : 'L'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');

  const lPts = rows.filter(r => r.location_tco2e !== '').map(r => ({
    yr: Number(r.year),
    v: Number(r.location_tco2e),
    x: xPos(Number(r.year)),
    y: yPos(Number(r.location_tco2e))
  }));
  const mPts = rows.filter(r => r.market_tco2e !== '').map(r => ({
    yr: Number(r.year),
    v: Number(r.market_tco2e),
    x: xPos(Number(r.year)),
    y: yPos(Number(r.market_tco2e))
  }));

  let seriesSvg = '';
  if (lPts.length >= 2) {
    seriesSvg += `<path d="${buildPath(lPts)}" fill="none" stroke="#1d4ed8" stroke-width="2.6"/>`;
  }
  lPts.forEach(p => {
    seriesSvg += `<circle cx="${p.x}" cy="${p.y}" r="4" fill="#1d4ed8"/>`;
    const txt = (p.v / 1e6).toFixed(2) + 'M';
    seriesSvg += `<text x="${p.x}" y="${p.y - 8}" text-anchor="middle" font-size="10" font-weight="700" fill="#1e40af">${txt}</text>`;
  });

  if (mPts.length >= 2) {
    seriesSvg += `<path d="${buildPath(mPts)}" fill="none" stroke="#b45309" stroke-width="2.6"/>`;
  }
  mPts.forEach(p => {
    seriesSvg += `<circle cx="${p.x}" cy="${p.y}" r="4" fill="#b45309"/>`;
    const txt = isMeta ? p.v.toLocaleString() + ' t' : (isAmz ? (p.v / 1e6).toFixed(2) + 'M' : (p.v / 1e6).toFixed(2) + 'M');
    const dy = isMeta ? -7 : 14;
    seriesSvg += `<text x="${p.x}" y="${p.y + dy}" text-anchor="middle" font-size="9.8" font-weight="700" fill="#92400e">${txt}</text>`;
  });

  if (isAmz) {
    // Explicit blank markers for missing LBM in 2022 & 2025 + dashed EY point-in-time 2023-2024 LBM overlay
    const eyLPts = amzEyRows.map(r => ({
      yr: Number(r.year),
      v: Number(r.location_tco2e),
      x: xPos(Number(r.year)),
      y: yPos(Number(r.location_tco2e))
    }));
    seriesSvg += `<path d="${buildPath(eyLPts)}" fill="none" stroke="#0d9488" stroke-width="2" stroke-dasharray="5,4"/>`;
    eyLPts.forEach(p => {
      seriesSvg += `<rect x="${p.x - 3.5}" y="${p.y - 3.5}" width="7" height="7" fill="#fff" stroke="#0d9488" stroke-width="2"/>`;
      seriesSvg += `<text x="${p.x}" y="${p.y - 8}" text-anchor="middle" font-size="10" font-weight="700" fill="#0f766e">EY ${(p.v / 1e6).toFixed(2)}M</text>`;
    });
    [2022, 2025].forEach(yr => {
      const bx = xPos(yr);
      seriesSvg += `<text x="${bx}" y="${padT + 26}" text-anchor="middle" font-size="9.5" fill="#6b7280" font-style="italic">${zh ? '缺LBM' : 'No LBM'}</text>`;
      seriesSvg += `<line x1="${bx}" y1="${padT + 31}" x2="${bx}" y2="${padT + 48}" stroke="#9ca3af" stroke-dasharray="2,2"/>`;
    });
  }

  // Meta single-axis zoomed tonnage inset (0 - 12,000 tCO2e) inside right side of SVG
  if (isMeta) {
    const iX = padL + plotW + 26;
    const iY = padT + 4;
    const iW = 196;
    const iH = plotH - 6;
    const iMax = 12000;
    const ixPos = (yr) => iX + 26 + ((yr - 2022) / 3) * (iW - 42);
    const iyPos = (v) => iY + iH - 18 - (v / iMax) * (iH - 36);

    seriesSvg += `<rect x="${iX}" y="${iY}" width="${iW}" height="${iH}" rx="6" fill="#faf8ff" stroke="#d8b4fe"/>`;
    seriesSvg += `<text x="${iX + 8}" y="${iY + 14}" font-size="9.8" font-weight="800" fill="#581c87">${zh ? '单轴放大: Meta MBM (tCO2e)' : 'Single-Axis Zoom: MBM (tCO2e)'}</text>`;
    [0, 6000, 12000].forEach(gv => {
      const gy = iyPos(gv);
      seriesSvg += `<line x1="${iX + 22}" y1="${gy}" x2="${iX + iW - 10}" y2="${gy}" stroke="#e9d5ff" stroke-width="1"/>`;
      seriesSvg += `<text x="${iX + 20}" y="${gy + 3}" text-anchor="end" font-size="8.5" fill="#6b7280">${gv / 1000}k</text>`;
    });

    const postPts = rows.map(r => ({ yr: Number(r.year), v: Number(r.market_tco2e), x: ixPos(Number(r.year)), y: iyPos(Number(r.market_tco2e)) }));
    const prePts = metaPreRows.map(r => ({ yr: Number(r.year), v: Number(r.market_tco2e), x: ixPos(Number(r.year)), y: iyPos(Number(r.market_tco2e)) }));

    seriesSvg += `<path d="${buildPath(postPts)}" fill="none" stroke="#b45309" stroke-width="2.2"/>`;
    postPts.forEach(p => {
      seriesSvg += `<circle cx="${p.x}" cy="${p.y}" r="3.2" fill="#b45309"/>`;
      seriesSvg += `<text x="${p.x}" y="${p.y - 5}" text-anchor="middle" font-size="8.5" font-weight="700" fill="#92400e">${p.v.toLocaleString()}</text>`;
    });

    seriesSvg += `<path d="${buildPath(prePts)}" fill="none" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="4,3"/>`;
    prePts.forEach(p => {
      seriesSvg += `<circle cx="${p.x}" cy="${p.y}" r="2.8" fill="#7c3aed"/>`;
      seriesSvg += `<text x="${p.x}" y="${p.y + 10}" text-anchor="middle" font-size="8.2" fill="#6d28d9">${p.v.toLocaleString()}</text>`;
    });
    years.forEach(yr => {
      seriesSvg += `<text x="${ixPos(yr)}" y="${iY + iH - 4}" text-anchor="middle" font-size="8.5" fill="#4b5563">'${String(yr).slice(2)}</text>`;
    });
  }

  return `
    <svg viewBox="0 0 ${W} ${H}" width="100%" height="auto" role="img" aria-label="${rows[0].entity} Scope 2 trajectory">
      <rect x="${x0}" y="${padT}" width="${Math.max(4, x1 - x0)}" height="${plotH}" fill="#dbeafe" opacity="0.45"/>
      ${grid}
      <line x1="${padL}" y1="${padT + plotH}" x2="${padL + plotW}" y2="${padT + plotH}" stroke="#374151" stroke-width="1.2"/>
      ${xLabels}
      ${seriesSvg}
    </svg>
  `;
}

function renderCharts(wObj) {
  const zh = state.lang === 'zh';
  document.getElementById('chart-legend').innerHTML = `
    <span><span class="leg-swatch" style="background:#1d4ed8"></span>${zh ? '所在地法 Location-Based（同版主序列）' : 'Location-Based (Consistent Primary Edition)'}</span>
    <span><span class="leg-swatch" style="background:#b45309"></span>${zh ? '市场法 Market-Based（同版主序列）' : 'Market-Based (Consistent Primary Edition)'}</span>
    <span><span class="leg-swatch" style="background:#7c3aed;border-top:2px dashed #7c3aed;height:0"></span>${zh ? 'Meta 2025 旧版重述前 MBM' : 'Meta 2025 Pre-Restatement MBM'}</span>
    <span><span class="leg-swatch" style="background:#0d9488;border-top:2px dashed #0d9488;height:0"></span>${zh ? 'Amazon 2023–24 安永当期审阅 LBM（不跨版拼接）' : 'Amazon 2023–24 EY Point-in-Time LBM (Not Spliced)'}</span>
  `;

  const panels = PRIMARY_SERIES.map(sid => {
    const rows = getSeriesAnnual(sid);
    const r0 = rows[0];
    const elecParts = rows.filter(r => r.electricity_mwh !== '').map(r => `${r.period_label}: ${(Number(r.electricity_mwh) / 1e6).toFixed(2)}M MWh`);
    const elecLine = elecParts.length > 0
      ? `<strong>${zh ? '同边界用电量 (不入双轴)' : 'Same-Boundary Electricity (Text Only, No Dual Axis)'}:</strong> ${elecParts.join(' → ')}`
      : `<strong>${zh ? '同边界用电量' : 'Corporate Electricity (MWh)'}:</strong> ${zh ? '所查官方报告表未披露（留空）' : 'Undisclosed in inspected official report tables (left blank)'}`;

    return `
      <div class="chart-panel">
        <div class="chart-title-row">
          <h3 class="chart-title">${r0.entity}</h3>
          <span class="chart-unit-note">${zh ? '单一纵轴: tCO2e / MMT' : 'Single Y-Axis: tCO2e / MMT'} · ${r0.calendar_type === 'FY_JUL_JUN' ? 'FY (Jul–Jun)' : 'CY (Jan–Dec)'}</span>
        </div>
        <div class="svg-wrap">${buildSingleAxisSvg(sid, wObj)}</div>
        <div class="elec-strip">${elecLine}</div>
      </div>
    `;
  }).join('');

  document.getElementById('charts-grid').innerHTML = panels;
}

function escapeHtml(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function renderTable() {
  const zh = state.lang === 'zh';
  const rows = DATA[state.activeTab];
  if (!rows || rows.length === 0) return;
  const cols = Object.keys(rows[0]);
  const numCols = new Set([
    'year', 'start_year', 'end_year', 'location_tco2e', 'location_mmt', 'market_tco2e', 'market_mmt',
    'electricity_mwh', 'rounding_step_tco2e', 'market_start_tco2e', 'market_end_tco2e', 'market_delta_tco2e',
    'market_delta_mmt', 'market_pct_change', 'location_start_tco2e', 'location_end_tco2e', 'location_delta_tco2e',
    'location_delta_mmt', 'location_pct_change', 'rounding_band_tco2e', 'baseline_start_tco2e', 'baseline_end_tco2e',
    'baseline_delta_tco2e', 'alternate_start_tco2e', 'alternate_end_tco2e', 'alternate_delta_tco2e'
  ]);

  const thead = `<tr>${cols.map(c => `<th class="${numCols.has(c) ? 'num' : ''}">${escapeHtml(c)}</th>`).join('')}</tr>`;
  const tbody = rows.map(r => {
    const tds = cols.map(c => {
      const v = r[c];
      const isNum = numCols.has(c);
      if (v === '' || v === null || v === undefined) {
        return `<td class="${isNum ? 'num ' : ''}blank-cell">${zh ? '空白（见缺失原因）' : 'blank'}</td>`;
      }
      if (c === 'url' && v.startsWith('https://')) {
        return `<td><a href="${escapeHtml(v)}" target="_blank" rel="noopener noreferrer">${escapeHtml(v)}</a></td>`;
      }
      if (isNum && /^-?\d+$/.test(v) && !['year', 'start_year', 'end_year'].includes(c)) {
        return `<td class="num">${Number(v).toLocaleString('en-US')}</td>`;
      }
      return `<td class="${isNum ? 'num' : ''}">${escapeHtml(v)}</td>`;
    }).join('');
    return `<tr>${tds}</tr>`;
  }).join('');

  document.getElementById('table-container').innerHTML = `<table><thead>${thead}</thead><tbody>${tbody}</tbody></table>`;
}

function renderGuardrails() {
  const t = I18N[state.lang];
  document.getElementById('guardrails-box').innerHTML = `
    <strong>${t.guardTitle}</strong>
    <ul>${t.guardItems.map(i => `<li>${escapeHtml(i)}</li>`).join('')}</ul>
  `;
}

function downloadCsv(filename) {
  const content = DATA.csv_files[filename];
  if (!content) return;
  const blob = new Blob([content], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

function renderAll() {
  const wObj = WINDOW_LIST.find(w => w.key === state.windowKey) || WINDOW_LIST[0];
  renderControls();
  renderVerdictStrip(wObj);
  renderCompanyCards(wObj);
  renderCounterexamples();
  renderCharts(wObj);
  renderTable();
  renderGuardrails();
}

renderAll();
</script>
</body>
</html>
""".replace("__JSON_BLOB__", json_blob)
    return html


def generate_html_file(base_dir: Path, tables: dict[str, list[dict[str, str]]]) -> Path:
    raw_csvs = {}
    for name in ("annual.csv", "windows.csv", "revisions.csv", "sources.csv"):
        raw_csvs[name] = (base_dir / name).read_text(encoding="utf-8")
    html_str = build_html_document(tables, raw_csvs)
    out_path = base_dir / "ScopeLens.html"
    out_path.write_text(html_str, encoding="utf-8")
    return out_path
