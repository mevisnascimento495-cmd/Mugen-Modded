#!/usr/bin/env python3
"""Install Tenshi's phase-gated combat states and command bindings for MUGEN 1.0."""
from __future__ import annotations

import shutil
from pathlib import Path

RUNTIME_MARKER = "; Seirei Ken - Tenshi combat runtime (MUGEN 1.0)"
COMBAT_MARKER = "; Seirei Ken - Tenshi combat states (MUGEN 1.0)"
CMD_MARKER = "; Seirei Ken - Tenshi combat commands (MUGEN 1.0)"

RUNTIME_BLOCK = r"""
; Seirei Ken - Tenshi combat runtime (MUGEN 1.0)
; var(11): World Slash one-use lock for this round.
; var(12): opponent life snapshot taken at the start of the round.
[State -2, Reset World Slash lock]
type = VarSet
trigger1 = RoundState = 0
v = 11
value = 0

[State -2, Reset opponent life snapshot]
type = VarSet
trigger1 = RoundState = 0
v = 12
value = 0

[State -2, Capture opponent starting life]
type = VarSet
triggerall = RoundState = 2
triggerall = var(12) = 0
trigger1 = P2Life > 0
v = 12
value = P2Life

[State -2, World Slash automatic activation]
type = ChangeState
triggerall = RoundState = 2
triggerall = var(10) = 3
triggerall = var(11) = 0
triggerall = Life > 0
trigger1 = StateNo != 2600
value = 2600
ctrl = 0
"""

