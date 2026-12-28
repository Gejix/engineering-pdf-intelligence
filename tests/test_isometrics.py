"""End-to-end checks use the shipped PDFs, not mocked page text."""
from collections import Counter
import csv
from decimal import Decimal
from pathlib import Path
import shutil
import tempfile
import unittest

import pymupdf

from isometric_review.model import FamilyModel
from isometric_review.review import BASELINE, ROOT, SAMPLES, read_baseline, review, write_reports

EXAMPLES = ROOT / "examples" / "isometrics"
GATE = SAMPLES / "CW47-VAL-001.pdf"
GLOBE = SAMPLES / "CW47-VAL-002.pdf"


def records(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheets, cls.rows = review()

    def test_sheet_counts_and_families(self):
        expected = {
            "Valve": {"PASS": 3, "FLAG": 2},
            "Separator": {"FLAG": 1},
            "Pump": {"PASS": 1},
            "Pipe": {"PASS": 5, "FLAG": 5},
            "HVAC": {"PASS": 2, "FLAG": 3},
        }
        self.assertEqual(len(self.sheets), 22)
        for family, counts in expected.items():
            group = [sheet for sheet in self.sheets if sheet.family == family]
            self.assertEqual(Counter(s.status for s in group), counts)
            self.assertTrue(all(s.predicted_family == family for s in group))

    def test_readings_and_labels_against_frozen_answer_key(self):
        expected = records(ROOT / "tests" / "fixtures" / "expected.csv")
        self.assertEqual(len(self.rows), 142)
        self.assertEqual(sum(r.status == "FLAG" for r in self.rows), 15)
        self.assertEqual(sum(bool(r.callout_mm) for r in self.rows), 102)
        self.assertEqual(
            sorted((r.drawing, r.key, r.observed_mm, r.status) for r in self.rows),
            sorted((r["drawing"], r["key"], Decimal(r["printed_mm"]), r["expected"])
                   for r in expected),
        )

    def test_combined_pdf_matches_individual_sheets(self):
        sheets, rows = review(EXAMPLES / "Cairnwell_Isometrics.pdf")
        self.assertEqual(sorted(s.page for s in sheets), list(range(1, 23)))
        self.assertEqual(
            sorted((r.drawing, r.key, r.observed_mm, r.status) for r in self.rows),
            sorted((r.drawing, r.key, r.observed_mm, r.status) for r in rows),
        )

    def test_published_examples_are_reproducible(self):
        with tempfile.TemporaryDirectory() as temp:
            write_reports(temp, self.sheets, self.rows)
            for name in ("summary.csv", "exceptions.csv", "measurements.csv"):
                self.assertEqual(records(Path(temp) / name), records(EXAMPLES / name))

    def test_globe_valve_deviation_and_excess_are_different(self):
        row = next(r for r in self.rows if r.drawing == GLOBE.stem and r.key == "D02")
        self.assertEqual((row.observed_mm, row.lower_mm, row.upper_mm), (322, 308, 312))
        self.assertEqual(row.delta_mm, 12)
        self.assertEqual((row.status, row.reason), ("FLAG", "10 mm above maximum"))

    def test_both_limits_are_inclusive(self):
        pipe = [r for r in self.rows if r.drawing == "CW47-PIP-009" and r.key in ("D02", "D03")]
        self.assertEqual([(r.delta_mm, r.status) for r in pipe], [(5, "PASS"), (-5, "PASS")])

    def test_unknown_words_do_not_force_a_family(self):
        self.assertEqual(FamilyModel().suggest("xyzzy"), "Unknown")


class ReviewTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.copy = self.work / "adjusted.csv"
        self.basis = records(BASELINE)

    def save_basis(self):
        with self.copy.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(self.basis[0]))
            writer.writeheader()
            writer.writerows(self.basis)
        return self.copy

    def alter_gate(self, rect, replacement=None):
        path = self.work / "renamed.pdf"
        with pymupdf.open(GATE) as doc:
            page = doc[0]
            page.add_redact_annot(pymupdf.Rect(*rect))
            page.apply_redactions()
            if replacement:
                page.insert_text((1131, 271), replacement, fontsize=10)
            doc.save(path)
        return review(path, subset=True)

    def test_schedule_disagrees_with_callout(self):
        sheets, rows = self.alter_gate((1125, 258, 1159, 276), "1266")
        self.assertEqual(sheets[0].drawing, GATE.stem)
        self.assertEqual(rows[0].observed_mm, 1266)
        self.assertEqual(rows[0].callout_mm, "1240")
        self.assertEqual(rows[0].status, "REVIEW")

    def test_missing_schedule_value(self):
        sheets, rows = self.alter_gate((1125, 258, 1159, 276))
        self.assertIsNone(rows[0].observed_mm)
        self.assertEqual(sheets[0].status, "REVIEW")

    def test_missing_expected_callout(self):
        _, rows = self.alter_gate((157, 317, 207, 354))
        self.assertEqual(rows[0].status, "REVIEW")
        self.assertIn("callout", rows[0].reason)

    def test_wrong_unit(self):
        sheets, rows = self.alter_gate((997, 216, 1018, 232))
        self.assertEqual(rows, [])
        self.assertEqual(sheets[0].status, "REVIEW")

    def test_swapped_label_is_suggested_but_never_accepted(self):
        a, b = self.basis[:2]
        a["characteristic"], b["characteristic"] = b["characteristic"], a["characteristic"]
        _, rows = review(GATE, self.save_basis(), subset=True)
        self.assertEqual((rows[0].status, rows[0].suggested_key), ("REVIEW", "D02"))

    def test_duplicate_sheet_marks_both_copies_for_review(self):
        for name in ["one.pdf", "two.PDF"]:
            shutil.copyfile(GATE, self.work / name)
        summaries, rows = review(self.work, subset=True)
        self.assertEqual([s.status for s in summaries], ["REVIEW", "REVIEW"])
        self.assertEqual(len(rows), 6)

    def test_missing_sheets_in_full_run(self):
        sheets, _ = review(GATE)
        self.assertEqual(Counter(s.status for s in sheets), {"REVIEW": 21, "PASS": 1})

    def test_invalid_pdf(self):
        path = self.work / "bad.pdf"
        path.write_bytes(b"unreadable")
        sheets, rows = review(path, subset=True)
        self.assertFalse(rows)
        self.assertEqual(sheets[0].status, "REVIEW")

    def test_asymmetric_tolerance(self):
        target = next(r for r in self.basis if r["drawing"] == GLOBE.stem and r["key"] == "D02")
        for plus, result in [("11.99", "FLAG"), ("12", "PASS")]:
            target["plus_mm"] = plus
            sheets, rows = review(GLOBE, self.save_basis(), subset=True)
            self.assertEqual(rows[1].lower_mm, 308)
            self.assertEqual(sheets[0].status, result)

    def test_invalid_and_duplicate_controls(self):
        for invalid in ("-1", "NaN", "inf", "", "unknown"):
            self.basis[0]["minus_mm"] = invalid
            with self.assertRaises(ValueError):
                read_baseline(self.save_basis())
        self.basis[0]["minus_mm"] = "5"
        self.basis.append(self.basis[0])
        with self.assertRaises(ValueError):
            read_baseline(self.save_basis())


if __name__ == "__main__":
    unittest.main()
