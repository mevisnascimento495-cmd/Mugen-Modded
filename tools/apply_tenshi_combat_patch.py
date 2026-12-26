#!/usr/bin/env python3
"""Install Tenshi's phase-gated, unarmed combat techniques for MUGEN 1.0."""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

CNS_MARKER = "; Seirei Ken - Tenshi unarmed combat states (MUGEN 1.0)"
CMD_MARKER = "; Seirei Ken - Tenshi combat commands (MUGEN 1.0)"
STATE_IDS = (2500, 2515, 2520, 2530)
COMMAND_NAMES = ("TenshiQCFZ", "TenshiQCBZ")

RUNTIME = r"""; Phase palette changes only when var(10) changes.
; var(13) stores the last phase whose base tint was applied.
[State -2, Reset phase palette memory]
type = VarSet
trigger1 = RoundState = 0
v = 13
value = -1

[State -2, Normal phase palette]
type = PalFX
triggerall = RoundState = 2
trigger1 = var(10) = 0
trigger1 = var(13) != 0
time = -1
add = 0,0,0
mul = 256,256,256

[State -2, Awakened phase palette]
type = PalFX
triggerall = RoundState = 2
trigger1 = var(10) = 1
trigger1 = var(13) != 1
time = -1
add = 16,0,38
mul = 256,246,256

[State -2, Advanced phase palette]
type = PalFX
triggerall = RoundState = 2
trigger1 = var(10) = 2
trigger1 = var(13) != 2
time = -1
add = 35,26,68
mul = 256,256,256

[State -2, Final threshold palette]
type = PalFX
triggerall = RoundState = 2
trigger1 = var(10) = 3
trigger1 = var(13) != 3
time = -1
add = 70,48,110
mul = 256,246,256

[State -2, Remember current phase palette]
type = VarSet
triggerall = RoundState = 2
trigger1 = var(13) != var(10)
v = 13
value = var(10)
"""

