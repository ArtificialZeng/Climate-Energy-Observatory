#!/usr/bin/env python3
"""Self-contained offline bilingual HTML generator for WaterLedger (English default, Chinese toggle)."""

from __future__ import annotations

import json
from pathlib import Path


def build_waterledger_html(
    summary: dict[str, object],
    raw_csvs: dict[str, str],
    sites_rows: list[dict[str, str]],
    changes_rows: list[dict[str, str]],
    sources_rows: list[dict[str, str]],
) -> str:
    payload = {
        "summary": summary,
        "sites": sites_rows,
        "changes": changes_rows,
        "sources": sources_rows,
        "csv_files": raw_csvs,
    }
    json_blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>WaterLedger — Google Data Center Water Consumption Concentration Audit (2024–2025)</title>
<style>
  :root {
    --bg: #f5f7fa;
    --surface: #ffffff;
    --surface-alt: #eef2f6;
    --ink: #0f172a;
    --muted: #475569;
    --subtle: #64748b;
    --border: #cbd5e1;
    --accent: #0369a1;
    --up: #b45309;
    --up-bg: #fffbeb;
    --down: #047857;
    --down-bg: #ecfdf5;
    --new-ink: #6d28d9;
    --new-bg: #f5f3ff;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Microsoft YaHei", sans-serif;
    font-size: 14px;
    line-height: 1.5;
  }
  .wrap { max-width: 1280px; margin: 0 auto; padding: 18px 20px 44px; }
  .header {
    display: flex; justify-content: space-between; align-items: flex-start; gap: 12px;
    border-bottom: 2px solid var(--ink); padding-bottom: 12px; margin-bottom: 14px; flex-wrap: wrap;
  }
  .eyebrow { font-size: 11px; font-weight: 800; letter-spacing: 0.07em; color: var(--accent); text-transform: uppercase; }
  h1 { font-size: 22px; margin: 4px 0 6px; line-height: 1.25; }
  .sub { margin: 0; color: var(--muted); max-width: 920px; font-size: 13.5px; }
  button {
    cursor: pointer; font-family: inherit; font-size: 12.5px; font-weight: 600;
    padding: 6px 11px; border-radius: 6px; border: 1px solid var(--border); background: var(--surface); color: var(--ink);
  }
  button.active, button.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  .kpis { display: grid; grid-template-columns: repeat(5, minmax(170px, 1fr)); gap: 10px; margin-bottom: 14px; }
  @media (max-width: 1020px) { .kpis { grid-template-columns: repeat(2, 1fr); } }
  .kpi { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; }
  .kpi-t { font-size: 11.5px; color: var(--muted); font-weight: 700; }
  .kpi-v { font-size: 18.5px; font-weight: 800; margin: 3px 0 2px; font-variant-numeric: tabular-nums; }
  .kpi-s { font-size: 11.5px; color: var(--subtle); }
  .box { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 15px 17px; margin-bottom: 16px; }
  .box h2 { margin: 0 0 6px; font-size: 16.5px; }
  .lead { margin: 0 0 12px; color: var(--muted); font-size: 13px; }
  .grid2 { display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 16px; }
  @media (max-width: 960px) { .grid2 { grid-template-columns: 1fr; } }
  .bar-row { display: grid; grid-template-columns: 185px 1fr 125px; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 12.2px; }
  .bar-track { height: 15px; background: var(--surface-alt); border-radius: 4px; position: relative; overflow: hidden; }
  .bar-fill-up { height: 100%; background: #0284c7; border-radius: 4px; }
  .bar-fill-top { background: #b45309; }
  .bar-fill-down { height: 100%; background: #059669; border-radius: 4px; }
  .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .callout { border-left: 4px solid var(--accent); background: #f8fafc; padding: 10px 12px; border-radius: 6px; margin-bottom: 10px; font-size: 12.5px; }
  .callout.counter { border-left-color: var(--down); background: var(--down-bg); }
  .callout.warn { border-left-color: var(--up); background: var(--up-bg); }
  .tabs { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
  .btn-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .tbl-wrap { overflow: auto; max-height: 460px; border: 1px solid var(--border); border-radius: 6px; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; font-variant-numeric: tabular-nums; }
  th, td { padding: 6px 8px; border-bottom: 1px solid #e2e8f0; text-align: left; vertical-align: top; }
  th { position: sticky; top: 0; background: var(--surface-alt); font-weight: 700; white-space: nowrap; }
  td.num, th.num { text-align: right; }
  .blank { color: #94a3b8; font-style: italic; }
</style>
</head>
<body>
<div class="wrap">
  <header class="header">
    <div>
      <div class="eyebrow" id="ui-eye">WATERLEDGER · GOOGLE GLOBAL DATA CENTER WATER CONSUMPTION AUDIT (2024–2025)</div>
      <h1 id="ui-h1">5 Campuses Drove 54% of Google's 2024–2025 Data Center Water Growth—Yet the Other 31 Matched Sites Still Rose 22%</h1>
      <p class="sub" id="ui-sub">
        Official campus-level reconciliation of Google's 2025 &amp; 2026 Environmental Reports and EY Review Schedules (in million U.S. gallons &amp; megaliters). Strictly data-center water consumption (excluding offices, withdrawal/discharge, and replenishment), separating matched sites, newly itemized 2025 disclosures, and unallocated pools.
      </p>
    </div>
    <div class="btn-row">
      <button id="btn-unit" onclick="toggleUnit()">Unit: Mgal + ML</button>
      <button class="primary" onclick="toggleLang()">中文 / EN</button>
    </div>
  </header>

  <section class="kpis" id="kpi-strip"></section>

  <section class="box">
    <h2 id="sec1-title">Concentration vs. Broad-Based Growth &amp; Local Counterexamples (2024 → 2025)</h2>
    <p class="lead" id="sec1-lead"></p>
    <div class="grid2">
      <div>
        <div id="bars-container"></div>
      </div>
      <div id="callouts-container"></div>
    </div>
  </section>

  <section class="box">
    <h2 id="sec2-title">Reconciliation Ledger: Site Sums vs. Official Global Data Center Totals (2023–2025)</h2>
    <p class="lead" id="sec2-lead"></p>
    <div class="tbl-wrap" id="recon-table"></div>
  </section>

  <section class="box">
    <div class="tabs">
      <div class="btn-row">
        <button id="tab-changes" class="active" onclick="setTab('changes')">changes.csv (44)</button>
        <button id="tab-sites" onclick="setTab('sites')">water_sites.csv (115)</button>
        <button id="tab-sources" onclick="setTab('sources')">sources.csv (4)</button>
      </div>
      <div class="btn-row">
        <button onclick="dlCsv('water_sites.csv')">&#8681; water_sites.csv</button>
        <button onclick="dlCsv('changes.csv')">&#8681; changes.csv</button>
        <button onclick="dlCsv('sources.csv')">&#8681; sources.csv</button>
      </div>
    </div>
    <div class="tbl-wrap" id="main-table"></div>
  </section>

  <section class="box" id="guard-box"></section>
</div>

<script id="wl-data" type="application/json">__JSON_BLOB__</script>
<script>
const DATA = JSON.parse(document.getElementById('wl-data').textContent);
const ML = 3.785411784;
let state = { lang: 'en', unit: 'both', tab: 'changes' };

function fmtVol(mgal, signed) {
  if (mgal === null || mgal === undefined || mgal === '') return '';
  const n = Number(mgal);
  const s = (signed && n > 0) ? '+' : '';
  const mgStr = `${s}${n.toLocaleString('en-US', { maximumFractionDigits: 2 })} Mgal`;
  const mlStr = `${s}${(n * ML).toLocaleString('en-US', { maximumFractionDigits: 1 })} ML`;
  if (state.unit === 'mgal') return mgStr;
  if (state.unit === 'ml') return mlStr;
  return `${mgStr} (${mlStr})`;
}

function toggleLang() {
  state.lang = state.lang === 'en' ? 'zh' : 'en';
  document.documentElement.lang = state.lang === 'zh' ? 'zh-CN' : 'en';
  render();
}

function toggleUnit() {
  const order = ['both', 'mgal', 'ml'];
  state.unit = order[(order.indexOf(state.unit) + 1) % order.length];
  const labels = { both: 'Unit: Mgal + ML', mgal: 'Unit: Million Gallons', ml: 'Unit: Megaliters (ML)' };
  document.getElementById('btn-unit').textContent = labels[state.unit];
  render();
}

function setTab(t) {
  state.tab = t;
  ['changes', 'sites', 'sources'].forEach(k => document.getElementById('tab-' + k).classList.toggle('active', k === t));
  renderMainTable();
}

function dlCsv(name) {
  const txt = DATA.csv_files[name];
  if (!txt) return;
  const blob = new Blob([txt], { type: 'text/csv;charset=utf-8;' });
  const u = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = u; a.download = name; document.body.appendChild(a); a.click();
  document.body.removeChild(a); URL.revokeObjectURL(u);
}

function esc(s) {
  return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function render() {
  const zh = state.lang === 'zh';
  const c = DATA.summary.concentration_2024_2025;
  const s23 = DATA.summary.sensitivity_2023_2025;

  document.getElementById('ui-eye').textContent = zh
    ? 'WATERLEDGER · GOOGLE 全球数据中心年耗水量集中度与对账核查（2024–2025）'
    : 'WATERLEDGER · GOOGLE GLOBAL DATA CENTER WATER CONSUMPTION AUDIT (2024–2025)';
  document.getElementById('ui-h1').textContent = zh
    ? '前 5 个园区贡献 Google 2024–2025 数据中心耗水净增量的 53.6%，但剔除前 5 后其余 31 个匹配园区仍增长 22.2%'
    : "5 Campuses Drove 53.6% of Google's 2024–2025 Data Center Water Growth—Yet the Other 31 Matched Sites Still Rose 22.2%";
  document.getElementById('ui-sub').textContent = zh
    ? '严格基于 Google 2024/2025/2026 官方环境报告与安永审阅附表（百万美制加仑 Mgal 与兆升 ML）。只核查数据中心耗水量（剔除办公室、不拿取水/排水或补水替代），严格区分 36 个两年可匹配园区、4 个 2025 新增单列园区与未分配池。'
    : "Official campus-level reconciliation of Google's 2024, 2025 & 2026 Environmental Reports and EY Review Schedules (million U.S. gallons & megaliters). Strictly data-center water consumption, separating 36 matched campuses, 4 newly itemized 2025 campuses, and unallocated pools.";

  const kpis = [
    {
      t: zh ? '官方全球数据中心总耗水 (2024→2025)' : 'Official Global DC Consumption (2024→2025)',
      v: `7,787 → 10,523 Mgal`,
      s: `${fmtVol(2736, true)} (+35.14%)`
    },
    {
      t: zh ? '最大 1 处正增量 (New Albany, OH)' : 'Top 1 Gainer (New Albany, OH)',
      v: fmtVol(c.top1_mgal, true),
      s: zh ? `占匹配正增量 19.31% · 占全球净增 17.65%` : `19.31% of pos. gains · 17.65% of global net`
    },
    {
      t: zh ? '前 3 处正增量合计 (OH / IA / OK)' : 'Top 3 Gainers Combined (OH / IA / OK)',
      v: fmtVol(c.top3_mgal, true),
      s: zh ? `占匹配正增量 42.66% · 占全球净增 39.00%` : `42.66% of pos. gains · 39.00% of global net`
    },
    {
      t: zh ? '前 5 处正增量合计 (加 Lockbourne & Bristow)' : 'Top 5 Gainers Combined (+Lockbourne & Bristow)',
      v: fmtVol(c.top5_mgal, true),
      s: zh ? `占匹配正增量 58.62% · 占全球净增 53.60%` : `58.62% of pos. gains · 53.60% of global net`
    },
    {
      t: zh ? '36 个可匹配园区涨跌分布' : '36 Matched Campuses Direction Split',
      v: zh ? '30 升 · 2 平 · 4 降' : '30 UP · 2 FLAT · 4 DOWN',
      s: zh ? `另 4 处仅 2025 新增单列 (97.95 Mgal，不作0基数)` : `+ 4 newly itemized in 2025 (97.95 Mgal, 2024 blank)`
    }
  ];
  document.getElementById('kpi-strip').innerHTML = kpis.map(k => `
    <div class="kpi"><div class="kpi-t">${k.t}</div><div class="kpi-v">${k.v}</div><div class="kpi-s">${k.s}</div></div>
  `).join('');

  document.getElementById('sec1-title').textContent = zh
    ? '集中度检验、剔除头部后的尾部增长与局部下降反例（2024 → 2025，单轴绝对变化量）'
    : 'Concentration Test, Tail Growth After Removing Top Campuses & Local Decliners (2024 → 2025)';
  document.getElementById('sec1-lead').textContent = zh
    ? '左侧按同一水平绝对水量标尺展示前 12 个增长园区与全部 4 个下降反例园区（无双轴）。右侧列出剔除检验、水源结构与 2023→2025 敏感性对照。'
    : 'Left: Top 12 expanding campuses and all 4 declining counterexample campuses on a single absolute-volume scale. Right: Top-removal tail test, potable vs. mixed-source check, and 2023→2025 sensitivity benchmark.';

  const matchedRows = DATA.changes.filter(r => r.match_group_24_25 === 'matched_2024_2025');
  const top12 = matchedRows.filter(r => Number(r.delta_24_25_mgal) > 0).slice(0, 12);
  const decliners = matchedRows.filter(r => Number(r.delta_24_25_mgal) < 0);
  const displayBars = top12.concat(decliners);
  const maxAbs = 483.0;

  document.getElementById('bars-container').innerHTML = displayBars.map((r, idx) => {
    const d = Number(r.delta_24_25_mgal);
    const wPct = Math.max(1.5, (Math.abs(d) / maxAbs) * 100).toFixed(1);
    const isTop5 = d > 0 && idx < 5;
    const fillCls = d > 0 ? (isTop5 ? 'bar-fill-up bar-fill-top' : 'bar-fill-up') : 'bar-fill-down';
    const rankTag = d > 0 ? `#${r.pos_rank_24_25} ` : '▼ ';
    return `
      <div class="bar-row">
        <div><strong>${rankTag}${esc(r.site_name)}</strong></div>
        <div class="bar-track"><div class="${fillCls}" style="width:${wPct}%"></div></div>
        <div class="num">${fmtVol(d, true)}</div>
      </div>
    `;
  }).join('');

  document.getElementById('callouts-container').innerHTML = zh ? `
    <div class="callout warn">
      <strong>剔除头部检验（增长并非仅靠极少数园区）：</strong><br>
      • 剔除最大 1 处（<code>New Albany, OH</code> <code>+483.0 Mgal</code>）：其余 35 个匹配园区仍净增 <strong><code>+2,005.13 Mgal</code>（<code>+30.08%</code>）</strong>，全球官方净增仍余 <code>+2,253.0 Mgal</code>。<br>
      • 剔除前 3 处（<code>+1,067.0 Mgal</code>）：其余 33 个匹配园区仍净增 <strong><code>+1,421.13 Mgal</code>（<code>+29.47%</code>）</strong>。<br>
      • 剔除前 5 处（<code>+1,466.4 Mgal</code>）：其余 31 个匹配园区仍净增 <strong><code>+1,021.73 Mgal</code>（<code>+22.22%</code>）</strong>（如 <code>Omaha, NE</code> <code>+151.8</code> / <code>+473%</code>、<code>Papillion, NE</code> <code>+131.3</code>、<code>Berkeley County, SC</code> <code>+125.2</code>、<code>The Dalles, OR</code> <code>+107.6</code>、<code>Montgomery County, TN</code> <code>+102.9</code>、<code>Inzai, Japan</code> <code>+55.0 Mgal</code> / <code>+302%</code>）。
    </div>
    <div class="callout counter">
      <strong>被全球 +35.14% 趋势掩盖的局部升降与反例：</strong><br>
      • <strong>4 个耗水下降园区</strong>：<code>Jackson County, AL</code>（<code>182.8 → 173.6</code>，<strong><code>-9.2 Mgal</code> / <code>-5.03%</code></strong>）、<code>Ashburn, VA</code>（<code>56.0 → 53.2</code>，<strong><code>-2.8 Mgal</code> / <code>-5.00%</code></strong>）、<code>Leesburg, VA</code>（<code>191.6 → 190.7</code>，<strong><code>-0.9 Mgal</code></strong>）、风冷园区 <code>Frankfurt, Germany</code>（<code>0.5 → 0.2</code>，<strong><code>-0.3 Mgal</code></strong>）；另有 2 个风冷园区持平（<code>Dublin</code> 与 <code>Montreal</code> 均 <code>0.1 Mgal</code>），再生水为主的 <code>Douglas County, GA</code> 几乎持平（<code>366.9 → 367.1</code>，<code>+0.2 Mgal</code>）。<br>
      • <strong>同州剧烈分化</strong>：弗吉尼亚州老园区 <code>Ashburn</code> 与 <code>Leesburg</code> 微降的同时，同州 <code>Bristow, VA</code> 暴增 <code>+183.2 Mgal</code>（<code>+217.1%</code>）、<code>Sterling, VA</code> 增长 <code>+41.6 Mgal</code>。
    </div>
    <div class="callout">
      <strong>水源分列与 2023→2025 敏感性对照：</strong><br>
      • <strong>饮用水 vs 非饮用/再生水</strong>：官方仅对<strong>取水量</strong>分列饮用水（2025 数据中心取水 <code>13,562 Mgal</code> = 饮用水 <code>10,949</code> + 非饮用水 <code>1,695</code> + 再生水 <code>918</code>），未对混合水源园区的<strong>耗水量</strong>分列；但 36 个匹配园区中有 <strong>33 个为 100% 纯饮用水取水园区</strong>（包揽前 5 大增量，贡献匹配正增量的 <strong><code>94.67%</code></strong>［<code>+2,367.93 / +2,501.33 Mgal</code>］）。<br>
      • <strong>2023→2025 敏感性（29 个三年连续具名园区）</strong>：集中度高度稳健——最大 1 处（<code>New Albany, OH</code> <code>+708.6 Mgal</code>）占正增量 <strong><code>19.72%</code></strong>，前 3 处占 <strong><code>41.41%</code></strong>，前 5 处占 <strong><code>58.18%</code></strong>。
    </div>
  ` : `
    <div class="callout warn">
      <strong>Top-Removal Tail Check (Moderately Concentrated, Yet Broad-Based):</strong><br>
      • Removing Top 1 (<code>New Albany, OH</code>, <code>+483.0 Mgal</code>): the remaining 35 matched campuses still grew net <strong><code>+2,005.13 Mgal</code> (<code>+30.08%</code>)</strong> (official DC net still <code>+2,253.0 Mgal</code>).<br>
      • Removing Top 3 (<code>+1,067.0 Mgal</code>): the remaining 33 matched campuses still grew net <strong><code>+1,421.13 Mgal</code> (<code>+29.47%</code>)</strong>.<br>
      • Removing Top 5 (<code>+1,466.4 Mgal</code>): the remaining 31 matched campuses still grew net <strong><code>+1,021.73 Mgal</code> (<code>+22.22%</code>)</strong>, led by <code>Omaha, NE</code> (<code>+151.8</code>, <code>+473%</code>), <code>Papillion, NE</code> (<code>+131.3</code>), <code>Berkeley County, SC</code> (<code>+125.2</code>), <code>The Dalles, OR</code> (<code>+107.6</code>), <code>Montgomery County, TN</code> (<code>+102.9</code>), and <code>Inzai, Japan</code> (<code>+55.0 Mgal</code>, <code>+302%</code>).
    </div>
    <div class="callout counter">
      <strong>Local Swings Masked by the +35.14% Global Trend:</strong><br>
      • <strong>4 Declining Matched Campuses</strong>: <code>Jackson County, AL</code> (<code>182.8 → 173.6</code>, <strong><code>-9.2 Mgal</code> / <code>-5.03%</code></strong>), <code>Ashburn, VA</code> (<code>56.0 → 53.2</code>, <strong><code>-2.8 Mgal</code> / <code>-5.00%</code></strong>), <code>Leesburg, VA</code> (<code>191.6 → 190.7</code>, <strong><code>-0.9 Mgal</code></strong>), and air-cooled <code>Frankfurt, Germany</code> (<code>0.5 → 0.2</code>, <strong><code>-0.3 Mgal</code></strong>); plus 2 flat air-cooled sites (<code>Dublin</code> &amp; <code>Montreal</code> at <code>0.1 Mgal</code>) and reclaimed-water-cooled <code>Douglas County, GA</code> nearly flat (<code>366.9 → 367.1</code>, <code>+0.2 Mgal</code>).<br>
      • <strong>Intra-State Divergence</strong>: Within Virginia, older <code>Ashburn</code> and <code>Leesburg</code> dipped slightly while nearby <code>Bristow, VA</code> jumped <code>+183.2 Mgal</code> (<code>+217.1%</code>) and <code>Sterling, VA</code> rose <code>+41.6 Mgal</code>.
    </div>
    <div class="callout">
      <strong>Water-Source Grouping &amp; 2023→2025 Sensitivity Check:</strong><br>
      • <strong>Potable vs. Reclaimed/Non-Potable</strong>: Google splits potable (<code>10,949 Mgal</code>), non-potable (<code>1,695</code>), and reclaimed wastewater (<code>918</code>) only for <em>withdrawal</em>, not <em>consumption</em> at mixed sites; however, <strong>33 of 36 matched campuses withdraw 100% potable water</strong> (including all Top 5 gainers) and account for <strong><code>94.67%</code></strong> (<code>+2,367.93 / +2,501.33 Mgal</code>) of matched positive consumption gains.<br>
      • <strong>2023→2025 Sensitivity (29 3-Year Matched Sites)</strong>: Concentration is nearly identical—Top 1 (<code>New Albany, OH</code> <code>+708.6 Mgal</code>) = <strong><code>19.72%</code></strong>, Top 3 = <strong><code>41.41%</code></strong>, Top 5 = <strong><code>58.18%</code></strong> of positive gains.
    </div>
  `;

  document.getElementById('sec2-title').textContent = zh
    ? '站点加总 vs 官方全球数据中心总计对账表（2023–2025，含未分配池与舍入差额）'
    : 'Site Sum vs. Official Global Data Center Total Reconciliation (2023–2025)';
  document.getElementById('sec2-lead').textContent = zh
    ? '各年度具名园区按 0.1（或 <5 万加仑按 0.01）百万加仑舍入，官方总计按 1 百万加仑整数舍入。2025 报告主表中 2024 年 Other 为 768.9 Mgal（安永附表误排为 786.9）；2026 报告五年表确认 2024 年集团总耗水 8,135 Mgal 未重述。'
    : 'Site rows are rounded to 0.1 Mgal (0.01 Mgal under 50k gal) while official totals are rounded to 1 Mgal (2023 to 0.1 Mgal). Notes 2024 EY Schedule transposed digit typo (786.9 vs 768.9 in main report) and zero restatement to 2024 total consumption (8,135 Mgal) in the 2026 Report.';

  const r = DATA.summary.reconciliation;
  document.getElementById('recon-table').innerHTML = `
    <table>
      <thead>
        <tr>
          <th>${zh ? '年度 (报告版本)' : 'Year (Report Edition)'}</th>
          <th class="num">${zh ? '具名园区数' : 'Named Sites'}</th>
          <th class="num">${zh ? '具名园区加总' : 'Named Sites Sum'}</th>
          <th class="num">${zh ? '未分配 Other 池' : 'Unallocated Other Pool'}</th>
          <th class="num">${zh ? '站点+Other 精确加总' : 'Named + Other Exact Sum'}</th>
          <th class="num">${zh ? '官方数据中心总计' : 'Official DC Total'}</th>
          <th class="num">${zh ? '舍入差额' : 'Rounding Residual'}</th>
          <th class="num">${zh ? '办公室耗水 (剔除)' : 'Offices (Excluded)'}</th>
          <th class="num">${zh ? '集团总耗水 (参考)' : 'Corporate Total (Ref)'}</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>2023 (2024 Report, Sensitivity)</td>
          <td class="num">29</td>
          <td class="num">${fmtVol(r['2023'].named_sum_mgal)}</td>
          <td class="num">${fmtVol(r['2023'].other_mgal)}</td>
          <td class="num">${fmtVol(r['2023'].site_plus_other_sum_mgal)}</td>
          <td class="num"><strong>${fmtVol(r['2023'].official_dc_total_mgal)}</strong></td>
          <td class="num">+0.01 Mgal</td>
          <td class="num">251.4 Mgal*</td>
          <td class="num">6,352 Mgal</td>
        </tr>
        <tr>
          <td>2024 (2025 Report &amp; EY Schedule)</td>
          <td class="num">36</td>
          <td class="num">${fmtVol(r['2024'].named_sum_mgal)}</td>
          <td class="num">${fmtVol(r['2024'].other_mgal)}</td>
          <td class="num">${fmtVol(r['2024'].site_plus_other_sum_mgal)}</td>
          <td class="num"><strong>${fmtVol(r['2024'].official_dc_total_mgal)}</strong></td>
          <td class="num">-0.43 Mgal</td>
          <td class="num">348 Mgal</td>
          <td class="num">8,135 Mgal</td>
        </tr>
        <tr>
          <td>2025 (2026 Report &amp; FY25 EY Review)</td>
          <td class="num">40</td>
          <td class="num">${fmtVol(r['2025'].named_sum_mgal)}</td>
          <td class="num">${fmtVol(r['2025'].other_mgal)}</td>
          <td class="num">${fmtVol(r['2025'].site_plus_other_sum_mgal)}</td>
          <td class="num"><strong>${fmtVol(r['2025'].official_dc_total_mgal)}</strong></td>
          <td class="num">-0.05 Mgal</td>
          <td class="num">346 Mgal</td>
          <td class="num">10,869 Mgal</td>
        </tr>
      </tbody>
    </table>
  `;

  document.getElementById('guard-box').innerHTML = zh ? `
    <h2>方法学边界与解释克制</h2>
    <ul>
      <li><strong>严格数据中心耗水口径</strong>：只使用官方 <code>Water consumption</code>（取水减排水），不以取水量、排水量、补水项目（2025 年约 77 亿加仑）、PUE/WUE 强度、办公室用水或集团总量替代。</li>
      <li><strong>新增单列不作新建或零基数</strong>：<code>Red Oak, TX</code>（<code>50.4 Mgal</code>，安永表拼作 <code>Read Oak, TX</code>）、<code>New Haven, IN</code>（<code>37.8</code>）、<code>Mesa, AZ</code>（<code>9.7</code>）、<code>Winschoten, Netherlands</code>（<code>0.05</code>）仅在 2025 表中单列，2024 年可能包含在 <code>Other data center locations</code> 或尚未投运，故 2024 严格留空、不填 0，且放弃“存量园区 vs 新建园区”物理房龄分组。</li>
      <li><strong>禁止过度归因</strong>：官方报告明确指出数据中心支撑 Search、YouTube、Google Cloud 与 AI 等全部业务；本核查不把耗水增量归因于 AI 或单一业务，亦绝不由园区耗水量推断当地居民用水受损。</li>
    </ul>
  ` : `
    <h2>Methodological Boundaries &amp; Editorial Restraint</h2>
    <ul>
      <li><strong>Strict Data Center Consumption Metric</strong>: Uses only official data center <code>Water consumption</code> (withdrawal minus discharge), never substituting withdrawal, discharge, watershed replenishment projects (~7.7B gal in 2025), intensity ratios, office water, or corporate totals.</li>
      <li><strong>Newly Itemized ≠ Newly Built &amp; Missing ≠ Zero</strong>: <code>Red Oak, TX</code> (<code>50.4 Mgal</code>; spelled <code>Read Oak, TX</code> in EY p. 10), <code>New Haven, IN</code> (<code>37.8</code>), <code>Mesa, AZ</code> (<code>9.7</code>), and <code>Winschoten, Netherlands</code> (<code>0.05</code>) are newly itemized in 2025; their 2024 values stay blank (never 0) because prior inclusion in <code>Other data center locations</code> vs. new commissioning cannot be separated from the water tables alone—accordingly, physical "old vs. newly built" claims are dropped.</li>
      <li><strong>Non-Attribution &amp; Non-Harm Inference</strong>: Google's fleet serves Search, YouTube, Cloud, and AI workloads jointly; water growth is never attributed to AI or any single product, and operational consumption figures do not establish local residential harm.</li>
    </ul>
  `;

  renderMainTable();
}

function renderMainTable() {
  const zh = state.lang === 'zh';
  const rows = DATA[state.tab];
  if (!rows || !rows.length) return;
  const cols = Object.keys(rows[0]);
  const thead = `<tr>${cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr>`;
  const tbody = rows.map(r => `<tr>${cols.map(c => {
    const v = r[c];
    if (v === '' || v === null || v === undefined) return `<td class="blank">${zh ? '空白' : 'blank'}</td>`;
    if (c === 'url' && v.startsWith('https://')) return `<td><a href="${esc(v)}" target="_blank" rel="noopener noreferrer">${esc(v)}</a></td>`;
    return `<td>${esc(v)}</td>`;
  }).join('')}</tr>`).join('');
  document.getElementById('main-table').innerHTML = `<table><thead>${thead}</thead><tbody>${tbody}</tbody></table>`;
}

render();
</script>
</body>
</html>
""".replace("__JSON_BLOB__", json_blob)
    return html


def write_waterledger_html(base_dir: Path, summary: dict[str, object]) -> Path:
    import csv

    def read_rows(name: str) -> list[dict[str, str]]:
        with (base_dir / name).open("r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    raw_csvs = {
        name: (base_dir / name).read_text(encoding="utf-8")
        for name in ("water_sites.csv", "changes.csv", "sources.csv")
    }
    html = build_waterledger_html(
        summary=summary,
        raw_csvs=raw_csvs,
        sites_rows=read_rows("water_sites.csv"),
        changes_rows=read_rows("changes.csv"),
        sources_rows=read_rows("sources.csv"),
    )
    out = base_dir / "WaterLedger.html"
    out.write_text(html, encoding="utf-8")
    return out
