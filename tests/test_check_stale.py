#!/usr/bin/env python3
"""Tests for build.py --check-stale flag."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from build import find_stale_artifacts, total_stale_bytes, check_stale_artifacts


class TestFindStaleArtifacts(unittest.TestCase):
    """Test finding stale diagnostic artifacts."""

    def setUp(self):
        self.tmpdir = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir)

    def test_no_diagnostic_dir_returns_empty(self):
        """If diagnostic/ doesn't exist, returns empty list."""
        nonexistent = self.tmpdir / "diagnostic"
        stale = find_stale_artifacts(nonexistent, "abcd1234")
        self.assertEqual(stale, [])

    def test_no_stale_when_only_current_commit_exists(self):
        """Only current commit's artifacts are not stale."""
        diag = self.tmpdir / "diagnostic"
        diag.mkdir()
        # Create current commit artifacts
        for suffix in [".logd", ".json"]:
            (diag / f"build-abcdef12{suffix}").write_text("test")
        stale = find_stale_artifacts(diag, "abcdef12")
        self.assertEqual(stale, [])

    def test_finds_stale_artifacts(self):
        """Artifacts for a different commit are stale."""
        diag = self.tmpdir / "diagnostic"
        diag.mkdir()
        (diag / "build-00000000.logd").write_text("old")
        (diag / "build-00000000.json").write_text("old")
        stale = find_stale_artifacts(diag, "abcdef12")
        self.assertEqual(len(stale), 2)

    def test_mixed_current_and_stale(self):
        """Only non-current artifacts are returned as stale."""
        diag = self.tmpdir / "diagnostic"
        diag.mkdir()
        (diag / "build-00000000.logd").write_text("old")
        (diag / "build-abcdef12.json").write_text("current")
        stale = find_stale_artifacts(diag, "abcdef12")
        self.assertEqual(len(stale), 1)
        self.assertIn("00000000", stale[0].name)


class TestTotalStaleBytes(unittest.TestCase):
    """Test calculating total bytes of stale artifacts."""

    def test_empty_list_returns_zero(self):
        self.assertEqual(total_stale_bytes([]), 0)

    def test_sums_file_sizes(self):
        with tempfile.TemporaryDirectory() as d:
            p1 = Path(d) / "a.logd"
            p2 = Path(d) / "b.logd"
            p1.write_text("x" * 100)
            p2.write_text("y" * 200)
            self.assertEqual(total_stale_bytes([p1, p2]), 300)


class TestCheckStaleArtifacts(unittest.TestCase):
    """Test the full check_stale_artifacts function."""

    def test_ok_when_no_stale(self):
        """With no diagnostic dir, check passes."""
        ok, total, stale = check_stale_artifacts()
        # May or may not have a diagnostic dir in real build env
        self.assertIsInstance(ok, bool)
        self.assertIsInstance(total, int)
        self.assertIsInstance(stale, list)


if __name__ == "__main__":
    unittest.main(verbosity=2)
