# Tenshi — sprite production plan (MUGEN 1.0)

## Purpose

Replace the temporary Kung Fu Man visuals with original Seirei Ken artwork without breaking the working MUGEN 1.0 character definition.

This document is an asset specification, not a claim that the final sprites already exist.

## Locked character design

- Adult male fighter.
- White hair.
- Plain white shirt.
- Black trousers.
- No weapon in the normal form; the spirit sword is drawn only after the sword-phase threshold.
- Four dark-purple tentacles appear in the tentacle phase and retract completely when the sword phase begins.

## Rendering direction

- Side-view fighting-game sprites, facing right in the source frames.
- Consistent pixel-art rendering and a fixed character scale across every frame.
- Transparent background; no floor, scenery, UI, captions, or sprite-sheet grid lines.
- Keep the feet baseline and character origin consistent between frames.
- Use a palette that remains readable against both light and dark stages.
- Keep each frame's silhouette clear at normal MUGEN gameplay scale.

## First animation batch

The first batch should establish a usable playable base before special effects are attempted.

| Action | AIR action number | Initial target |
|---|---:|---|
| Idle / breathing | 0 | 4–6 frames, looping |
| Walk forward | 20 | 4–6 frames |
| Walk backward | 21 | 4–6 frames |
| Stand guard | To be assigned after CNS/CMD review | 2–3 frames |
| Crouch | 10 | 2–3 frames |
| Jump start / rise / fall / land | 40–43 | 2–4 frames each |
| Light punch | 200 | 3–5 frames |
| Light kick | To be assigned after CNS/CMD review | 3–5 frames |
| Hit reaction | 5000 | 2–4 frames |
| Knockdown / get-up | 5050 / 5120 | 3–5 frames |

The numeric values above are provisional MUGEN action identifiers. Guard and light-kick identifiers remain deliberately unassigned. Before implementation, reconcile every action number with the actual state references in the current KFM-derived CNS/CMD files. Do not overwrite an action already used by a state.

## Integration rules

1. Preserve the existing working character folder as a rollback point.
2. Do not rename or delete KFM source files until every DEF reference has been updated and tested.
3. Add the new sprite images to the character SFF with stable group/image indices.
4. Create AIR entries for each action and verify that every referenced sprite pair exists in the SFF.
5. Keep collision boxes separate from visual sprite bounds; tune Clsn1/Clsn2 per animation.
6. Test idle, movement, attacks, hit reactions, round transitions, and both player sides in MUGEN 1.0.
7. Only after the base animation set works should the tentacles, sword draw, spiritual cuts, and World Slash cinematic be added.

## Phase order

- **2A — Base sprite:** approve the visual design and a consistent idle pose.
- **2B — Basic movement:** idle, walk, crouch, jump, guard.
- **2C — Basic combat:** the first command/state kit is installed; replace its KFM-derived animation references with original Tenshi frames.
- **2D — Phase visuals:** produce the four tentacle overlays and the distinct second-phase appearance.
- **2E — Signature presentation:** replace temporary animation/effect references with approved original Seirei Ken artwork. The original named finisher remains pending.

## Acceptance criteria

- No KFM portrait/body sprites remain in the tested Tenshi gameplay presentation.
- No missing-sprite or missing-animation errors appear in mugen.log.
- All basic actions loop or transition cleanly.
- The character's feet remain grounded and his scale does not jump between actions.
- The existing phase controller remains intact while visual phase changes are added.
