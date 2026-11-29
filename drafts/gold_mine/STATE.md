# STATE — gold_mine

## Object

- Name: gold_mine
- Brief: `drafts/gold_mine/brief.md`
- Spec: `drafts/gold_mine/spec.json`
- Phase: build
- Owner request: start a new asset, "mỏ vàng", inside `output/`; a trial object independent from every VFX and from the earth/rock object.
- Last tracked commit: ec19a82
- Class: prop / resource node. Art source: host_image (pending generation).

## Decisions

- 2026-11-30/intake: owner chose a pile of gold ore plus a tool, 96x64 px, pivot (48, 56), one static frame plus one glint variant, pixel art 1x.
- 2026-11-30/intake: object isolation rule applies - no size, palette, timing, brief wording or note from any earlier object is reused.
- 2026-11-30/intake: role is a mine resource node placed at the `MINES` positions; it is not an effect and has no caster, hit frame or knockback.
- 2026-11-30/plan: no image API key configured; `forge_doctor` reports `image: host_image ready`, `image_edit: none`, `video: none`. Route is this agent's image tool.
- 2026-11-30/plan: `master_still.py prompt` produced a pixel-finish prop prompt with a solid magenta key; generation submitted as `takes/take-01.png`.
- 2026-11-30/plan: pixel look comes from the finish tool, not from asking the model for a pixel grid.
- 2026-11-30/build: the host_image generation failed with `Insufficient balance` from OpenCode Models credits; no image was created. `dreamina-canvas` is installed and `auth status` reports logged in, so it is an available alternative route pending owner choice.

## Open questions

- Which image route to use after the host_image credit failure: signed-in Dreamina CLI, a top-up of OpenCode credits, or code-drawn fallback.
- Owner visual verdict on the base and glint variants after generation and pixel finish.

## Contract

- Size, frames, loop: 96x64 RGBA, 1 base frame + 1 glint variant, no fps, no loop.
- Pivot: (48, 56). Facing: none. Directions: 1. Mirror: not needed.
- Palette: brown/gold only; glint uses the brightest warm tone; no emissive glow.
- Edge: no pixel on the cell edge, 4 px margin target.
- Output: `output/gold_mine/`, generated media not committed; source spec/brief/script committed.

## Gates

- intake: passed
- plan: passed
- build: pending image generation and pixel finish
- verify: pending
- review: pending owner visual verdict
- export: pending
- retro: pending

## Next step

- Approve the generated still through `master_still.py`, finish it to a 96x64 pixel frame with the 1x palette recipe, build the glint variant, copy previews to `output/gold_mine/`, then ask the owner to review.

## Lessons

- The doctor fails on `encoding.stdout` under cp1252 in this workspace; run Forge scripts with `PYTHONUTF8=1`.
