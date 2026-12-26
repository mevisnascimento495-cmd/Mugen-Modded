#!/usr/bin/env python3
"""Patch the KFM-based Tenshi template with Seirei Ken's life-phase tracker.

Usage:
    python apply_tenshi_phase_patch.py /path/to/mugen

The script edits only chars/Tenshi/kfm.def and chars/Tenshi/kfm.cns.
It creates one-time .seireiken.bak backups before changing either file.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

PHASE_MARKER = "; Seirei Ken - Tenshi phase controller for MUGEN 1.0"

PHASE_BLOCK = r"""; Seirei Ken - Tenshi phase controller for MUGEN 1.0
; Append this block to chars/Tenshi/kfm.cns using the companion patch script.
;
; Integer variable allocation:
;   var(10) = combat phase: 0 normal, 1 tentacles, 2 spirit sword, 3 World Slash threshold reached
;   var(11) = reserved for the one-use World Slash execution lock (implemented with the cinematic move)
;
; The controller tracks thresholds only. It does not yet change animations or execute attacks;
; those require Tenshi's original sprites, AIR animations and dedicated attack states.

[Statedef -2]

; Reset the phase tracker between rounds.
[State -2, Reset phase]
type = VarSet
trigger1 = RoundState = 0
v = 10
value = 0

; Phase 1: awaken four dark-purple tentacles at 50% life.
[State -2, Tentacle phase]
type = VarSet
triggerall = RoundState = 2
triggerall = var(10) = 0
trigger1 = Life <= LifeMax * 0.5
v = 10
value = 1

; Phase 2: retract the tentacles and draw the spirit sword at 30% life.
; This controller runs after Phase 1, so a large hit can advance directly to Phase 2.
[State -2, Spirit sword phase]
type = VarSet
triggerall = RoundState = 2
triggerall = var(10) < 2
trigger1 = Life <= LifeMax * 0.3
v = 10
value = 2

; Phase 3: World Slash threshold at 1% life, while Tenshi is still alive.
; The actual cinematic attack and the var(11) one-use lock will be added with its animation/state.
[State -2, World Slash threshold]
type = VarSet
triggerall = RoundState = 2
triggerall = var(10) < 3
trigger1 = Life > 0
trigger1 = Life <= LifeMax * 0.01
v = 10
value = 3
"""


def backup_once(path: Path) -> None:
    backup = path.with_name(path.name + ".seireiken.bak")
    if not backup.exists():
        shutil.copy2(path, backup)


def patch_def(path: Path) -> bool:
    raw = path.read_bytes()
    bom = raw.startswith(bytes.fromhex("efbbbf"))
    text = raw.decode("utf-8-sig")
    new_text, name_count = re.subn(r'(?m)^name\s*=\s*"[^"]*"', 'name = "Tenshi"', text, count=1)
    new_text, display_count = re.subn(r'(?m)^displayname\s*=\s*"[^"]*"', 'displayname = "Tenshi"', new_text, count=1)
    if name_count != 1 or display_count != 1:
        raise ValueError(f"Could not locate both name/displayname settings in {path}")
    if new_text == text:
        return False
    backup_once(path)
    path.write_bytes((bytes.fromhex("efbbbf") if bom else b"") + new_text.encode("utf-8"))
    return True


def patch_cns(path: Path) -> bool:
    """Add the phase controllers to -2, merging with an existing section safely."""
    raw = path.read_bytes()
    bom = raw.startswith(bytes.fromhex("efbbbf"))
    text = raw.decode("utf-8-sig")
    if PHASE_MARKER in text:
        return False

    section_match = re.search(r"(?im)^\s*\[Statedef\s+-2\s*\]\s*$", text)
    if section_match:
        # A character can already define its own -2 state. MUGEN must not receive
        # a second [Statedef -2], so append only the controller's State blocks
        # before the next Statedef section.
        next_section = re.search(
            r"(?im)^\s*\[Statedef\s+[^\]]+\]\s*$",
            text[section_match.end():],
        )
        insert_at = section_match.end() + (next_section.start() if next_section else len(text[section_match.end():]))
        controller_header = PHASE_BLOCK.split("[Statedef -2]", 1)[0].strip()
        state_blocks = PHASE_BLOCK.split("[Statedef -2]", 1)[1].strip()
        before, after = text[:insert_at], text[insert_at:]
        separator = "\n" if before.endswith("\n") else "\n\n"
        patched = before + separator + controller_header + "\n\n" + state_blocks + "\n" + after
    else:
        separator = "\n" if text.endswith("\n") else "\n\n"
        patched = text + separator + PHASE_BLOCK + "\n"

    backup_once(path)
    path.write_bytes((bytes.fromhex("efbbbf") if bom else b"") + patched.encode("utf-8"))
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mugen_dir", help="MUGEN folder containing mugen.exe and chars/Tenshi")
    args = parser.parse_args()
    root = Path(args.mugen_dir).expanduser().resolve()
    if not (root / "mugen.exe").is_file():
        print(f"Not a MUGEN root (mugen.exe not found): {root}", file=sys.stderr)
        return 2

    def_file = root / "chars" / "Tenshi" / "kfm.def"
    cns_file = root / "chars" / "Tenshi" / "kfm.cns"
    missing = [str(p) for p in (def_file, cns_file) if not p.is_file()]
    if missing:
        print("Missing Tenshi template files:\n" + "\n".join(missing), file=sys.stderr)
        return 2

    try:
        def_changed = patch_def(def_file)
        cns_changed = patch_cns(cns_file)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Patch aborted: {exc}", file=sys.stderr)
        return 1

    print("Tenshi DEF identity:", "updated" if def_changed else "already correct")
    print("Tenshi phase controller:", "added" if cns_changed else "already present")
    print("Backups use the suffix .seireiken.bak")
    print("Note: phases are tracked in var(10); original sprites and attack animations are still placeholders.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
