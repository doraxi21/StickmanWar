# STATE — metal_clash_spark_flecks

## Draft

- Name: metal_clash_spark_flecks
- Brief: `drafts/metal_clash_spark_flecks/brief.md`
- Phase: export
- Previous draft: `drafts/metal_clash_spark_tiny/` (kept unchanged for comparison)
- Owner request: draft 3 - draft 2 read was better; keep only scattered white-yellow flecks, no core in the middle.
- Last tracked commit: a8b94d7
- Script: `drafts/metal_clash_spark_flecks/metal_clash_spark_flecks.py`

## Decisions

- 2026-11-29/intake: purpose is a core-free spark - the contact point itself stays empty, only flecks read.
- 2026-11-29/intake: kept the 96x96 cell, 6 frames, 12 fps and pivot (48, 48) from drafts 1-2 for a direct drop-in replacement.
- 2026-11-29/plan: 10 seeded ring positions with radius at least 3.6 px; no central disc, no `flash_at` at the pivot.
- 2026-11-29/build: copied the kit from draft 2; only the fleck generator, shades and per-fleck light changed.
- 2026-11-29/verify: first pass had 19 peak px so the single last ember was 5.3% and failed the checker; added 1 px outward tails to frames 0-4 only, raising the peak to 21 px.
- 2026-11-29/verify: centre pixel has colour -1 and light 0.0; all drawn pixels sit at least 3 px from the pivot.
- 2026-11-29/verify: ex.check, check_seeds, check_act and the beanfx kit suite pass.
- 2026-11-29/review: contact, plain 4x gif, hit gif and peak 4x copied to `assets/metal_clash_spark_flecks/` for the owner.
- 2026-11-29/review: owner approved draft 3 as the common clash spark; drafts 1-2 stay as comparison only.
- 2026-11-29/export: recorded the approved contract in `docs/EFFECTS.md` (size, fps, pivot, source script and output path); generated media stays in `assets/` per project rules.

## Open questions

- None for this effect; owner approved draft 3. Cover 0.004 is intentional for core-free specks.

## Timeline

| frame | time (s) | state | content |
|---|---|---|---|
| 0 | 0.000 | contact | first scattered flecks, no centre flash |
| 1 | 0.083 | peak | 10 white-yellow flecks with 1 px tails |
| 2 | 0.167 | spread | flecks drift outward |
| 3 | 0.250 | dissolve | fewer flecks |
| 4 | 0.333 | dissolve | a few embers |
| 5 | 0.417 | dissolve | 1 seeded ember, no empty cell |

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Hold: false. Pivot: (48, 48). Facing: east. Directions: 1. Mirror: true.

## Act

- Hits: frame 0, weight light, dir 0, freeze 0.05 s, shake 1, sound `hit_light`.
- Poses: none. Target/react: none baked in.

## Craft targets

- Palette: #6b3510, #b86a18, #ffc040, #ffe9a0, #ffffff; white only on peak flecks.
- Style: soft 1 px dots; subtle glow (mean 0.04-0.07); clear solid pixels, no haze.
- No colour or light within 3 px of the pivot in any frame.
- Last-frame limit: <= 5% of peak pixels; edge margin clean; pivot/mirror consistent.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed
- review: approved by owner 2026-11-29
- export: contract documented in `docs/EFFECTS.md`; generated media kept in `assets/`
- retro: pending

## Metrics

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Peak frame and pixels: frame 1, 21 px (draft 2: 46 px, draft 1: 332 px).
- Cover median: 0.004 (intentional for core-free specks).
- Mean median: 0.041 (subtle).
- Last-frame share: 0.048 (1 of 21 px).
- Frame pixel counts: 20, 21, 17, 20, 8, 1.
- Centre check: colour -1 and light 0.0 at (48, 48); minimum fleck radius 9.54 px.
- Edge margins: all frames clean.
- Pivot: (48, 48); mirror pivot (48, 48).

## Next step

- Collect the owner's visual verdict. If approved, use draft 3 as the common clash spark and note drafts 1-2 as denser alternatives; otherwise pick one of the suggestions in the brief.

## Lessons

- A one-pixel last frame needs a peak of at least 21 px to stay under the exporter's 5% POP limit.
- Removing the centre also removes the centre light; every emitter must be its own tiny glow.
