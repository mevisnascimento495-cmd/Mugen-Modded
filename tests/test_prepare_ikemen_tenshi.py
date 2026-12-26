from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from prepare_ikemen_tenshi import PrepareError, extend_android_manifest, prepare_screenpack


def make_screenpack(root: Path) -> tuple[Path, Path]:
    kfm = root / "chars" / "kfm"
    kfm.mkdir(parents=True)
    data = root / "data"
    data.mkdir()
    (kfm / "kfm.def").write_text(
        '[Info]\nname = "Kung Fu Man"\ndisplayname = "Kung Fu Man"\n'
        '[Files]\ncmd = kfm.cmd\ncns = kfm.cns\nsprite = kfm.sff\nanim = kfm.air\nsound = kfm.snd\n',
        encoding="utf-8",
    )
    (kfm / "kfm.cns").write_text("[Statedef 0]\n", encoding="utf-8")
    (kfm / "kfm.cmd").write_text(
        '[Command]\nname = "Existing"\ncommand = x\n\n[Statedef -1]\n',
        encoding="utf-8",
    )
    (kfm / "kfm.air").write_text(
        "[Begin Action 1400]\n0,0,0,0,1\n"
        "[Begin Action 1410]\n0,0,0,0,1\n"
        "[Begin Action 1420]\n0,0,0,0,1\n",
        encoding="utf-8",
    )
    (kfm / "kfm.sff").write_bytes(b"test-sff")
    (kfm / "kfm.snd").write_bytes(b"test-snd")
    (root / "data" / "select.def").write_text(
        "[Characters]\nkfm, stages/kfm.def\n\n[ExtraStages]\n",
        encoding="utf-8",
    )
    return root, data / "select.def"


class PrepareIkemenTenshiTests(unittest.TestCase):
    def test_prepares_character_and_registers_roster_entry(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            make_screenpack(root)
            prepare_screenpack(root)
            tenshi = root / "chars" / "Tenshi"
            self.assertTrue((tenshi / "kfm.sff").is_file())
            self.assertIn('name = "Tenshi"', (tenshi / "kfm.def").read_text())
            cns = (tenshi / "kfm.cns").read_text()
            for state in (2500, 2515, 2520, 2530):
                self.assertIn(f"[Statedef {state}]", cns)
            cmd = (tenshi / "kfm.cmd").read_text()
            self.assertIn('name = "TenshiQCFZ"', cmd)
            self.assertIn('name = "TenshiQCBZ"', cmd)
            self.assertIn("Tenshi/kfm.def, stages/kfm.def", (root / "data" / "select.def").read_text())

    def test_android_manifest_includes_each_character_file_once(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            tenshi = root / "chars" / "Tenshi"
            tenshi.mkdir(parents=True)
            (tenshi / "kfm.def").write_text("test", encoding="utf-8")
            (tenshi / "kfm.cns").write_text("test", encoding="utf-8")
            manifest = root / "manifest.txt"
            manifest.write_text("data/select.def\nfont/\n", encoding="utf-8")
            added = extend_android_manifest(manifest, tenshi)
            self.assertEqual(added, ["chars/Tenshi/kfm.cns", "chars/Tenshi/kfm.def"])
            lines = manifest.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines.count("chars/Tenshi/kfm.def"), 1)
            self.assertEqual(lines.count("chars/Tenshi/kfm.cns"), 1)

    def test_rejects_screenpack_without_kfm_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "chars" / "kfm").mkdir(parents=True)
            with self.assertRaises(PrepareError):
                prepare_screenpack(root)


if __name__ == "__main__":
    unittest.main(verbosity=2)