STATES = r"""; Seirei Ken - Tenshi unarmed combat states (MUGEN 1.0)
; Temporary art reuses KFM actions 1400, 1410 and 1420.

[Statedef 2500]
type = S
movetype = A
physics = N
anim = 1400
ctrl = 0
velset = 0,0
juggle = 4
poweradd = 35
sprpriority = 2

[State 2500, Violet impact]
type = PalFX
trigger1 = Time = 0
time = 18
add = 28,0,64
sinadd = 24,0,60,6

[State 2500, Afterimage]
type = AfterImage
trigger1 = Time = 0
time = 18
length = 6
palcolor = 0
palbright = 20,0,45
palcontrast = 180,80,220
paladd = 12,0,42
palmul = .82,.58,1.0
timegap = 1
framegap = 2
trans = add

[State 2500, Palm impact]
type = HitDef
trigger1 = Time = 0
attr = S, SA
hitflag = MAF
guardflag = MA
priority = 5, Hit
damage = 72,10
pausetime = 9,10
sparkno = F6
guard.sparkno = F40
sparkxy = -10,-55
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 12
ground.hittime = 16
ground.velocity = -5,-2
air.velocity = -4,-3
fall = 0

[State 2500, Recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

[Statedef 2515]
type = S
movetype = A
physics = N
anim = 1410
ctrl = 0
velset = 0,0
juggle = 4
poweradd = 45
sprpriority = 2

[State 2515, Forward drive]
type = VelSet
trigger1 = AnimElem = 3
x = 6

[State 2515, Palm combo hit]
type = HitDef
trigger1 = Time = 0
attr = S, SA
hitflag = MAF
guardflag = MA
priority = 6, Hit
damage = 96,14
pausetime = 10,11
sparkno = F6
guard.sparkno = F40
sparkxy = -10,-55
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 15
ground.hittime = 19
ground.velocity = -6,-3
air.velocity = -5,-3
fall = 1

[State 2515, Recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

[Statedef 2520]
type = S
movetype = A
physics = N
anim = 1420
ctrl = 0
velset = 0,0
juggle = 6
poweradd = 55
sprpriority = 2

[State 2520, Violet afterimage]
type = AfterImage
trigger1 = Time = 0
time = 20
length = 7
palcolor = 0
palbright = 36,28,70
palcontrast = 210,180,256
paladd = 30,18,60
palmul = .9,.82,1.0
timegap = 1
framegap = 2
trans = add

[State 2520, First impact]
type = HitDef
trigger1 = AnimElemTime(4) = -2
attr = S, SA
hitflag = MAF
guardflag = MA
priority = 6, Hit
damage = 78,12
pausetime = 9,10
sparkno = F6
guard.sparkno = F40
sparkxy = -10,-50
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 12
ground.hittime = 17
ground.velocity = -5,-2
air.velocity = -4,-3
fall = 1

[State 2520, Second impact]
type = HitDef
trigger1 = AnimElem = 4
attr = S, SA
hitflag = MAF
guardflag = MA
priority = 6, Hit
damage = 92,14
pausetime = 10,12
sparkno = F6
guard.sparkno = F40
sparkxy = -10,-55
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 16
ground.hittime = 20
ground.velocity = -6,-3
air.velocity = -5,-3
fall = 1

[State 2520, Recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

[Statedef 2530]
type = S
movetype = A
physics = N
anim = 1420
ctrl = 0
velset = 0,0
juggle = 6
poweradd = -300
sprpriority = 2

[State 2530, Charged palette]
type = PalFX
trigger1 = Time = 0
time = 22
add = 70,62,120
sinadd = 70,62,120,5

[State 2530, Charged afterimage]
type = AfterImage
trigger1 = Time = 0
time = 22
length = 8
palcolor = 0
palbright = 55,45,100
palcontrast = 230,210,256
paladd = 42,30,90
palmul = .92,.86,1.0
timegap = 1
framegap = 2
trans = add

[State 2530, Super pause]
type = SuperPause
trigger1 = Time = 0
time = 12
movetime = 0
pausemovetime = 0
darken = 1
anim = -1

[State 2530, Finishing impact]
type = HitDef
trigger1 = AnimElemTime(4) = -2
attr = S, HA
hitflag = MAF
guardflag = MA
priority = 7, Hit
damage = 210,25
pausetime = 15,16
sparkno = F6
guard.sparkno = F40
sparkxy = -10,-55
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 20
ground.hittime = 25
ground.velocity = -8,-4
air.velocity = -7,-4
fall = 1
fall.recover = 0
envshake.time = 18
envshake.ampl = 5
envshake.freq = 110

[State 2530, Recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1
"""

COMMAND_DEFINITIONS = r"""; Phase-gated Tenshi unarmed techniques
[Command]
name = "TenshiQCFZ"
command = ~D, DF, F, z
time = 20
buffer.time = 3

[Command]
name = "TenshiQCBZ"
command = ~D, DB, B, z
time = 20
buffer.time = 3
"""

COMMAND_STATES = r"""; Seirei Ken - Tenshi phase-gated combat commands (MUGEN 1.0)
[State -1, Tenshi awakened palm]
type = ChangeState
value = 2500
triggerall = var(10) = 1
triggerall = command = "TenshiQCFZ"
trigger1 = ctrl
trigger1 = statetype != A

[State -1, Tenshi advancing palm combo]
type = ChangeState
value = 2515
triggerall = var(10) = 1
triggerall = command = "TenshiQCBZ"
trigger1 = ctrl
trigger1 = statetype != A

[State -1, Tenshi advanced palm sequence]
type = ChangeState
value = 2520
triggerall = var(10) = 2
triggerall = command = "TenshiQCFZ"
trigger1 = ctrl
trigger1 = statetype != A

[State -1, Tenshi charged finishing palm]
type = ChangeState
value = 2530
triggerall = var(10) = 2
triggerall = command = "TenshiQCBZ"
triggerall = power >= 300
trigger1 = ctrl
trigger1 = statetype != A
"""


