import os
import tempfile
import unittest
from pathlib import Path

from tidy.planner import build_plan, free_name
from tidy.rules import category_for
from tidy.scan import scan

# 2024-05-10 12:00 local time, so the month folder is known
MAY_2024 = 1715342400


class RulesTest(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(category_for("photo.JPG"), "Images")
        self.assertEqual(category_for("report.pdf"), "Documents")
        self.assertEqual(category_for("backup.tar.gz"), "Archives")
        self.assertEqual(category_for("README"), "Other")
        self.assertEqual(category_for(".bashrc"), "Other")
        self.assertEqual(category_for("thing.xyz"), "Other")


class PlannerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name, text="x"):
        p = self.root / name
        p.write_text(text)
        os.utime(p, (MAY_2024, MAY_2024))
        return p

    def test_scan_skips_hidden_partial_and_folders(self):
        self.make("a.pdf")
        self.make(".hidden")
        self.make("movie.mp4.crdownload")
        (self.root / "Images").mkdir()
        self.assertEqual([f.path.name for f in scan(self.root)], ["a.pdf"])

    def test_plan_by_type_and_date(self):
        self.make("a.pdf")
        moves = build_plan(self.root, scan(self.root))
        self.assertEqual(moves[0].dst, self.root / "Documents" / "2024-05" / "a.pdf")

    def test_plan_only_type(self):
        self.make("a.png")
        moves = build_plan(self.root, scan(self.root), by="type")
        self.assertEqual(moves[0].dst, self.root / "Images" / "a.png")

    def test_name_conflict_with_existing_file(self):
        self.make("a.pdf")
        (self.root / "Documents").mkdir()
        (self.root / "Documents" / "a.pdf").write_text("old")
        moves = build_plan(self.root, scan(self.root), by="type")
        self.assertEqual(moves[0].dst.name, "a (1).pdf")

    def test_free_name_tar_gz(self):
        dst = self.root / "c.tar.gz"
        self.assertEqual(free_name(dst, {dst}).name, "c (1).tar.gz")


if __name__ == "__main__":
    unittest.main()
