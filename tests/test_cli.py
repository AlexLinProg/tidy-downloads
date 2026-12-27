import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

from tidy.cli import main
from tidy.dupes import find_duplicates
from tidy.scan import scan

MAY_2024 = 1715342400


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(list(args))
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name, text="x", mtime=MAY_2024):
        p = self.root / name
        p.write_text(text)
        os.utime(p, (mtime, mtime))
        return p

    def names(self):
        return sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*")
                      if p.is_file() and ".tidy" not in p.parts)

    def test_find_duplicates(self):
        self.make("photo.jpg", "same")
        self.make("photo (1).jpg", "same")
        self.make("other.jpg", "diff")
        groups = find_duplicates(scan(self.root))
        self.assertEqual(len(groups), 1)
        self.assertEqual([i.path.name for i in groups[0]], ["photo.jpg", "photo (1).jpg"])

    def test_empty_files_are_not_duplicates(self):
        self.make("a.txt", "")
        self.make("b.txt", "")
        self.assertEqual(find_duplicates(scan(self.root)), [])

    def test_dry_run_moves_nothing(self):
        self.make("a.pdf")
        code, out = run("sort", str(self.root), "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("Documents/2024-05/a.pdf", out)
        self.assertEqual(self.names(), ["a.pdf"])

    def test_sort_and_undo(self):
        self.make("a.pdf")
        self.make("b.png")
        run("sort", str(self.root), "-y")
        self.assertEqual(self.names(), ["Documents/2024-05/a.pdf", "Images/2024-05/b.png"])

        code, _ = run("undo", str(self.root), "-y")
        self.assertEqual(code, 0)
        self.assertEqual(self.names(), ["a.pdf", "b.png"])
        # empty folders made by sort are gone too
        self.assertFalse((self.root / "Documents").exists())

    def test_sort_dupes(self):
        self.make("a.pdf", "same")
        self.make("a (1).pdf", "same")
        run("sort", str(self.root), "--dupes", "--by", "type", "-y")
        self.assertEqual(self.names(), ["Documents/a.pdf", "_duplicates/a (1).pdf"])

    def test_undo_does_not_overwrite(self):
        self.make("a.pdf", "old")
        run("sort", str(self.root), "-y")
        self.make("a.pdf", "new")
        code, out = run("undo", str(self.root), "-y")
        self.assertEqual(code, 1)
        self.assertEqual((self.root / "a.pdf").read_text(), "new")
        self.assertEqual((self.root / "Documents/2024-05/a.pdf").read_text(), "old")

    def test_undo_without_journal(self):
        code, out = run("undo", str(self.root), "-y")
        self.assertEqual(code, 0)
        self.assertIn("Nothing to undo", out)


if __name__ == "__main__":
    unittest.main()
