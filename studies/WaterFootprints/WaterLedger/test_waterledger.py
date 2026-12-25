#!/usr/bin/env python3
"""Offline self-test suite for WaterLedger (pure Python 3 standard library unittest)."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import zipfile

from build_waterledger import DELIVERABLE_FILES, build_all

BASE_DIR = Path(__file__).resolve().parent


class TestWaterLedger(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = build_all(BASE_DIR)

    def _read_csv(self, name: str) -> list[dict[str, str]]:
        with (BASE_DIR / name).open("r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def test_01_reconciliation_and_no_office_substitution(self) -> None:
        sites = self._read_csv("water_sites.csv")
        for yr, exp_named_cnt, exp_dc_tot, max_resid in (
            ("2023", 29, 6100.6, 0.05),
            ("2024", 36, 7787.0, 0.50),
            ("2025", 40, 10523.0, 0.10),
        ):
            named = [r for r in sites if r["year"] == yr and r["row_type"] == "named_campus"]
            other = [r for r in sites if r["year"] == yr and r["row_type"] == "other_unallocated_dc"]
            dc_tot = [r for r in sites if r["year"] == yr and r["row_type"] == "official_dc_total"]
            self.assertEqual(len(named), exp_named_cnt)
            self.assertEqual(len(other), 1)
            self.assertEqual(len(dc_tot), 1)

            calc_sum = sum(float(r["water_consumption_orig"]) for r in named) + float(other[0]["water_consumption_orig"])
            off_val = float(dc_tot[0]["water_consumption_orig"])
            self.assertAlmostEqual(off_val, exp_dc_tot, places=2)
            self.assertLessEqual(abs(calc_sum - off_val), max_resid)

            # Verify withdrawal - discharge == consumption on every named site row
            for r in named:
                w = float(r["withdrawal_orig"])
                d = float(r["discharge_orig"])
                c = float(r["water_consumption_orig"])
                self.assertLessEqual(abs((w - d) - c), 0.06, f"W-D!=C on {r['site_id']} {yr}")

    def test_02_matching_cohorts_and_no_zero_fill_on_new_disclosures(self) -> None:
        changes = self._read_csv("changes.csv")
        matched = [r for r in changes if r["match_group_24_25"] == "matched_2024_2025"]
        new_2025 = [r for r in changes if r["match_group_24_25"] == "only_2025_newly_itemized"]
        self.assertEqual(len(matched), 36)
        self.assertEqual(len(new_2025), 4)

        # Newly itemized 2025 sites must have blank 2024 consumption and blank 24-25 delta (never 0)
        for r in new_2025:
            self.assertEqual(r["cons_2024_mgal"], "")
            self.assertEqual(r["delta_24_25_mgal"], "")

    def test_03_concentration_tail_growth_and_counterexamples(self) -> None:
        c = self.result["concentration_2024_2025"]
        self.assertAlmostEqual(c["official_dc_net_change_mgal"], 2736.0, places=2)
        self.assertAlmostEqual(c["matched_30_total_positive_gain_mgal"], 2501.33, places=2)
        self.assertAlmostEqual(c["top1_mgal"], 483.0, places=2)
        self.assertAlmostEqual(c["top3_mgal"], 1067.0, places=2)
        self.assertAlmostEqual(c["top5_mgal"], 1466.4, places=2)
        self.assertAlmostEqual(c["top1_share_of_pos_pct"], 19.31, places=2)
        self.assertAlmostEqual(c["top3_share_of_pos_pct"], 42.66, places=2)
        self.assertAlmostEqual(c["top5_share_of_pos_pct"], 58.62, places=2)
        self.assertAlmostEqual(c["top5_share_of_official_net_pct"], 53.60, places=2)

        # Removing top 1, top 3, and top 5 still leaves strong positive growth
        self.assertGreater(c["remaining_35_matched_after_top1_net_mgal"], 2000.0)
        self.assertGreater(c["remaining_33_matched_after_top3_net_mgal"], 1400.0)
        self.assertGreater(c["remaining_31_matched_after_top5_net_mgal"], 1000.0)

        # Verify 4 declining counterexample sites
        decliners = {d["site"]: d["delta_mgal"] for d in c["declining_sites_24_25"]}
        self.assertEqual(
            decliners,
            {
                "Jackson County, AL": -9.2,
                "Ashburn, VA": -2.8,
                "Leesburg, VA": -0.9,
                "Frankfurt, Germany": -0.3,
            },
        )

    def test_04_html_offline_and_js_syntax(self) -> None:
        html_text = (BASE_DIR / "WaterLedger.html").read_text(encoding="utf-8")
        self.assertNotIn('<script src="http', html_text)
        self.assertNotIn('<link rel="stylesheet" href="http', html_text)
        self.assertNotIn("@import url(", html_text)

        m_json = re.search(r'<script id="wl-data" type="application/json">(.*?)</script>', html_text, flags=re.S)
        self.assertIsNotNone(m_json)
        parsed = json.loads(m_json.group(1))
        self.assertEqual(len(parsed["changes"]), 44)

        m_js = re.findall(r"<script>(.*?)</script>", html_text, flags=re.S)
        self.assertEqual(len(m_js), 1)
        jsc = Path("/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc")
        if jsc.is_file():
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
                tf.write("new Function(" + json.dumps(m_js[0]) + "); print('JS_SYNTAX_OK');\n")
                p = tf.name
            try:
                res = subprocess.run([str(jsc), p], capture_output=True, text=True, check=False)
                self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)
                self.assertIn("JS_SYNTAX_OK", res.stdout)
            finally:
                Path(p).unlink(missing_ok=True)

    def test_05_zip_cleanliness(self) -> None:
        zp = BASE_DIR / "WaterLedger-evidence.zip"
        self.assertTrue(zp.is_file())
        forbidden = ["/" + "Users/", "/" + "home/", "C:" + "\\", "." + "gemini-task"]
        env_user = os.environ.get("USER", "").strip()
        if len(env_user) >= 3:
            forbidden.append("/" + env_user + "/")
        with zipfile.ZipFile(zp, "r") as zf:
            names = zf.namelist()
            self.assertEqual(names, DELIVERABLE_FILES + ["SHA256SUMS.txt"])
            for n in names:
                self.assertFalse(n.endswith(".pdf"))
                txt = zf.read(n).decode("utf-8")
                for marker in forbidden:
                    self.assertNotIn(marker, txt, f"Marker {marker!r} found in {n}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
