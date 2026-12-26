#!/usr/bin/env python3
"""Regression tests for the Seirei Ken MUGEN installer and phase patch."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from apply_tenshi_phase_patch import PHASE_MARKER, patch_cns, patch_def
from install_tenshi import (
    active_select_file,
    add_tenshi_to_roster,
    copy_missing_template_files,
)


class TenshiPatchTests(unittest.TestCase):
    def test_def_identity_and_backup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kfm.def"
            original = (
                "\ufeff[Info]\nname = \"Kung Fu Man\"\n"
                "displayname = \"KFM\"\n"
            )
            path.write_text(original, encoding="utf-8")
            self.assertTrue(patch_def(path))
            result = path.read_text(encoding="utf-8-sig")
            self.assertIn('name = "Tenshi"', result)
            self.assertIn('displayname = "Tenshi"', result)
            self.assertTrue(path.with_name("kfm.def.seireiken.bak").exists())
            self.assertFalse(patch_def(path))

    def test_phase_controller_appends_when_minus_two_is_absent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kfm.cns"
            path.write_text("[Statedef 0]\ntype = S\n", encoding="utf-8")
            self.assertTrue(patch_cns(path))
            result = path.read_text(encoding="utf-8")
            self.assertEqual(result.count("[Statedef -2]"), 1)
            self.assertIn(PHASE_MARKER, result)
            self.assertFalse(patch_cns(path))

    def test_phase_controller_merges_existing_minus_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kfm.cns"
            path.write_text(
                "[Statedef -2]\n"
                "[State -2, Existing]\ntype = VarSet\nv = 9\nvalue = 1\n\n"
                "[Statedef 0]\ntype = S\n",
                encoding="utf-8",
            )
            self.assertTrue(patch_cns(path))
            result = path.read_text(encoding="utf-8")
            self.assertEqual(result.count("[Statedef -2]"), 1)
            self.assertIn("[State -2, Existing]", result)
            self.assertIn("[State -2, Tentacle phase]", result)
            self.assertLess(result.index("[State -2, World Slash threshold]"),
                            result.index("[Statedef 0]"))

    def test_phase_patch_preserves_utf8_bom(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kfm.cns"
            path.write_bytes(b"\xef\xbb\xbf[Statedef 0]\ntype = S\n")
            patch_cns(path)
            self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))


class InstallerTests(unittest.TestCase):
    def test_copy_only_missing_template_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "KFM"
            dest = root / "Tenshi"
            (source / "sub").mkdir(parents=True)
            (source / "kfm.def").write_text("source def", encoding="utf-8")
            (source / "sub" / "kfm.cns").write_text("source cns", encoding="utf-8")
            dest.mkdir()
            (dest / "kfm.def").write_text("custom def", encoding="utf-8")

            copied = copy_missing_template_files(source, dest)
            self.assertEqual(copied, 1)
            self.assertEqual((dest / "kfm.def").read_text(encoding="utf-8"), "custom def")
            self.assertEqual((dest / "sub" / "kfm.cns").read_text(encoding="utf-8"), "source cns")

    def test_active_select_path_uses_motif_and_select_entry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            motif = root / "data" / "mugen1"
            motif.mkdir(parents=True)
            (root / "data" / "mugen.cfg").write_text(
                "[Options]\nmotif = data/mugen1/system.def\n",
                encoding="utf-8",
            )
            (motif / "system.def").write_text(
                "[Files]\nselect = roster/custom-select.def\n",
                encoding="utf-8",
            )
            expected = motif / "roster" / "custom-select.def"
            self.assertEqual(active_select_file(root), expected.resolve())

    def test_roster_addition_preserves_existing_characters_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "select.def"
            original = (
                "[Characters]\nKFM, stages/kfm.def\nAnotherFighter/Another.def\n\n"
                "[ExtraStages]\nstages/stage0-720.def\n"
            )
            path.write_text(original, encoding="utf-8")
            self.assertTrue(add_tenshi_to_roster(path))
            result = path.read_text(encoding="utf-8")
            self.assertIn("AnotherFighter/Another.def", result)
            self.assertIn("Tenshi/kfm.def, stages/kfm.def", result)
            self.assertIn("[ExtraStages]", result)
            self.assertFalse(add_tenshi_to_roster(path))
            self.assertEqual(result, path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
