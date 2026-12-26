#!/usr/bin/env python3
"""Integration tests for importing the original Kenpachi RAR into MUGEN."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from import_kenpachi import ImportError as KenpachiImportError
from import_kenpachi import add_to_roster, import_kenpachi, validate_installation


def make_fake_mugen(root: Path) -> None:
    (root / "mugen.exe").write_bytes(b"MZ" + b"\0" * 62)
    select = root / "data" / "mugen1" / "select.def"
    select.parent.mkdir(parents=True, exist_ok=True)
    select.write_text(
        "[Characters]\nkfm, stages/kfm.def\nTenshi/kfm.def, stages/kfm.def\n\n"
        "[ExtraStages]\nstages/stage0-720.def\n",
        encoding="utf-8",
    )
    (root / "chars" / "KFM").mkdir(parents=True)


class KenpachiImportTests(unittest.TestCase):
    def test_original_archive_imports_as_separate_character(self) -> None:
        archive = ROOT / "Kenpachi.rar"
        self.assertTrue(archive.is_file(), "Kenpachi.rar must remain in the repository")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "MUGEN"
            root.mkdir()
            make_fake_mugen(root)

            destination, changed = import_kenpachi(root, archive)

            self.assertTrue(changed)
            self.assertTrue((destination / "Kenpachi.def").is_file())
            self.assertTrue((destination / "Kenpachi.sff").is_file())
            self.assertTrue((destination / "Kenpachi.air").is_file())
            self.assertTrue((destination / "Kenpachi.cns").is_file())
            self.assertTrue((destination / "Bleach.cns").is_file())
            self.assertTrue((destination / "ken.snd").is_file())
            self.assertTrue((destination / "kenpachipal.act").is_file())
            select = (root / "data" / "mugen1" / "select.def").read_text(encoding="utf-8")
            self.assertIn("Kenpachi/Kenpachi.def", select)
            self.assertIn("Tenshi/kfm.def", select)
            validate_installation(root)

    def test_existing_kenpachi_folder_is_never_overwritten(self) -> None:
        archive = ROOT / "Kenpachi.rar"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "MUGEN"
            root.mkdir()
            make_fake_mugen(root)
            existing = root / "chars" / "Kenpachi"
            existing.mkdir()
            sentinel = existing / "keep-this.txt"
            sentinel.write_text("existing content", encoding="utf-8")

            with self.assertRaises(KenpachiImportError):
                import_kenpachi(root, archive)

            self.assertEqual(sentinel.read_text(encoding="utf-8"), "existing content")
            select = (root / "data" / "mugen1" / "select.def").read_text(encoding="utf-8")
            self.assertNotIn("Kenpachi/Kenpachi.def", select)

    def test_roster_entry_is_not_duplicated(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            select = Path(temp) / "select.def"
            select.write_text("[Characters]\nKenpachi/Kenpachi.def\n[ExtraStages]\n", encoding="utf-8")
            self.assertFalse(add_to_roster(select))
            self.assertEqual(select.read_text(encoding="utf-8").count("Kenpachi/Kenpachi.def"), 1)

    def test_invalid_mugen_root_is_rejected(self) -> None:
        archive = ROOT / "Kenpachi.rar"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(KenpachiImportError):
                import_kenpachi(root, archive)


if __name__ == "__main__":
    unittest.main(verbosity=2)