def _read(path: Path) -> tuple[str, bool, str]:
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    return text, bom, newline


def _write(path: Path, text: str, bom: bool, newline: str) -> None:
    normalized = text.replace("\r\n", "\n").replace("\n", newline)
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + normalized.encode("utf-8"))


def _backup_once(path: Path) -> None:
    backup = path.with_name(path.name + ".seireiken.bak")
    if path.exists() and not backup.exists():
        shutil.copy2(path, backup)


def _state_ids(text: str) -> set[int]:
    return {int(value) for value in re.findall(r"(?im)^\s*\[Statedef\s+(\d+)\s*\]", text)}


def patch_combat_cns(path: Path) -> bool:
    text, bom, newline = _read(path)
    if CNS_MARKER in text:
        return False
    if not re.search(r"(?im)^\s*\[Statedef\s+-2\s*\]\s*$", text):
        raise ValueError(f"Could not find [Statedef -2] in {path}; install phase tracking first")
    conflicts = sorted(_state_ids(text).intersection(STATE_IDS))
    if conflicts:
        raise ValueError(f"Combat state IDs already exist: {conflicts}")

    phase = re.search(r"(?im)^\s*\[Statedef\s+-2\s*\]\s*$", text)
    assert phase is not None
    following = re.search(r"(?im)^\s*\[Statedef\s+[^\]]+\]\s*$", text[phase.end():])
    insert_at = phase.end() + following.start() if following else len(text)
    text = text[:insert_at] + "\n" + RUNTIME.strip() + "\n" + text[insert_at:]
    separator = "" if text.endswith("\n") else "\n"
    text = text + separator + "\n" + CNS_MARKER + "\n" + STATES.strip() + "\n"

    _backup_once(path)
    _write(path, text, bom, newline)
    return True


def patch_combat_cmd(path: Path) -> bool:
    text, bom, newline = _read(path)
    if CMD_MARKER in text:
        return False
    duplicates = [
        name for name in COMMAND_NAMES
        if re.search(rf"(?im)^\s*name\s*=\s*\"?{re.escape(name)}\"?\s*$", text)
    ]
    if duplicates:
        raise ValueError(f"Combat command names already exist: {duplicates}")
    sections = list(re.finditer(r"(?im)^\s*\[Statedef\s+-1\s*\]\s*$", text))
    if len(sections) != 1:
        raise ValueError(f"Expected exactly one [Statedef -1] in {path}; found {len(sections)}")
    insert_at = sections[0].start()
    text = text[:insert_at] + CMD_MARKER + "\n" + COMMAND_DEFINITIONS.strip() + "\n\n" + text[insert_at:]
    separator = "" if text.endswith("\n") else "\n"
    text += separator + "\n" + COMMAND_STATES.strip() + "\n"
    _backup_once(path)
    _write(path, text, bom, newline)
    return True



def apply(mugen_dir: Path) -> tuple[bool, bool]:
    """Apply the combat patch to the installed chars/Tenshi template."""
    root = mugen_dir.expanduser().resolve()
    cns = root / "chars" / "Tenshi" / "kfm.cns"
    cmd = root / "chars" / "Tenshi" / "kfm.cmd"
    missing = [str(path) for path in (cns, cmd) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing Tenshi combat files: " + ", ".join(missing))
    cns_changed = patch_combat_cns(cns)
    cmd_changed = patch_combat_cmd(cmd)
    return cns_changed, cmd_changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cns", help="Tenshi KFM-derived kfm.cns")
    parser.add_argument("cmd", help="Tenshi KFM-derived kfm.cmd")
    args = parser.parse_args()
    try:
        cns_changed = patch_combat_cns(Path(args.cns))
        cmd_changed = patch_combat_cmd(Path(args.cmd))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Combat patch failed: {exc}", file=sys.stderr)
        return 1
    print("Combat CNS:", "installed" if cns_changed else "already installed")
    print("Combat CMD:", "installed" if cmd_changed else "already installed")
    print("Four phase-gated unarmed techniques were added; original character sprites remain pending.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
