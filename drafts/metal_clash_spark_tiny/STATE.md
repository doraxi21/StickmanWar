# STATE — metal_clash_spark_tiny

## Draft

- Name: metal_clash_spark_tiny
- Brief: `drafts/metal_clash_spark_tiny/brief.md`
- Phase: review
- Previous draft: `drafts/metal_clash_spark/` (kept unchanged for comparison)
- Owner request: second version, much smaller and less dense - just a few tiny sparks flying off; common VFX, no unit bound.
- Last tracked commit: b9c7202
- Script: `drafts/metal_clash_spark_tiny/metal_clash_spark_tiny.py`

## Decisions

- 2026-11-29/intake: purpose is a quieter read - tiny flecks, not a heavy burst.
- 2026-11-29/intake: kept the 96x96 cell, 6 frames, 12 fps and pivot (48, 48) from draft 1 for a direct drop-in replacement.
- 2026-11-29/plan: peak is frame 1; 6 streaks and 2 forks; no alternate takes because the owner described the target shape.
- 2026-11-29/build: copied the kit from draft 1; only the shape, density and light were changed, with seeded randomness throughout.
- 2026-11-29/verify: first light pass read too dim (mean 0.032); raised the small ember glow on frames 3-5, not the streak count.
- 2026-11-29/verify: all beanfx kit checks and the draft's ex.check / check_seeds / check_act pass.
- 2026-11-29/review: contact, plain 4x gif, hit gif and peak 4x copied to `output/metal_clash_spark_tiny/` for the owner.
- 2026-11-29/review: owner said draft 2 reads better than draft 1 but asked for a draft 3 with only scattered white-yellow flecks and no centre core; draft 2 stays as the comparison.

## Open questions

- Owner visual verdict on draft 2 and whether it should replace draft 1 in the common VFX docs.
- Cover is 0.016, below the generic clear 5% row; intentional for a tiny spark, but the owner can ask for a slightly wider pool.

## Timeline

| frame | time (s) | state | content |
|---|---|---|---|
| 0 | 0.000 | contact | small flash at the pivot, first short streaks |
| 1 | 0.083 | peak | 6 short flecks, 2 forks, pale amber core |
| 2 | 0.167 | spread | flecks drift a little further |
| 3 | 0.250 | dissolve | dim motes |
| 4 | 0.333 | dissolve | last visible motes |
| 5 | 0.417 | dissolve | 2 seeded pixels, no empty cell |

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Hold: false. Pivot: (48, 48). Facing: east. Directions: 1. Mirror: true.

## Act

- Hits: frame 0, weight light, dir 0, freeze 0.05 s, shake 1, sound `hit_light`.
- Poses: none. Target/react: none baked in.

## Craft targets

- Palette: warm ember ramp #3a1020 -> #8a2a18 -> #e0601c -> #ffc040 -> #fff4d0; pale amber light, no broad white.
- Style: soft, 1 px rims; glow subtle (mean 0.04-0.07); clarity clear, no haze.
- Density: 6 streaks plus 2 forks; about 20 px across.
- Last-frame limit: <= 5% of peak pixels; edge margin clean; pivot/mirror consistent.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed
- review: pending owner visual verdict
- export: pending
- retro: pending

## Metrics

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Peak frame and pixels: frame 1, 46 px (draft 1: 332 px).
- Cover median: 0.016 (intentionally below the generic clear row for a tiny spark).
- Mean median: 0.051 (subtle).
- Last-frame share: 0.043 (2 of 46 px).
- Frame pixel counts: 39, 46, 44, 33, 13, 2.
- Edge margins: all frames clean.
- Pivot: (48, 48); mirror pivot (48, 48).

## Next step

- Collect the owner's visual verdict. If approved, use draft 2 as the common clash spark and note draft 1 as the denser alternative; otherwise pick one of the suggestions in the brief.

## Lessons

- Median mean can be dragged down by dissolve frames with no light above 0.03; keep a tiny seeded ember glow through the tail.
- The exporter's POP limit is 0.05, so 2 of 46 pixels passes on this tiny sheet.
