#!/usr/bin/env python3
"""Prepare Tenshi in an Ikemen GO screenpack and include it in the Android APK manifest."""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

from apply_tenshi_phase_patch import patch_cns, patch_def
from apply_tenshi_combat_patch import patch_combat_cns, patch_combat_cmd
from install_tenshi import add_tenshi_to_roster

REQUIRED_ACTIONS = (1400, 1410, 1420)
REQUIRED_STATES = (2500, 2515, 2520, 2530)
REQUIRED_COMMANDS = ("TenshiQCFZ", "TenshiQCBZ")


class PrepareError(RuntimeError):
    """Raised when the Ikemen screenpack cannot host the Tenshi build."""


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def prepare_screenpack(screenpack: Path) -> Path:
    """Copy the KFM template, patch it as Tenshi, and register it in the roster."""
    root = screenpack.expanduser().resolve()
    source = root / "chars" / "kfm"
    destination = root / "chars" / "Tenshi"
    select_file = root / "data" / "select.def"

    required = ("kfm.def", "kfm.cns", "kfm.cmd", "kfm.sff", "kfm.air", "kfm.snd")
    missing = [name for name in required if not (source / name).is_file()]
    if missing:
        raise PrepareError("KFM template is incomplete: " + ", ".join(missing))
    if not select_file.is_file():
        raise PrepareError(f"Screenpack select.def not found: {select_file}")

    air_text = _read_text(source / "kfm.air")
    actions = {int(x) for x in re.findall(r"(?im)^\s*\[Begin Action\s+(\d+)\s*\]", air_text)}
    missing_actions = [str(x) for x in REQUIRED_ACTIONS if x not in actions]
    if missing_actions:
        raise PrepareError("KFM is missing placeholder animations: " + ", ".join(missing_actions))

    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination)

    def_file = destination / "kfm.def"
    cns_file = destination / "kfm.cns"
    cmd_file = destination / "kfm.cmd"

    patch_def(def_file)
    patch_cns(cns_file)
    patch_combat_cns(cns_file)
    patch_combat_cmd(cmd_file)
    add_tenshi_to_roster(select_file)

    def_text = _read_text(def_file)
    cns_text = _read_text(cns_file)
    cmd_text = _read_text(cmd_file)

    if not re.search(r'(?im)^\s*name\s*=\s*"Tenshi"\s*', def_text):
        raise PrepareError("Tenshi identity was not written to kfm.def.")
    missing_states = [str(x) for x in REQUIRED_STATES
                      if not re.search(rf"(?im)^\s*\[Statedef\s+{x}\s*\]", cns_text)]
    missing_commands = [name for name in REQUIRED_COMMANDS
                        if not re.search(rf'(?im)^\s*name\s*=\s*"{re.escape(name)}"\s*$', cmd_text)]
    if missing_states or missing_commands:
        raise PrepareError(
            "Tenshi combat patch is incomplete; missing states "
            + ", ".join(missing_states)
            + "; missing commands "
            + ", ".join(missing_commands)
        )

    roster = _read_text(select_file)
    if not re.search(r"(?im)^\s*Tenshi/kfm\.def\s*,", roster):
        raise PrepareError("Tenshi was not added to data/select.def.")

    return destination


def extend_android_manifest(manifest_path: Path, tenshi_dir: Path) -> list[str]:
    """Append every Tenshi file path to the Android wrapper's assets manifest."""
    if not manifest_path.is_file():
        raise PrepareError(f"Android assets manifest not found: {manifest_path}")
    if not tenshi_dir.is_dir():
        raise PrepareError(f"Tenshi directory not found: {tenshi_dir}")

    original = manifest_path.read_text(encoding="utf-8")
    lines = [line.strip() for line in re.split(r"\s+", original) if line.strip()]
    seen = set(lines)
    added: list[str] = []

    for file_path in sorted(tenshi_dir.rglob("*")):
        if not file_path.is_file() or file_path.name.endswith(".seireiken.bak"):
            continue
        relative = "chars/Tenshi/" + file_path.relative_to(tenshi_dir).as_posix()
        if relative not in seen:
            lines.append(relative)
            seen.add(relative)
            added.append(relative)

    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return added


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screenpack", type=Path, help="Ikemen GO screenpack root")
    parser.add_argument("--manifest", type=Path, help="Optional ikemen-droid assets/manifest.txt")
    args = parser.parse_args()

    try:
        tenshi_dir = prepare_screenpack(args.screenpack)
        print(f"Tenshi prepared at: {tenshi_dir}")
        if args.manifest:
            added = extend_android_manifest(args.manifest, tenshi_dir)
            print(f"Android manifest updated with {len(added)} Tenshi files.")
    except (OSError, UnicodeError, ValueError, PrepareError) as exc:
        parser.exit(2, f"ERROR: {exc}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
