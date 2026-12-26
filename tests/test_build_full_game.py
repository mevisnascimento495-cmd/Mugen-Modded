#!/usr/bin/env python3
"""Tests for the full-game MUGEN package builder."""
from __future__ import annotations

import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_full_game import (BuildError, find_engine_root, safe_extract_archive,\n                           validate_engine_root, validate_tenshi_combat)


def make_fake_engine(folder: Path) -> None:
    exe = bytearray(128)
    exe[:2] = b"MZ"
    struct.pack_into("<I", exe, 0x3C, 64)
    exe[64:68] = b"PE\0\0"
    (folder / "mugen.exe").write_bytes(exe)
    (folder / "readme.txt").write_text("M.U.G.E.N\nVersion 1.0\n", encoding="utf-8")
    for directory in ("chars/KFM", "data", "stages", "font"):
        (folder / directory).mkdir(parents=True, exist_ok=True)
    for filename in ("kfm.def", "kfm.cns", "kfm.cmd", "kfm.sff", "kfm.air", "kfm.snd"):
        (folder / "chars/KFM" / filename).write_bytes(b"test")


class FullGameBuilderTests(unittest.TestCase):
    def test_valid_engine_root_is_detected_and_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "MUGEN"
            root.mkdir()
            make_fake_engine(root)
            self.assertEqual(find_engine_root(root), root)
            validate_engine_root(root)

    def test_tenshi_validation_matches_current_four_specials(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            tenshi = Path(temp) / "Tenshi"
            tenshi.mkdir()
            (tenshi / "kfm.cns").write_text(
                "[Statedef 2500]\n[Statedef 2515]\n[Statedef 2520]\n[Statedef 2530]\n",
                encoding="utf-8",
            )
            (tenshi / "kfm.cmd").write_text(
                '[Command]\nname = "TenshiQCFZ"\n'
                '[Command]\nname = "TenshiQCBZ"\n',
                encoding="utf-8",
            )
            validate_tenshi_combat(tenshi)

    def test_tenshi_validation_rejects_missing_current_special(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            tenshi = Path(temp) / "Tenshi"
            tenshi.mkdir()
            (tenshi / "kfm.cns").write_text(
                "[Statedef 2500]\n[Statedef 2515]\n[Statedef 2520]\n",
                encoding="utf-8",
            )
            (tenshi / "kfm.cmd").write_text(
                '[Command]\nname = "TenshiQCFZ"\n',
                encoding="utf-8",
            )
            with self.assertRaises(BuildError):
                validate_tenshi_combat(tenshi)

    def test_rejects_non_mugen_executable(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "mugen.exe").write_bytes(b"not an executable")
            with self.assertRaises(BuildError):
                find_engine_root(root)

    def test_rejects_incomplete_kfm(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            make_fake_engine(root)
            (root / "chars/KFM/kfm.sff").unlink()
            with self.assertRaises(BuildError):
                validate_engine_root(root)

    def test_rejects_zip_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            archive_path = Path(temp) / "bad.zip"
            destination = Path(temp) / "out"
            destination.mkdir()
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("../outside.txt", "unsafe")
            with self.assertRaises(BuildError):
                safe_extract_archive(archive_path, destination)
            self.assertFalse((Path(temp) / "outside.txt").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
