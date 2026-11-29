# STATE — stone_stickman_statue

## Object

- Name: stone_stickman_statue
- Brief: `drafts/stone_stickman_statue/brief.md`
- Spec: `drafts/stone_stickman_statue/spec.json`
- Phase: verify
- Owner request: create a stone stickman statue with one arm raised forward, following an ASCII pose reference.
- Class: prop / stone statue. Art source: `dreamina-canvas` with `dreamina_gpt_image_2_5_flare`.
- Isolation: this object has its own size, palette, pose, frame count and documentation; no earlier object is used as a template.

## Decisions

- 2026-11-30/intake: owner locked 96x96 px, pivot `(48, 92)` at the foot, pixel art 1x, one static frame.
- 2026-11-30/intake: owner locked granite grey palette and a right arm raised diagonally forward/up-right; left arm bent back, legs braced.
- 2026-11-30/intake: the owner ASCII pose is the only pose source for this object.
- 2026-11-30/intake: no animation, no glint variant, no pedestal, no weapon, no scenery, no text.
- 2026-11-30/build: `master_still.py prompt` produced a pixel-finish prop prompt with a solid magenta key and explicit right-facing wording.
- 2026-11-30/build: Dreamina quote was 9 credits, below the confirmation threshold; node `node_5ekkafm527` produced resource `d517e4a6-06ac-49a6-9fec-263ea86430b3` (1328x1328 PNG, sha256 `08dbbb6c2b3907c12a06d04b3d7aac980871cd2e5144ccdf7fa523e4ccc7064c`).
- 2026-11-30/build: `master_still.py approve` removed the solid magenta key with 0 warnings; framing subject bbox [231, 205, 792, 819] on a 1024x1024 master.
- 2026-11-30/build: `finish_frames.py pixel` requested target height 88; canvas-fit clamped the effective target to 78.3457 px. Result: 96x96 RGBA, anchor (48, 92), binary alpha, 10 grey tones, bbox x 28..72 / y 30..91 (45x62 px), margins L28/R23/T30/B4. Warnings were `canvas-fit` and `rest-height` (measured 62 px); no other warning was emitted.
- 2026-11-30/export: `drafts/stone_stickman_statue/export.py` writes one base PNG, 1x/4x previews, manifest and provenance. No second generation call and no variant.

## Open questions

- Owner visual verdict after generation and pixel finish.

## Contract

- Size, frames, loop: 96x96 RGBA, 1 static frame, no fps, no loop.
- Pivot: `(48, 92)`. Facing: right. Directions: 1. Mirror: not requested.
- Palette: cool neutral granite grey only; dark chiselled contour, three stone value steps, no glow.
- Edge: no pixel on the cell edge, 4 px margin target.
- Output: `output/stone_stickman_statue/` holds `stone_stickman_statue_base.png`, `preview_1x.png`, `preview_4x.png`, `manifest.json`, `provenance.json`. Generated media is not committed; source docs and scripts are committed.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed
- review: pending owner visual verdict
- export: passed for standalone PNGs; game integration not requested
- retro: pending owner verdict

## Next step

- Show the 4x preview to the owner and wait for a specific visual verdict before any game-side use or redraw.

## Lessons

- The owner ASCII pose is kept verbatim in the brief so a later redraw can check the same pose without borrowing from another object.
- Pixel-finish warnings are data, not a visual claim; keep `canvas-fit` and `rest-height` in the record for review.
