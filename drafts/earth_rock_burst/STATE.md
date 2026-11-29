# STATE — earth_rock_burst

## Draft

- Name: earth_rock_burst
- Brief: `drafts/earth_rock_burst/brief.md`
- Phase: build
- Owner request: separate effect for dirt and stone bursting upward; side-view, no unit bound.
- Last tracked commit: d699624

## Decisions

- 2026-11-29/intake: owner chose 96x96 px, 12 fps / 8 frames, mixed clods + angular chips + dust, earth-brown and stone-grey palette.
- 2026-11-29/intake: role is a one-shot ground impact; no caster, no target, no character pose.
- 2026-11-29/intake: view is side view facing east with mirror; anchor is bottom-centre (48, 88), debris moves upward and splits sideways.
- 2026-11-29/intake: glow none - a dirt/rock burst is not a light source; light sheets stay zero.
- 2026-11-29/plan: peak is frame 2; states are contact 0, burst 1, peak 2, fall 3-5, settle 6-7.
- 2026-11-29/plan: no pixelfx benchmark configured; checks plus owner visual review decide quality.
- 2026-11-29/plan: this effect is a standalone object; no parameter, palette, timing or note from any earlier effect is used. The local beanfx kit copy is tooling only, not a reference effect; no second process skill loaded.
- 2026-11-29/build: wrote the script around seeded clods/chips/dust sharing one ballistic path set; peak at frame 2.
- 2026-11-29/verify: first run passed ex.check, check_seeds and check_act; peak 99 px, last frame 3 px (3%).
- 2026-11-29/verify: peak debris rises 40 px above the ground anchor; all-frame margins L22/R18/B6/T48, no edge pixels.
- 2026-11-29/review: owner approved the motion/animation of the draft; visual shape needs work. Added `samples.py` - nine isolated tiles (3 clods, 3 chips, 2 dust, 1 real peak crop) at 8x nearest plus 1x RGBA PNGs in `out/samples/`, copied to `output/earth_rock_burst/samples/`. No animation changed.
- 2026-11-29/rule: owner required strict object isolation - each new object is defined only by its own request, never by another effect's sample, reference or convention (recorded in `AGENTS.md` rule 3).
- 2026-11-29/review: contact, plain 4x gif, hit gif and peak 4x copied to `output/earth_rock_burst/` for the owner.

## Open questions

- Owner visual verdict on peak and gif (review phase).

## Timeline

| frame | time (s) | state | content |
|---|---|---|---|
| 0 | 0.000 | contact | ground crack, first chips rise |
| 1 | 0.083 | burst | clods and chips lift, dust starts |
| 2 | 0.167 | peak | highest, widest fan of mixed debris |
| 3 | 0.250 | fall | debris begins to split farther apart |
| 4 | 0.333 | fall | visible downward arc |
| 5 | 0.417 | fall | lower, thinner debris |
| 6 | 0.500 | settle | a few motes |
| 7 | 0.583 | settle | <= 5% of peak pixels, no empty cell |

- Size, frames, fps, loop: 96x96, 8, 12, one-shot.
- Hold: false. Pivot: (48, 88). Facing: east. Directions: 1. Mirror: true.

## Act

- Hits: frame 0, weight light, dir 0, freeze ~0.05 s, small shake.
- Poses: none. Windup: 0 s. Target/react: none baked in.

## Craft targets

- Palette: earth #2b1d14 / #6b4a2b / #a87945, stone #8a9096 / #c9cdd0, dust #d9c8a8.
- Style: soft 1 px chips, chunky clods, dithered dust; glow none; clarity clear for solid debris.
- Density: 5 clods + 6 chips + 3 dust puffs.
- Last-frame limit: <= 5% of peak pixels; no empty frame.
- Edge margin: no colour on the cell edge, aim for 6+ px.
- Pivot: (48, 88); mirror pivot (48, 88) is consistent for a centred x.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed
- review: pending owner visual verdict
- export: pending
- retro: pending

## Metrics

- Size, frames, fps, loop: 96x96, 8, 12, one-shot.
- Peak frame and pixels: frame 2, 99 px (frame counts 57, 109, 99, 96, 81, 70, 14, 3).
- Cover/mean: n/a (no light source by design; all light sheets zero).
- Last-frame share: 0.03 (3 of 99 px).
- Peak height: 40 px above the ground anchor; peak box x 35-61, y 48-79.
- Edge margins: all frames clean; L22 / R18 / B6 / T48.
- Pivot: (48, 88); mirror pivot (48, 88).

## Next step

- Draw the peak frame first with seeded clods, chips and dust, then derive the other seven frames from the same piece paths.

## Lessons

- bash is not installed in this workspace; PowerShell was used for venv and kit checks.
