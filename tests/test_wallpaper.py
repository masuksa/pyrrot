"""
This module test the module lib.wallpaper for errors. It uses pytest, and will
be run as part of a coverage run -m pytest --junitxml=report.xml for instance.
"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from pyrrot_wallpaper import main


class TestWallpaper(unittest.TestCase):
    """
    This is the class to test the functions of the module lib.wallpaper.
    """

    def validate(self, filename):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), \
                patch("pyrrot_wallpaper.WallpaperConfig") as config, \
                patch("pyrrot_wallpaper.WallpaperSetter") as setter:
            status = main(["--validate", str(filename)])
        config.assert_not_called()
        setter.assert_not_called()
        return status, out.getvalue(), err.getvalue()

    def test_validate_relative_image_path(self):
        status, out, err = self.validate("tests/res/valid_infofile.json")
        self.assertEqual(status, 0)
        self.assertIn("valid_infofile.json", out)
        self.assertEqual(err, "")

    def test_validate_reports_invalid_metadata(self):
        for name in ("invalid_json.json", "invalid_no_picture.json",
                     "invalid_miss_image_name.json", "invalid_no_file_defined.json",
                     "invalid_image_file.json", "missing.json"):
            with self.subTest(name=name):
                status, out, err = self.validate(Path("tests/res") / name)
                self.assertEqual(status, 1)
                self.assertEqual(out, "")
                self.assertIn(name, err)

    def test_validate_checks_every_entry(self):
        with tempfile.TemporaryDirectory() as directory:
            info = Path(directory) / "infos.json"
            (info.parent / "first.png").touch()
            first = {"name": "First", "file": "first.png"}
            for second in (None, {"name": "Second", "file": None},
                           {"name": "Second", "file": "."},
                           {"name": "Second", "file": "missing.png"}):
                with self.subTest(second=second):
                    info.write_text(json.dumps([first, second]), encoding="utf-8")
                    status, _, err = self.validate(info)
                    self.assertEqual(status, 1)
                    self.assertIn("infos.json", err)

