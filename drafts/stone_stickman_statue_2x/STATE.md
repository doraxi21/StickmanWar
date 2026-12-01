# STATE — stone_stickman_statue_2x

## Object

- Name: stone_stickman_statue_2x
- Brief: `drafts/stone_stickman_statue_2x/brief.md`
- Spec: `drafts/stone_stickman_statue_2x/spec.json`
- Phase: verify
- Owner request: make the stone statue larger because scaling the small sprite in a 16:9 web game looks blurry. Export to a new folder; do not overwrite `stone_stickman_statue`.
- Class: prop / stone statue. Art source: `dreamina-canvas` with `dreamina_gpt_image_2_5_flare`.

## Decisions

- 2026-12-01/intake: owner chose Dreamina regeneration at larger size, exported to `output/stone_stickman_statue_2x/`; original `output/stone_stickman_statue/` stays untouched.
- 2026-12-01/intake: contract is 192x192, pivot (96, 184), 1 static frame, pixel art 1x logical pixels, binary alpha.
- 2026-12-01/intake: object isolation applies - this is a separate object build with its own draft/output folders.
- 2026-12-01/build: Dreamina quote 9 credits (below confirmation threshold); node `node_k6d8cch0sd`, submit `1108c5dc-6c2b-455d-9ced-94ae4ebdcb5a`, resource `2a49bdd3-8bc0-4165-8be1-b714a55d5834`, sha256 `b6a86747c8d7657466cd29ffb47749a2cb64488e885d9b00c1ce2e097b489988`.
- 2026-12-01/build: `master_still.py approve` removed magenta key with 0 warnings; framing bbox [237, 205, 787, 819].
- 2026-12-01/build: `finish_frames.py pixel` requested target height 172; canvas-fit clamped effective target to 162.345 px. Result: 192x192 RGBA, anchor (96,184), binary alpha, 10 grey tones, bbox x56..146/y53..183 (91x131), margins L56/R45/T53/B8. Warnings: `canvas-fit`, `rest-height` (measured 131), `pixel-reduction`. No other warning.
- 2026-12-01/export: `drafts/stone_stickman_statue_2x/export.py` writes one base PNG, 1x/2x previews, manifest and provenance.

## Open questions

- Owner visual verdict after generation and pixel finish.

## Contract

- Size, frames, loop: 192x192 RGBA, 1 static frame, no fps, no loop.
- Pivot: (96, 184). Facing: right. Mirror: not requested.
- Palette: cool neutral granite grey only; no glow.
- Edge: no pixel on cell edge, 8 px margin target.
- Output: `output/stone_stickman_statue_2x/` holds `stone_stickman_statue_2x_base.png`, `preview_1x.png`, `preview_2x.png`, `manifest.json`, `provenance.json`. Generated media not committed.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed
- review: pending owner visual verdict
- export: passed for standalone PNGs
- retro: pending owner verdict

## Next step

- Show preview to owner and wait for specific visual verdict before any game-side use.
