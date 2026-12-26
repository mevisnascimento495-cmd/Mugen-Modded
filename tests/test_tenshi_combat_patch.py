from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from apply_tenshi_combat_patch import patch_combat_cns, patch_combat_cmd


class TenshiCombatPatchTests(unittest.TestCase):
    def fixture(self, root: Path) -> tuple[Path, Path]:
        cns = root / "kfm.cns"
        cmd = root / "kfm.cmd"
        cns.write_text("[Statedef -2]\n[State -2, phase]\ntype = VarSet\n"
                       "trigger1 = 1\nv = 10\nvalue = 0\n\n[Statedef 0]\n",
                       encoding="utf-8")
        cmd.write_text('[Command]\nname = "Existing"\ncommand = x\n\n'
                       '[Statedef -1]\n[State -1, Existing]\ntype = ChangeState\n',
                       encoding="utf-8")
        return cns, cmd

    def test_cns_adds_four_unarmed_states_and_phase_tints_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cns, _ = self.fixture(Path(tmp))
            self.assertTrue(patch_combat_cns(cns))
            text = cns.read_text(encoding="utf-8")
            for state in (2500, 2515, 2520, 2530):
                self.assertEqual(text.count(f"[Statedef {state}]"), 1)
            self.assertIn("Advanced phase palette", text)
            self.assertIn("Remember current phase palette", text)
            self.assertIn("damage = 210,25", text)
            self.assertNotIn("World Slash", text)
            self.assertNotIn("Tendril", text)
            self.assertNotIn("sword", text.casefold())
            self.assertFalse(patch_combat_cns(cns))

    def test_cmd_adds_only_phase_gated_special_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, cmd = self.fixture(Path(tmp))
            self.assertTrue(patch_combat_cmd(cmd))
            text = cmd.read_text(encoding="utf-8")
            self.assertLess(text.index('name = "TenshiQCFZ"'), text.index("[Statedef -1]"))
            self.assertIn('command = ~D, DF, F, z', text)
            self.assertIn('command = ~D, DB, B, z', text)
            self.assertIn('command = "TenshiQCBZ"', text)
            self.assertIn("[State -1, Tenshi charged finishing palm]", text)
            self.assertIn("[State -1, Existing]", text)
            self.assertFalse(patch_combat_cmd(cmd))

    def test_cns_state_conflict_is_rejected_without_partial_write(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cns, _ = self.fixture(Path(tmp))
            cns.write_text(cns.read_text(encoding="utf-8") + "\n[Statedef 2500]\n",
                           encoding="utf-8")
            before = cns.read_bytes()
            with self.assertRaises(ValueError):
                patch_combat_cns(cns)
            self.assertEqual(before, cns.read_bytes())

    def test_cmd_requires_single_state_entry_section(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cmd = Path(tmp) / "kfm.cmd"
            cmd.write_text('[Command]\nname = "x"\ncommand = x\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                patch_combat_cmd(cmd)

    def test_preserves_bom_and_crlf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cns, cmd = self.fixture(Path(tmp))
            cns.write_bytes(b"\xef\xbb\xbf" + cns.read_bytes().replace(b"\n", b"\r\n"))
            cmd.write_bytes(b"\xef\xbb\xbf" + cmd.read_bytes().replace(b"\n", b"\r\n"))
            patch_combat_cns(cns)
            patch_combat_cmd(cmd)
            for path in (cns, cmd):
                data = path.read_bytes()
                self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
                self.assertNotIn(b"\n", data.replace(b"\r\n", b""))


if __name__ == "__main__":
    unittest.main(verbosity=2)
