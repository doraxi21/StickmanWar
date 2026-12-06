# STATE — metal_clash_spark

## Draft

- Name: metal_clash_spark
- Brief: `drafts/metal_clash_spark/brief.md`
- Phase: review
- Owner request: shared metal-on-metal clash spark effect, first of the common VFX set; no unit bound.
- Last tracked commit: 9b0b850
- Script: `drafts/metal_clash_spark/metal_clash_spark.py`

## Decisions

- 2026-11-29/intake: role is a one-shot hit/impact spark; the sheet is a standalone overlay with no caster.
- 2026-11-29/intake: side view, one direction plus mirror, per project PIPELINE.md.
- 2026-11-29/intake: owner chose 96x96 px, 12 fps / 6 frames, branching fan shape, warm ember palette.
- 2026-11-29/intake: soft style, medium glow, clear clarity, 8-10 streaks with 2-3 forks.
- 2026-11-29/intake: `setup.sh` could not run because bash is unavailable; the venv and kit imports were verified manually with PowerShell.
- 2026-11-29/plan: peak is frame 1; owner already picked the branching-fan shape, so no alternate takes are needed.
- 2026-11-29/plan: no pixelfx benchmark (setup --pixelfx not run); quality is judged by beanfx checks and the human review gate.
- 2026-11-29/build: peak drawn from a tight core, kit streaks, 3 seeded forks and 12 scattered embers; base reads without light.
- 2026-11-29/build: break-down frames use deterministic scaled/dithered peak maps and seeded ember positions; no unseeded choice.
- 2026-11-29/verify: contact frame is a solid scaled peak; dissolve keeps only 10 seeded pixels so checker stays under the 4% POP limit.
- 2026-11-29/verify: all beanfx kit tests passed (gate, facing, derive, export, ref, light, impact, kit, workflow, runtime).
- 2026-11-29/review: hit GIF generated with `ex.hitstop` alongside the plain 4x gif; preview files copied to `assets/metal_clash_spark/` for review only.
- 2026-11-29/review: owner asked for a much smaller, quieter second version; draft 1 stays as the denser comparison and is not selected yet.
- 2026-11-29/review: no generic abstraction added; the draft reuses `kit/fxkit.py`, `fxlib.py`, `light.py`, `derive.py`, `pfx.py`, `export.py`, `facing.py`.

## Open questions

- Owner visual verdict on the contact sheet, 4x gif, hit gif and peak 4x; pending.
- Cover is 0.033, below the 0.05 clarify minimum in the brief; owner review will decide whether to accept or ask for a denser glow.

## Timeline

| frame | time (s) | state | content |
|---|---|---|---|
| 0 | 0.000 | contact | tight flash at the pivot, first streaks fire |
| 1 | 0.083 | peak | full fan, 2-3 forks, white-hot orange core |
| 2 | 0.167 | spread | longest streaks, begin to break into embers |
| 3 | 0.250 | dissolve | cooling to red, dimming |
| 4 | 0.333 | dissolve | a few glowing motes |
| 5 | 0.417 | dissolve | <= 4% of peak pixels, no fully blank cell |

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Hold: false. Pivot: (48, 48). Facing: east. Directions: 1. Mirror: true.

## Act

- Hits: frame 0, weight light, dir 0.
- Poses: none (no character baked in).
- Windup: 0 s.
- Target and react: none; the game supplies the target and knockback.
- Freeze, shake, push, flash, sound: ~0.05 s freeze, small shake, no baked push, ~0.06 s flash, `hit_light`.
- Exported act also carries generic defaults from `ex.hit()` (`push: 1`, `react: flinch`, `shake_time: 0.07`, `flash: 0.03`); the game can ignore them for a shared overlay.

## Craft targets

- Palette: warm ember ramp #3a1020 -> #8a2a18 -> #e0601c -> #ffc040 -> #fff4d0; light hue warm orange.
- Style: soft, 1 px rims and shaded streaks; smooth additive light in every frame.
- Density: 8-10 streaks plus 2-3 forks.
- Glow level and mean range: medium, mean 0.06-0.10; measured 0.077.
- Clarity and cover range: clear, cover 5-20% of the lit bounding box; measured 3.3%, below target.
- Last-frame limit: <= 4% of peak pixels; measured 3.0%.
- Edge margin: colour absent and light <= 0.02 on the cell edge; passed.
- Reference metrics: none (no pixelfx benchmark configured).

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed with cover below the stated clarity range (owner review will decide)
- review: pending owner visual verdict
- export: pending
- retro: pending

## Metrics

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Peak frame and pixels: frame 1, 332 px.
- Cover median: 0.033 (below the 0.05 clarity target; widen the light or add more lit pixels if the owner wants denser glow).
- Mean median: 0.077.
- Last-frame share: 0.030.
- Frame pixel counts: 170, 332, 281, 218, 131, 10.
- Edge margins: all frames clean; no colour or light on the cell edge.
- Pivot: (48, 48); JSON `mirror_pivot` (48, 48) is consistent for a centred pivot.

## Next step

- Collect the owner's visual verdict. If approved, apply the export metadata to `docs/EFFECTS.md` and the common VFX path; if not, make one change per comment and rerun the checks.

## Lessons

- bash is not installed in this workspace; run the setup checks with PowerShell instead.
- `export.check` uses POP = 0.04, so the last frame must be under 4% of peak pixels.
- Bayer fade alone cannot reliably hit the 4% limit; a seeded keep-set is needed for the last wisps.
