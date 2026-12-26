#!/usr/bin/env python3
from __future__ import annotations
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from apply_tenshi_combat_patch import MARKER, patch_cmd, patch_cns


class TenshiCombatPatchTests(unittest.TestCase):
    def test_cmd_adds_two_phase_commands_and_state_entries(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "kfm.cmd"
            path.write_text(
                '[Command]\nname = "old"\ncommand = a\n\n'
                '[Remap]\nx = x\n\n[Statedef -1]\n'
                '[State -1, Existing]\ntype = ChangeState\nvalue = 200\n',
                encoding="utf-8",
            )
            self.assertTrue(patch_cmd(path))
            text = path.read_text(encoding="utf-8")
            self.assertIn('name = "Tenshi_Tentacle"', text)
            self.assertIn('name = "Tenshi_SpiritWave"', text)
            self.assertIn('value = 1600', text)
            self.assertIn('value = 1610', text)
            self.assertEqual(text.count(MARKER), 1)
            self.assertFalse(patch_cmd(path))
            self.assertEqual(text, path.read_text(encoding="utf-8"))

    def test_cns_requires_phase_tracker_and_installs_moves_once(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "kfm.cns"
            path.write_text(
                '[Statedef 0]\ntype = S\n\n'
                '[Statedef -2]\n'
                '[State -2, phase]\ntype = VarSet\nv = 10\nvalue = 1\n\n'
                '[Statedef 3051]\ntype = S\n',
                encoding="utf-8",
            )
            self.assertTrue(patch_cns(path))
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count('[Statedef -2]'), 1)
            for state in (1600, 1610, 1620):
                self.assertEqual(text.count(f'[Statedef {state}]'), 1)
            self.assertIn('value = 1620', text)
            self.assertIn('v = 11', text)
            self.assertEqual(text.count(MARKER), 1)
            self.assertFalse(patch_cns(path))

    def test_cns_rejects_state_collision(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "kfm.cns"
            path.write_text(
                '[Statedef -2]\n[Statedef 1600]\ntype = S\n',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, '1600'):
                patch_cns(path)

    def test_cns_preserves_utf8_bom(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "kfm.cns"
            path.write_bytes(b'\xef\xbb\xbf[Statedef -2]\n')
            patch_cns(path)
            self.assertTrue(path.read_bytes().startswith(b'\xef\xbb\xbf'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
