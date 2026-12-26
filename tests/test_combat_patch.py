#!/usr/bin/env python3
"""Tests for Tenshi's phase-gated MUGEN combat patch."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from apply_tenshi_combat_patch import patch_combat_cns, patch_combat_cmd


class CombatPatchTests(unittest.TestCase):
    def test_cns_adds_runtime_and_combat_states_idempotently(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kfm.cns"
            path.write_text("[Statedef -2]\n[State -2, phase]\ntype = VarSet\n", encoding="utf-8")
            self.assertTrue(patch_combat_cns(path))
            text = path.read_text(encoding="utf-8")
            self.assertIn("World Slash automatic activation", text)
            self.assertIn("[Statedef 2500]", text)
            self.assertIn("[Statedef 2510]", text)
            self.assertIn("[Statedef 2520]", text)
            self.assertIn("[Statedef 2530]", text)
            self.assertIn("[Statedef 2600]", text)
            self.assertIn("damage = floor(var(12) * 0.5), 0", text)
            self.assertEqual(text.count("[Statedef 2600]"), 1)
            self.assertFalse(patch_combat_cns(path))
            self.assertEqual(text, path.read_text(encoding="utf-8"))

    def test_cmd_adds_commands_before_state_entry_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kfm.cmd"
            path.write_text(
                '[Command]\nname = "x"\ncommand = x\n\n'
                '[Statedef -1]\n[State -1, Existing]\ntype = ChangeState\n',
                encoding="utf-8",
            )
            self.assertTrue(patch_combat_cmd(path))
            text = path.read_text(encoding="utf-8")
            self.assertLess(text.index('[Command]\nname = "TenshiQCFZ"'), text.index("[Statedef -1]"))
            self.assertIn('command = "~D, DF, F, z"', text)
            self.assertIn('command = "~D, DB, B, z"', text)
            self.assertIn("[State -1, Tenshi tentacle thrust]", text)
            self.assertIn("[State -1, Tenshi charged spirit sword]", text)
            self.assertIn("[State -1, Existing]", text)
            self.assertFalse(patch_combat_cmd(path))
            self.assertEqual(text, path.read_text(encoding="utf-8"))

    def test_bom_is_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cns = root / "kfm.cns"
            cmd = root / "kfm.cmd"
            cns.write_bytes(b"\xef\xbb\xbf[Statedef -2]\n")
            cmd.write_bytes(b"\xef\xbb\xbf[Statedef -1]\n")
            patch_combat_cns(cns)
            patch_combat_cmd(cmd)
            self.assertTrue(cns.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertTrue(cmd.read_bytes().startswith(b"\xef\xbb\xbf"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
