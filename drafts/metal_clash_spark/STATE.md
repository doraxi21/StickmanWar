# STATE — metal_clash_spark

## Draft

- Name: metal_clash_spark
- Brief: `drafts/metal_clash_spark/brief.md`
- Phase: plan
- Owner request: shared metal-on-metal clash spark effect, first of the common VFX set; no unit bound.
- Last tracked commit: 06e1a68

## Decisions

- 2026-11-29/intake: role is a one-shot hit/impact spark; the sheet is a standalone overlay with no caster.
- 2026-11-29/intake: side view, one direction plus mirror, per project PIPELINE.md.
- 2026-11-29/intake: owner chose 96x96 px, 12 fps / 6 frames, branching fan shape, warm ember palette.
- 2026-11-29/intake: soft style, medium glow, clear clarity, 8-10 streaks with 2-3 forks.
- 2026-11-29/intake: `setup.sh` could not run because bash is unavailable; the venv and kit imports were verified manually with PowerShell.
- 2026-11-29/plan: peak is frame 1; owner already picked the branching-fan shape, so no alternate takes are needed.
- 2026-11-29/plan: no pixelfx benchmark (setup --pixelfx not run); quality is judged by beanfx checks and the human review gate.

## Open questions

- Owner visual verdict on the peak frame and gif; pending (review phase).

## Timeline

| frame | time (s) | state | content |
|---|---|---|---|
| 0 | 0.000 | contact | tight flash at the pivot, first streaks fire |
| 1 | 0.083 | peak | full fan, 2-3 forks, white-hot orange core |
| 2 | 0.167 | spread | longest streaks, begin to break into embers |
| 3 | 0.250 | dissolve | cooling to red, dimming |
| 4 | 0.333 | dissolve | a few glowing motes |
| 5 | 0.417 | dissolve | <= 5% of peak pixels, no fully blank cell |

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Hold: false. Pivot: (48, 48). Facing: east. Directions: 1. Mirror: true.

## Act

- Hits: frame 0, weight light, dir 0.
- Poses: none (no character baked in).
- Windup: 0 s.
- Target and react: none; the game supplies the target and knockback.
- Freeze, shake, push, flash, sound: ~0.05 s freeze, small shake, no baked push, ~0.06 s flash, `hit_light`.

## Craft targets

- Palette: warm ember ramp #3a1020 -> #8a2a18 -> #e0601c -> #ffc040 -> #fff4d0; light hue warm orange.
- Style: soft, 1 px rims and shaded streaks; smooth additive light in every frame.
- Density: 8-10 streaks plus 2-3 forks.
- Glow level and mean range: medium, mean 0.06-0.10.
- Clarity and cover range: clear, cover 5-20%.
- Last-frame limit: <= 5% of peak pixels.
- Edge margin: colour absent and light <= 0.02 on the cell edge.
- Reference metrics: none (no pixelfx benchmark configured).

## Gates

- intake: passed
- plan: passed
- build: pending
- verify: pending
- review: pending
- export: pending
- retro: pending

## Metrics

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Peak frame and pixels: frame 1, pending.
- Cover median: pending.
- Mean median: pending.
- Last-frame share: pending.
- Edge margins: pending.
- Pivot: (48, 48).

## Next step

- Read `references/build.md`, copy the kit into the draft, and draw only the peak frame first.

## Lessons

- bash is not installed in this workspace; run the setup checks with PowerShell instead.
