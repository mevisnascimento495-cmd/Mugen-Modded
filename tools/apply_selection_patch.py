#!/usr/bin/env python3
"""Apply the Seirei Ken MUGEN selection-list patch to a local MUGEN 1.0 folder."""
from pathlib import Path
import argparse
import shutil
import sys

ROSTER = "; MUGEN 1.0 - character list for Seirei Ken project\n[Characters]\nkfm, stages/kfm.def\nTenshi/kfm.def, stages/kfm.def\n\n[ExtraStages]\nstages/stage0-720.def\n\n[Options]\narcade.maxmatches = 6,1,1,0,0,0,0,0,0,0\nteam.maxmatches = 4,1,1,0,0,0,0,0,0,0\n"

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mugen_dir", help="Folder that contains mugen.exe and the data/ and chars/ folders")
    args = parser.parse_args()
    root = Path(args.mugen_dir).expanduser().resolve()

    required = [root / "chars" / "Tenshi" / "kfm.def", root / "data" / "mugen1" / "system.def"]
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        print("MUGEN folder not recognized; missing:\\n" + "\\n".join(missing), file=sys.stderr)
        return 2

    targets = [
        root / "select.def",
        root / "data" / "select.def",
        root / "data" / "kfm" / "select.def",
        root / "data" / "mugen1" / "select.def",
    ]
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            backup = target.with_suffix(target.suffix + ".bak")
            if not backup.exists():
                shutil.copy2(target, backup)
        target.write_text(ROSTER, encoding="ascii")
        print("Updated:", target)

    print("Done. The roster now contains KFM and Tenshi; KFM720 is omitted for this diagnostic build.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
