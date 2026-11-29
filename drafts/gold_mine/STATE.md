# STATE — gold_mine

## Object

- Name: gold_mine
- Brief: `drafts/gold_mine/brief.md`
- Spec: `drafts/gold_mine/spec.json`
- Phase: verify
- Owner request: start a new asset, "mỏ vàng", inside `output/`; a trial object independent from every earlier object.
- Last tracked commit before build: 8042881
- Class: prop / resource node. Art source: `dreamina-canvas` with `dreamina_gpt_image_2_5_flare`.

## Decisions

- 2026-11-30/intake: owner chose a pile of gold ore plus a tool, 96x64 px, pivot (48, 56), one static frame plus one glint variant, pixel art 1x.
- 2026-11-30/intake: object isolation rule applies - no size, palette, timing, brief wording or note from any earlier object is reused.
- 2026-11-30/intake: role is a mine resource node placed at the `MINES` positions; it is not an effect and has no caster, hit frame or knockback.
- 2026-11-30/plan: no image API key configured; `forge_doctor` reports `image: host_image ready`, `image_edit: none`, `video: none`.
- 2026-11-30/plan: `master_still.py prompt` produced a pixel-finish prop prompt with a solid magenta key. Pixel look comes from the finish tool, not from asking the model for a pixel grid.
- 2026-11-30/build: the host_image generation failed with `Insufficient balance` from OpenCode Models credits; no image was created. Owner chose the signed-in `dreamina-canvas` route instead.
- 2026-11-30/build: Dreamina quote was 9 credits, below the confirmation threshold; node `node_h4ea9c72hd` produced resource `40f74aad-6993-4809-a5e2-9ab938e1ace1` (1328x1328 PNG).
- 2026-11-30/build: `master_still.py approve` removed the solid magenta key with 0 warnings; framing subject bbox [158, 205, 866, 819] on a 1024x1024 master.
- 2026-11-30/build: `finish_frames.py pixel` produced a 96x64 RGBA frame with anchor (48, 56), binary alpha and 15 palette colours. It returned `status: warn` only for `rest-height` (measured 34 px against the nominal 48 px target); no other warning was emitted.
- 2026-11-30/build: the glint variant is made by `drafts/gold_mine/make_variant.py` from the finished base. Same silhouette and alpha, a few existing warm-gold pixels changed to `#fff0b0`; no second generation call.

## Open questions

- Owner visual verdict on the base and glint variants.

## Contract

- Size, frames, loop: 96x64 RGBA, 1 base frame + 1 glint variant, no fps, no loop.
- Pivot: (48, 56). Facing: none. Directions: 1. Mirror: not needed.
- Palette: warm brown/gold ore, two neutral steel tool tones, one pale warm glint colour; no emissive glow.
- Edge: no pixel on the cell edge, 4 px margin target; measured base bbox x 18..63, y 22..55.
- Output: `output/gold_mine/` holds `gold_mine_base.png`, `gold_mine_glint.png`, `preview_1x.png`, `preview_4x.png`, `manifest.json`, `provenance.json`. Generated media is not committed; spec, script, brief and tests are committed.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed
- review: pending owner visual verdict
- export: passed for standalone PNGs; game integration not requested
- retro: pending owner verdict

## Next step

- Show the two previews to the owner and wait for a specific visual verdict before any game-side replacement or redraw.

## Lessons

- The doctor fails on `encoding.stdout` under cp1252 in this workspace; run Forge scripts with `PYTHONUTF8=1`.
- A pixel-finish `rest-height` warning is data, not a visual claim; keep it in the record for review.
