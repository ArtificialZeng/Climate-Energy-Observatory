#!/usr/bin/env python3
"""Offline self-test suite for ScopeLens (pure Python 3 standard library unittest)."""

from __future__ import annotations

import csv
import os
from pathlib import Path
import unittest
import zipfile

from build_scopelens import GENERATED_DELIVERABLES, ORIGINAL_SIX_FILES, build_bundle

BASE_DIR = Path(__file__).resolve().parent


class TestScopeLensAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.summary = build_bundle(BASE_DIR)

    def _read_csv(self, name: str) -> list[dict[str, str]]:
        with (BASE_DIR / name).open("r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def test_01_primary_annual_completeness_and_no_zero_fill(self) -> None:
        annual = self._read_csv("annual.csv")
        self.assertEqual(len(annual), 21)
        prim = [r for r in annual if r["is_primary_series"] == "true"]
        self.assertEqual(len(prim), 16)

        by_entity: dict[str, list[dict[str, str]]] = {}
        for r in prim:
            by_entity.setdefault(r["entity"], []).append(r)

        self.assertEqual(
            set(by_entity.keys()),
            {"Alphabet Inc.", "Microsoft Corporation", "Meta Platforms, Inc.", "Amazon.com, Inc."},
        )
        for ent, rows in by_entity.items():
            self.assertEqual([int(r["year"]) for r in rows], [2022, 2023, 2024, 2025])
            # Single consistent edition within each primary company series
            self.assertEqual(len({r["series_id"] for r in rows}), 1, f"{ent} mixed editions in primary series")

        # Amazon missing LBM & electricity MWh must remain strictly blank, never '0'
        for r in by_entity["Amazon.com, Inc."]:
            self.assertEqual(r["location_tco2e"], "")
            self.assertEqual(r["electricity_mwh"], "")
            self.assertNotEqual(r["missing_reason"], "")

        # Microsoft fiscal year check
        for r in by_entity["Microsoft Corporation"]:
            self.assertEqual(r["calendar_type"], "FY_JUL_JUN")
            self.assertTrue(r["period_label"].startswith("FY"))

    def test_02_propositions_and_24_primary_windows(self) -> None:
        windows = self._read_csv("windows.csv")
        self.assertEqual(len(windows), 28)
        prim_w = [r for r in windows if r["is_primary_series"] == "true"]
        self.assertEqual(len(prim_w), 24)  # 4 companies x 6 windows

        full_w = [r for r in prim_w if r["is_full_window"] == "true"]
        self.assertEqual(len(full_w), 4)

        # Proposition 1: All 4 companies' 2022->2025 market-based endpoints rose (4/4 UP)
        for r in full_w:
            self.assertEqual(r["market_direction"], "UP", f"{r['entity']} 2022->2025 MBM should be UP")
            self.assertGreater(int(r["market_delta_tco2e"]), 0)

        # Proposition 2: "Sustained/continuous rise" is FALSIFIED — only 1/4 (Meta post-restatement) is UP across all 3 adjacent steps
        adj_w = [r for r in prim_w if r["window_class"] == "adjacent_1yr_step"]
        monotonic_up_entities = []
        for ent in {"Alphabet Inc.", "Microsoft Corporation", "Meta Platforms, Inc.", "Amazon.com, Inc."}:
            ent_adj = [r for r in adj_w if r["entity"] == ent]
            self.assertEqual(len(ent_adj), 3)
            if all(r["market_direction"] == "UP" for r in ent_adj):
                monotonic_up_entities.append(ent)
        self.assertEqual(monotonic_up_entities, ["Meta Platforms, Inc."])

        # Proposition 3: On 2022->2025, 3/3 firms with complete LBM match direction (SAME_UP), Amazon is UNKNOWN
        same_22_25 = [r["entity"] for r in full_w if r["directions_opposite"] == "NO"]
        unk_22_25 = [r["entity"] for r in full_w if r["directions_opposite"] == "UNKNOWN"]
        self.assertEqual(set(same_22_25), {"Alphabet Inc.", "Microsoft Corporation", "Meta Platforms, Inc."})
        self.assertEqual(unk_22_25, ["Amazon.com, Inc."])

        # Counterexample windows where LBM and MBM move in OPPOSITE directions
        opp_windows = {(r["entity"], f"{r['start_year']}->{r['end_year']}") for r in prim_w if r["directions_opposite"] == "YES"}
        self.assertEqual(
            opp_windows,
            {
                ("Alphabet Inc.", "2023->2024"),
                ("Alphabet Inc.", "2024->2025"),
                ("Alphabet Inc.", "2023->2025"),
                ("Microsoft Corporation", "2023->2024"),
                ("Microsoft Corporation", "2022->2024"),
            },
        )

    def test_03_meta_2023_2024_restatement_flip_and_amazon_rounding(self) -> None:
        windows = self._read_csv("windows.csv")
        meta_pre_23_24 = next(
            r for r in windows
            if r["series_id"] == "META_2025_ENV_DATA_INDEX_PRERESTATED"
            and r["start_year"] == "2023" and r["end_year"] == "2024"
        )
        meta_post_23_24 = next(
            r for r in windows
            if r["series_id"] == "META_2026_SUST_REPORT"
            and r["start_year"] == "2023" and r["end_year"] == "2024"
        )
        # Pre-restatement: 1,658 -> 1,358 = -300 DOWN (OPPOSITE to LBM +825,998 UP)
        self.assertEqual(int(meta_pre_23_24["market_delta_tco2e"]), -300)
        self.assertEqual(meta_pre_23_24["market_direction"], "DOWN")
        self.assertEqual(meta_pre_23_24["directions_opposite"], "YES")

        # Post-restatement: 5,912 -> 7,876 = +1,964 UP (SAME as LBM +825,998 UP)
        self.assertEqual(int(meta_post_23_24["market_delta_tco2e"]), 1964)
        self.assertEqual(meta_post_23_24["market_direction"], "UP")
        self.assertEqual(meta_post_23_24["directions_opposite"], "NO")

        # Amazon EY point-in-time 2023->2024 (+10,000 tCO2e within +-10,000 tCO2e rounding band)
        amz_ey_23_24 = next(
            r for r in windows if r["series_id"] == "AMAZON_EY_REVIEW_POINT_IN_TIME"
        )
        self.assertEqual(int(amz_ey_23_24["location_delta_tco2e"]), 2090000)
        self.assertEqual(int(amz_ey_23_24["market_delta_tco2e"]), 10000)
        self.assertEqual(amz_ey_23_24["market_direction"], "INDETERMINATE_ROUNDING")
        self.assertEqual(amz_ey_23_24["directions_opposite"], "UNKNOWN")

    def test_04_html_offline_self_containment_and_bilingual_controls(self) -> None:
        html_text = (BASE_DIR / "ScopeLens.html").read_text(encoding="utf-8")
        self.assertIn('<html lang="en">', html_text)
        self.assertIn("toggleLang()", html_text)
        self.assertIn("Single-Axis Zoom: MBM (tCO2e)", html_text)
        self.assertIn("单轴放大: Meta MBM (tCO2e)", html_text)
        # Ensure zero external runtime stylesheets/scripts/fonts
        self.assertNotIn('<script src="http', html_text)
        self.assertNotIn('<link rel="stylesheet" href="http', html_text)
        self.assertNotIn("@import url(", html_text)

        # Verify embedded JSON and executable JS syntax offline
        import json, re, subprocess, tempfile
        m_json = re.search(r'<script id="scopelens-data" type="application/json">(.*?)</script>', html_text, flags=re.S)
        self.assertIsNotNone(m_json)
        parsed = json.loads(m_json.group(1))
        self.assertEqual(len(parsed["annual"]), 21)
        self.assertEqual(len(parsed["windows"]), 28)

        m_js = re.findall(r"<script>(.*?)</script>", html_text, flags=re.S)
        self.assertEqual(len(m_js), 1)
        jsc = Path("/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc")
        if jsc.is_file():
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
                tf.write("new Function(" + json.dumps(m_js[0]) + "); print('JS_SYNTAX_OK');\n")
                js_file = tf.name
            try:
                res = subprocess.run([str(jsc), js_file], capture_output=True, text=True, check=False)
                self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)
                self.assertIn("JS_SYNTAX_OK", res.stdout)
            finally:
                Path(js_file).unlink(missing_ok=True)

    def test_05_evidence_zip_completeness_and_privacy_cleanliness(self) -> None:
        zip_path = BASE_DIR / "ScopeLens-evidence.zip"
        self.assertTrue(zip_path.is_file())

        forbidden = ["/" + "Users/", "/" + "home/", "C:" + "\\", "." + "gemini-task"]
        env_user = os.environ.get("USER", "").strip()
        if len(env_user) >= 3:
            forbidden.append("/" + env_user + "/")

        with zipfile.ZipFile(zip_path, "r") as zf:
            names = zf.namelist()
            for orig in ORIGINAL_SIX_FILES:
                self.assertIn(orig, names, f"Original local file {orig} must be preserved in zip")
            for gen in GENERATED_DELIVERABLES:
                self.assertIn(gen, names, f"Generated deliverable {gen} must be in zip")
            self.assertIn("SHA256SUMS.txt", names)

            for name in names:
                self.assertFalse(name.endswith(".pdf"))
                content = zf.read(name).decode("utf-8")
                for marker in forbidden:
                    self.assertNotIn(marker, content, f"Private marker {marker!r} leaked in {name}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
