# STATE — gold_mine

## Object

- Name: gold_mine
- Brief: `drafts/gold_mine/brief.md`
- Spec: `drafts/gold_mine/spec.json`
- Phase: verify
- Owner request: start a new asset, "mỏ vàng", inside `output/`; a trial object independent from every earlier object.
- Latest owner revision: make it brighter, larger, add a little stone, and scatter loose gold bits.
- Last tracked commit before this revision: 8efe4f2
- Class: prop / resource node. Art source: `dreamina-canvas` with `dreamina_gpt_image_2_5_flare`.

## Decisions

- 2026-11-30/intake: owner chose a pile of gold ore plus a tool, 96x64 px, pivot (48, 56), one static frame plus one glint variant, pixel art 1x.
- 2026-11-30/intake: object isolation rule applies - no size, palette, timing, brief wording or note from any earlier object is reused.
- 2026-11-30/intake: role is a mine resource node placed at the `MINES` positions; it is not an effect and has no caster, hit frame or knockback.
- 2026-11-30/plan: no image API key configured; `forge_doctor` reports `image: host_image ready`, `image_edit: none`, `video: none`.
- 2026-11-30/plan: `master_still.py prompt` produced a pixel-finish prop prompt with a solid magenta key. Pixel look comes from the finish tool, not from asking the model for a pixel grid.
- 2026-11-30/build v1: the host_image generation failed with `Insufficient balance` from OpenCode Models credits; no image was created. Owner chose the signed-in `dreamina-canvas` route instead.
- 2026-11-30/build v1: Dreamina quote was 9 credits; node `node_h4ea9c72hd` produced resource `40f74aad-6993-4809-a5e2-9ab938e1ace1`. This still was superseded by the owner revision.
- 2026-11-30/revision: "vàng rơi lặt vặt" is implemented as loose nuggets and tiny flecks scattered on the ground around the heap, not as a falling animation. The asset stays one static frame plus one glint variant.
- 2026-11-30/build v2: `prompt_v2/prompt.txt` asks for a larger, brighter heap, eight to eleven ore lumps, grey-brown stone chunks, six to eight loose gold nuggets and tiny flecks. The generic framing line was raised from 60% to 76% of canvas height before generation.
- 2026-11-30/build v2: Dreamina quote was again 9 credits, below the confirmation threshold; node `node_m167qj4gw5` produced resource `3bf3c3ed-32ce-4e98-86aa-97dc051ddcc9` (1328x1328 PNG, sha256 `ba41688a5a1ff2f01b37921df531d622877704a1c08197f69df679113a1dd589`).
- 2026-11-30/build v2: `master_still.py approve` removed the solid magenta key with 0 warnings; framing subject bbox [166, 205, 858, 819] on a 1024x1024 master.
- 2026-11-30/build v2: `finish_frames.py pixel` requested target height 68; canvas-fit clamped the effective target to 54.5473 px. Result: 96x64 RGBA, anchor (48, 56), binary alpha, 17 palette colours, bbox x 17..75 / y 9..55 (59x47 px), margins L17/R20/T9/B8. Warnings were `canvas-fit` and `rest-height` (measured 47 px); no other warning was emitted.
- 2026-11-30/build v2: the glint variant is made by `drafts/gold_mine/make_variant.py` from the finished base. Same silhouette and alpha; up to five existing warm-gold pixels change to `#fff0b0`. No second generation call for the glint.

## Open questions

- Owner visual verdict on the revised base and glint variants.

## Contract

- Size, frames, loop: 96x64 RGBA, 1 base frame + 1 glint variant, no fps, no loop.
- Pivot: (48, 56). Facing: none. Directions: 1. Mirror: not needed.
- Palette: brighter warm gold and brown ore, neutral stone/steel tones, one pale warm glint colour; no emissive glow.
- Edge: no pixel on the cell edge, 4 px margin target; measured base bbox x 17..75, y 9..55.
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

- Show the revised previews to the owner and wait for a specific visual verdict before any game-side replacement or redraw.

## Lessons

- The doctor fails on `encoding.stdout` under cp1252 in this workspace; run Forge scripts with `PYTHONUTF8=1`.
- `master_still.py` pads to the prop framing height even when the prompt asks for 76%; the finish target, not the prompt line, controls final sprite scale.
- A pixel-finish warning is data, not a visual claim; keep `canvas-fit` and `rest-height` in the record for review.
