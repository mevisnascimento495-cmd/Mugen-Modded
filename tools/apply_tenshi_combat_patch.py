#!/usr/bin/env python3
"""Install Tenshi's first playable combat kit into a KFM-derived MUGEN 1.0 character.

This intentionally reuses verified KFM animation actions as temporary art. The states,
input bindings, hitboxes, phase gates and once-per-round finisher are Tenshi-specific.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

MARKER = "; Seirei Ken - Tenshi combat pack for MUGEN 1.0"

COMMANDS = '''; Seirei Ken - Tenshi combat inputs (temporary KFM animation set)
[Command]
name = "Tenshi_Tentacle"
command = ~D, DF, F, x
time = 18
buffer.time = 2

[Command]
name = "Tenshi_SpiritWave"
command = ~D, DB, B, y
time = 18
buffer.time = 2
'''

STATE_ENTRIES = '''
; Seirei Ken - Tenshi phase-gated specials
[State -1, Tenshi Tentacle Drive]
type = ChangeState
value = 1600
triggerall = var(10) = 1
triggerall = command = "Tenshi_Tentacle"
triggerall = statetype != A
trigger1 = ctrl
trigger2 = movecontact
trigger2 = (stateno = [200,299]) || (stateno = [400,499])

[State -1, Tenshi Spirit Wave]
type = ChangeState
value = 1610
triggerall = var(10) = 2
triggerall = command = "Tenshi_SpiritWave"
triggerall = power >= 250
triggerall = statetype != A
trigger1 = ctrl
trigger2 = movecontact
trigger2 = (stateno = [200,299]) || (stateno = [400,499])
'''

PHASE_CONTROLLERS = '''
; Reset the one-use finisher lock at the start of each round.
[State -2, Reset finisher lock]
type = VarSet
trigger1 = RoundState = 0
v = 11
value = 0

; The 1% life threshold triggers this energy finisher once per round.
[State -2, Final Spirit Pulse auto-start]
type = ChangeState
triggerall = RoundState = 2
triggerall = var(10) = 3
triggerall = var(11) = 0
trigger1 = Life > 0
value = 1620
ctrl = 0
'''

MOVE_STATES = '''
; ============================================================================
; Tenshi — phase-one technique: Tentacle Drive
; Placeholder animation 1200 is from KFM; the combat state and hit data are new.
[Statedef 1600]
type = S
movetype = A
physics = S
anim = 1200
ctrl = 0
velset = 0,0
juggle = 5
poweradd = 20
sprpriority = 2

[State 1600, Hit]
type = HitDef
trigger1 = Time = 7
attr = S, SA
damage = 72, 8
animtype = Medium
guardflag = MA
hitflag = MAF
priority = 4, Hit
pausetime = 11,12
sparkno = 1
sparkxy = -10,-60
hitsound = 5,2
guardsound = 6,0
ground.type = High
ground.slidetime = 12
ground.hittime = 16
ground.velocity = -6
air.velocity = -3,-5

[State 1600, Impact shake]
type = EnvShake
trigger1 = Time = 7
time = 8
freq = 90
ampl = -3

[State 1600, Return]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

; ============================================================================
; Tenshi — phase-two technique: Spirit Wave
; Placeholder animation 1210 is from KFM; this is a phase-gated special move.
[Statedef 1610]
type = S
movetype = A
physics = S
anim = 1210
ctrl = 0
velset = 0,0
juggle = 6
poweradd = -250
sprpriority = 2

[State 1610, Spirit flash]
type = PalFX
trigger1 = Time = 0
time = 18
add = 35, 20, 55
mul = 256, 256, 256

[State 1610, Hit]
type = HitDef
trigger1 = AnimElem = 4
attr = S, SA
damage = 112, 12
animtype = Hard
guardflag = MA
hitflag = MAF
priority = 5, Hit
pausetime = 14,15
sparkno = 1
sparkxy = -10,-60
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 15
ground.hittime = 20
ground.velocity = -8,-2
air.velocity = -5,-5
fall = 1

[State 1610, Impact shake]
type = EnvShake
trigger1 = AnimElem = 4
time = 12
freq = 100
ampl = -4

[State 1610, Return]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

; ============================================================================
; Tenshi — one-use Final Spirit Pulse finisher.
; Uses temporary KFM action 1020 until original Tenshi sprites are integrated.
[Statedef 1620]
type = S
movetype = A
physics = N
anim = 1020
ctrl = 0
velset = 0,0
juggle = 15
sprpriority = 2

[State 1620, Lock this round]
type = VarSet
trigger1 = Time = 0
v = 11
value = 1

[State 1620, Cinematic flash]
type = PalFX
trigger1 = Time = 0
time = 30
add = 80, 80, 110
mul = 256, 256, 256

[State 1620, Brief protection]
type = NotHitBy
trigger1 = Time < 30
value = SCA
time = 1

[State 1620, Finisher]
type = HitDef
trigger1 = Time = 16
attr = S, HA
damage = 260, 20
animtype = DiagUp
guardflag = MA
hitflag = MAF
priority = 7, Hit
pausetime = 24,24
sparkno = 1
sparkxy = -10,-60
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 20
ground.hittime = 30
ground.velocity = -10,-5
air.velocity = -8,-7
fall = 1

[State 1620, Cinematic impact]
type = EnvShake
trigger1 = Time = 16
time = 28
freq = 120
ampl = -6

[State 1620, Return]
type = ChangeState
trigger1 = Time >= 48
trigger2 = AnimTime = 0
value = 0
ctrl = 1
'''


def _decode(path: Path) -> tuple[str, bool]:
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    return raw.decode("utf-8-sig"), bom


def _write_backup(path: Path, text: str, bom: bool) -> None:
    backup = path.with_name(path.name + ".seireiken.bak")
    if path.exists() and not backup.exists():
        shutil.copy2(path, backup)
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + text.replace("\r\n", "\n").encode("utf-8"))


def patch_cmd(path: Path) -> bool:
    text, bom = _decode(path)
    if MARKER in text:
        return False

    remap = re.search(r"(?im)^\s*\[Remap\]\s*$", text)
    if not remap:
        raise ValueError(f"Could not find [Remap] in {path}; refusing to guess where commands belong")
    text = text[:remap.start()] + COMMANDS + "\n" + text[remap.start():]

    state = re.search(r"(?im)^\s*\[Statedef\s+-1\s*\]\s*$", text)
    if not state:
        raise ValueError(f"Could not find [Statedef -1] in {path}")
    insert_at = state.end()
    text = text[:insert_at] + "\n" + STATE_ENTRIES + text[insert_at:]
    text = text.replace("; Seirei Ken - Tenshi combat inputs (temporary KFM animation set)", MARKER, 1)
    _write_backup(path, text, bom)
    return True


def patch_cns(path: Path) -> bool:
    text, bom = _decode(path)
    if MARKER in text:
        return False

    if not re.search(r"(?im)^\s*\[Statedef\s+-2\s*\]\s*$", text):
        raise ValueError("The phase controller must be installed before the combat patch")

    occupied = set(int(n) for n in re.findall(r"(?im)^\s*\[Statedef\s+(\d+)\s*\]", text))
    conflicts = sorted(occupied.intersection({1600, 1610, 1620}))
    if conflicts:
        raise ValueError("Tenshi combat state IDs already exist: " + ", ".join(map(str, conflicts)))

    phase = re.search(r"(?im)^\s*\[Statedef\s+-2\s*\]\s*$", text)
    assert phase is not None
    following = re.search(r"(?im)^\s*\[Statedef\s+[^\]]+\]\s*$", text[phase.end():])
    insert_at = phase.end() + following.start() if following else len(text)
    text = text[:insert_at] + "\n" + PHASE_CONTROLLERS + text[insert_at:]
    text = text.rstrip() + "\n\n" + MOVE_STATES.strip() + "\n"
    text = text.replace(
        "; Reset the one-use finisher lock at the start of each round.",
        MARKER + "\n; Reset the one-use finisher lock at the start of each round.",
        1,
    )
    _write_backup(path, text, bom)
    return True


def apply(mugen_dir: Path) -> tuple[bool, bool]:
    root = mugen_dir.expanduser().resolve()
    cmd = root / "chars" / "Tenshi" / "kfm.cmd"
    cns = root / "chars" / "Tenshi" / "kfm.cns"
    missing = [str(p) for p in (cmd, cns) if not p.is_file()]
    if missing:
        raise FileNotFoundError("Missing Tenshi template files: " + ", ".join(missing))
    cns_changed = patch_cns(cns)
    cmd_changed = patch_cmd(cmd)
    return cns_changed, cmd_changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mugen_dir", help="MUGEN folder containing chars/Tenshi/kfm.cmd and kfm.cns")
    args = parser.parse_args()
    try:
        cns_changed, cmd_changed = apply(Path(args.mugen_dir))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Combat patch failed: {exc}", file=sys.stderr)
        return 1
    print("Tenshi combat CNS:", "installed" if cns_changed else "already installed")
    print("Tenshi combat inputs:", "installed" if cmd_changed else "already installed")
    print("Note: combat states use KFM animation art as temporary placeholders.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