COMBAT_STATES = r"""
; Seirei Ken - Tenshi combat states (MUGEN 1.0)
; Visuals intentionally reuse KFM animations as temporary placeholders.
; The four tentacle attack lanes are separate invisible helpers. Replace
; their animation assets once Tenshi's original SFF/AIR sprites are ready.

;---------------------------------------------------------------------------
; Phase 1 — four-lane dark-tentacle thrust (50% to 30% life)
[Statedef 2500]
type = S
movetype = A
physics = S
anim = 1400
ctrl = 0
velset = 0,0
poweradd = 35
sprpriority = 2

[State 2500, Purple awakening tint]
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

[State 2500, Tendril lane 1]
type = Helper
trigger1 = Time = 2
persistent = 0
helpertype = normal
name = "Tenshi Tendril 1"
ID = 2511
stateno = 2510
pos = 18,-76
postype = p1
facing = 1
keyctrl = 0
ownpal = 1
supermovetime = 0
pausemovetime = 0

[State 2500, Tendril lane 2]
type = Helper
trigger1 = Time = 2
persistent = 0
helpertype = normal
name = "Tenshi Tendril 2"
ID = 2512
stateno = 2510
pos = 18,-56
postype = p1
facing = 1
keyctrl = 0
ownpal = 1
supermovetime = 0
pausemovetime = 0

[State 2500, Tendril lane 3]
type = Helper
trigger1 = Time = 2
persistent = 0
helpertype = normal
name = "Tenshi Tendril 3"
ID = 2513
stateno = 2510
pos = 18,-36
postype = p1
facing = 1
keyctrl = 0
ownpal = 1
supermovetime = 0
pausemovetime = 0

[State 2500, Tendril lane 4]
type = Helper
trigger1 = Time = 2
persistent = 0
helpertype = normal
name = "Tenshi Tendril 4"
ID = 2514
stateno = 2510
pos = 18,-16
postype = p1
facing = 1
keyctrl = 0
ownpal = 1
supermovetime = 0
pausemovetime = 0

[State 2500, Recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

; One tendril lane. Invisible helper sprite keeps the KFM placeholder body
; from appearing four times; the existing 1400 animation supplies temporary
; collision frames until dedicated tentacle frames are added.
[Statedef 2510]
type = S
movetype = A
physics = N
anim = 1400
ctrl = 0
velset = 5,0
sprpriority = -1

[State 2510, Hide helper sprite]
type = AssertSpecial
trigger1 = 1
flag = invisible

[State 2510, Tendril hit]
type = HitDef
trigger1 = AnimElem = 3
attr = S, SA
hitflag = MAF
guardflag = MA
priority = 4, Hit
damage = 18,2
pausetime = 2,3
sparkno = F6
guard.sparkno = F40
sparkxy = 0,-45
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 8
ground.hittime = 12
ground.velocity = -2,-1
air.velocity = -2,-2
fall = 0

[State 2510, Remove after contact]
type = DestroySelf
trigger1 = MoveHit
trigger2 = Time >= 16

;---------------------------------------------------------------------------
; Phase 1 — crossing tentacle sweep (50% to 30% life)
[Statedef 2515]
type = S
movetype = A
physics = S
anim = 1410
ctrl = 0
velset = 0,0
poweradd = 25
sprpriority = 2

[State 2515, Purple sweep]
type = PalFX
trigger1 = Time = 0
time = 14
add = 30,0,70
sinadd = 30,0,70,5

[State 2515, Sweep hit]
type = HitDef
trigger1 = AnimElem = 3
attr = S, SA
hitflag = MAF
guardflag = MA
priority = 5, Hit
damage = 82,12
pausetime = 9,10
sparkno = F6
guard.sparkno = F40
sparkxy = -10,-52
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 14
ground.hittime = 18
ground.velocity = -5,-2
air.velocity = -4,-3
fall = 1

[State 2515, Recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

;---------------------------------------------------------------------------
; Phase 2 — spiritual sword quick cut (30% to 1% life)
[Statedef 2520]
type = S
movetype = A
physics = S
anim = 1420
ctrl = 0
velset = 0,0
poweradd = 45
sprpriority = 2

[State 2520, Spirit blade palette]
type = PalFX
trigger1 = Time = 0
time = 18
add = 48,42,90
sinadd = 42,48,90,6

[State 2520, Blade afterimage]
type = AfterImage
trigger1 = Time = 0
time = 16
length = 5
palcolor = 0
palbright = 36,28,70
palcontrast = 210,180,256
paladd = 30,18,60
palmul = .9,.82,1.0
timegap = 1
framegap = 2
trans = add

[State 2520, Spiritual cut]
type = HitDef
trigger1 = AnimElem = 3
attr = S, SA
hitflag = MAF
guardflag = MA
priority = 6, Hit
damage = 125,20
pausetime = 10,12
sparkno = F6
guard.sparkno = F40
sparkxy = -10,-55
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 17
ground.hittime = 22
ground.velocity = -6,-3
air.velocity = -5,-3
fall = 1
envshake.time = 10
envshake.ampl = 3
envshake.freq = 90

[State 2520, Recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

;---------------------------------------------------------------------------
; Phase 2 — charged spiritual cut (costs 300 power)
[Statedef 2530]
type = S
movetype = A
physics = S
anim = 1420
ctrl = 0
velset = 0,0
poweradd = -300
sprpriority = 2

[State 2530, Charged blade palette]
type = PalFX
trigger1 = Time = 0
time = 22
add = 70,62,120
sinadd = 70,62,120,5

[State 2530, Charged afterimage]
type = AfterImage
trigger1 = Time = 0
time = 20
length = 8
palcolor = 0
palbright = 55,45,100
palcontrast = 230,210,256
paladd = 42,30,90
palmul = .92,.86,1.0
timegap = 1
framegap = 2
trans = add

[State 2530, Heavy spiritual cut]
type = HitDef
trigger1 = AnimElem = 3
attr = S, SA
hitflag = MAF
guardflag = MA
priority = 7, Hit
damage = 205,25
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
envshake.time = 18
envshake.ampl = 5
envshake.freq = 110

[State 2530, Recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1

;---------------------------------------------------------------------------
; Phase 3 — automatic, once-per-round World Slash at 1% life or less.
; var(12) snapshots P2's starting life, so damage is half of that value.
; The MUGEN 1.0 unguardable flag disables ordinary blocking for this HitDef.
[Statedef 2600]
type = S
movetype = A
physics = N
anim = 1420
ctrl = 0
velset = 0,0
sprpriority = 3

[State 2600, Lock one use]
type = VarSet
trigger1 = Time = 0
v = 11
value = 1

[State 2600, Cinematic pause]
type = SuperPause
trigger1 = Time = 0
time = 45
movetime = 0
pausemovetime = 0
darken = 1
anim = -1

[State 2600, Cinematic flags]
type = AssertSpecial
trigger1 = 1
flag = nomusic
flag2 = timerfreeze
flag3 = unguardable

[State 2600, Protect Tenshi during cut]
type = NotHitBy
trigger1 = 1
value = SCA
time = 1

[State 2600, World Slash palette]
type = PalFX
trigger1 = Time = 0
time = 50
add = 90,80,140
sinadd = 80,90,140,4

[State 2600, World Slash afterimage]
type = AfterImage
trigger1 = Time = 0
time = 50
length = 12
palcolor = 0
palbright = 70,60,120
palcontrast = 256,220,256
paladd = 50,35,110
palmul = .94,.88,1.0
timegap = 1
framegap = 2
trans = add

[State 2600, The cut that divides the world]
type = HitDef
trigger1 = AnimElem = 3
attr = S, HA
hitflag = MAF
guardflag = MA
priority = 7, Hit
damage = floor(var(12) * 0.5), 0
pausetime = 24,22
sparkno = F6
guard.sparkno = F40
sparkxy = -10,-55
hitsound = 5,4
guardsound = 6,0
ground.type = High
ground.slidetime = 30
ground.hittime = 35
ground.velocity = -10,-5
air.velocity = -9,-5
fall = 1
fall.recover = 0
envshake.time = 32
envshake.ampl = 8
envshake.freq = 120

[State 2600, End cinematic]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1
"""

