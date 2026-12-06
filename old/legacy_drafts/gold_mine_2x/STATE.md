# STATE — gold_mine_2x

## Object

- Name: gold_mine_2x
- Brief: `drafts/gold_mine_2x/brief.md`
- Spec: `drafts/gold_mine_2x/spec.json`
- Phase: verify
- Owner request: make the gold mine larger because scaling the small sprite in a 16:9 web game looks blurry. Export to a new folder; do not overwrite `gold_mine`.
- Class: prop / resource node. Art source: `dreamina-canvas` with `dreamina_gpt_image_2_5_flare`.

## Decisions

- 2026-12-01/intake: owner chose Dreamina regeneration at larger size, exported to `assets/gold_mine_2x/`; original `assets/gold_mine/` stays untouched.
- 2026-12-01/intake: contract is 192x128, pivot (96, 112), 1 static frame + 1 glint variant, pixel art 1x logical pixels, binary alpha.
- 2026-12-01/intake: object isolation applies - this is a separate object build with its own draft/output folders.
- 2026-12-01/build: Dreamina quote 9 credits (below confirmation threshold); node `node_enys8n2bec`, submit `8ee26d0a-2f2f-4656-bf39-7869424f0073`, resource `6dc4dfb4-6c01-4823-a7f4-c9ec905553ee`, sha256 `831dce9fa344e1b30313472aa1f5ac209dd099f5190f126982db4347a5adcb1d`.
- 2026-12-01/build: `master_still.py approve` removed magenta key with 0 warnings; framing bbox [150, 205, 874, 819].
- 2026-12-01/build: `finish_frames.py pixel` target height 108 produced 192x128 RGBA, anchor (96,112), binary alpha, 18 palette colours, bbox x20..143/y25..111 (124x87), margins L20/R48/T25/B16. Warning: `rest-height` (measured 87). No other warning.
- 2026-12-01/build: glint variant by `drafts/gold_mine_2x/make_variant.py` - 8 warm-gold pixels changed to `#fff0b0`, same silhouette/alpha. No second generation.

## Open questions

- Owner visual verdict after generation and pixel finish.

## Contract

- Size, frames, loop: 192x128 RGBA, 1 base + 1 glint variant, no fps, no loop.
- Pivot: (96, 112). Facing: none. Mirror: not needed.
- Palette: brighter warm gold and brown ore, neutral stone/steel tones, one pale warm glint colour; no emissive glow.
- Edge: no pixel on cell edge, 8 px margin target.
- Output: `assets/gold_mine_2x/` holds `gold_mine_2x_base.png`, `gold_mine_2x_glint.png`, `preview_1x.png`, `preview_2x.png`, `manifest.json`, `provenance.json`. Generated media not committed.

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