COMMAND_DEFINITIONS = r"""
; Phase 1/2 Tenshi techniques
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

COMMAND_STATES = r"""
; Seirei Ken - Tenshi combat commands (MUGEN 1.0)
[State -1, Tenshi tentacle thrust]
type = ChangeState
value = 2500
triggerall = var(10) = 1
triggerall = command = "TenshiQCFZ"
trigger1 = ctrl
trigger1 = statetype != A

[State -1, Tenshi tentacle sweep]
type = ChangeState
value = 2515
triggerall = var(10) = 1
triggerall = command = "TenshiQCBZ"
trigger1 = ctrl
trigger1 = statetype != A

[State -1, Tenshi quick spirit sword]
type = ChangeState
value = 2520
triggerall = var(10) = 2
triggerall = command = "TenshiQCBZ"
trigger1 = ctrl
trigger1 = statetype != A

[State -1, Tenshi charged spirit sword]
type = ChangeState
value = 2530
triggerall = var(10) = 2
triggerall = command = "TenshiQCFZ"
triggerall = power >= 300
trigger1 = ctrl
trigger1 = statetype != A
"""


def _read(path: Path) -> tuple[str, bool]:
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    return raw.decode("utf-8-sig"), bom


def _backup_once(path: Path) -> None:
    backup = path.with_name(path.name + ".seireiken.bak")
    if path.exists() and not backup.exists():
        shutil.copy2(path, backup)


def _write(path: Path, text: str, bom: bool) -> None:
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))


def patch_combat_cns(path: Path) -> bool:
    text, bom = _read(path)
    changed = False

    if RUNTIME_MARKER not in text:
        section = __import__("re").search(
            r"(?im)^\s*\[Statedef\s+-2\s*\]\s*$", text
        )
        if not section:
            raise ValueError(f"Could not find [Statedef -2] in {path}")
        next_section = __import__("re").search(
            r"(?im)^\s*\[Statedef\s+[^]]+\]\s*$", text[section.end():]
        )
        insert_at = section.end() + (
            next_section.start() if next_section else len(text[section.end():])
        )
        before, after = text[:insert_at], text[insert_at:]
        separator = "\n" if before.endswith("\n") else "\n\n"
        text = before + separator + RUNTIME_BLOCK.strip() + "\n" + after
        changed = True

    if COMBAT_MARKER not in text:
        separator = "\n" if text.endswith("\n") else "\n\n"
        text += separator + COMBAT_STATES.strip() + "\n"
        changed = True

    if changed:
        _backup_once(path)
        _write(path, text, bom)
    return changed


def patch_combat_cmd(path: Path) -> bool:
    text, bom = _read(path)
    if CMD_MARKER in text:
        return False

    import re
    statedef = re.search(r"(?im)^\s*\[Statedef\s+-1\s*\]\s*$", text)
    if not statedef:
        raise ValueError(f"Could not find [Statedef -1] in {path}")

    # KFM's command declarations must remain above the -1 state-entry section.
    marker_and_commands = CMD_MARKER + "\n" + COMMAND_DEFINITIONS.strip() + "\n\n"
    text = text[:statedef.start()] + marker_and_commands + text[statedef.start():]

    if not re.search(r"(?im)^\s*\[Statedef\s+-1\s*\]\s*$", text):
        raise ValueError(f"Could not preserve [Statedef -1] in {path}")

    separator = "\n" if text.endswith("\n") else "\n\n"
    text += separator + COMMAND_STATES.strip() + "\n"
    _backup_once(path)
    _write(path, text, bom)
    return True
