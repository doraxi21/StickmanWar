# Brief — gold_mine_2x (resource node asset, 2x)

## Brief (6 lines)

1. Role and where it plays: static resource node sprite for the four mine spots in Stickman War; 2x-resolution version exported separately so the smaller original is not overwritten. This is an asset object, not a VFX effect and not tied to any previous object.
2. View, directions, cast/travel/impact split: strict 2D side view, no facing animation; no cast/travel/impact phases. One sprite plus one glint variant of the same object.
3. Size, frame count, fps, loop or one-shot: 192x128 px transparent RGBA cell, pivot (96, 112) at ground contact; one static frame plus one glint variant; no animation or fps.
4. Palette and light hue: brighter gold and warm brown, with a few neutral grey-brown stone tones - #3b2a1c, #6b4a29, #a8792f, #d4a23f, #f2cf6a, #fff0b0 for the glint; no emissive glow, no coloured rim light.
5. Style, glow, clarity: pixel art at 1x logical pixels with a shared small palette and binary alpha, no dither; chunky angular ore lumps, a few stone chips and a plain steel pickaxe, readable against a pale green battlefield.
6. Shape and beats: larger, taller mound of angular gold-bearing ore with brighter visible gold veins, several stone chunks mixed in, a small pickaxe stuck into the mound, and loose gold nuggets plus tiny flecks scattered on the ground around it; nothing touching the cell edge, ground line at the pivot.

## States

| variant | frames | description |
|---|---|---|
| base | 1 | larger brighter ore mound, stone chips, gold veins, stuck pickaxe, loose gold |
| glint | 1 | same silhouette and palette, a few bright gold pixels added |

## Craft targets

- Cell 192x128; pivot (96, 112); no pixel on any cell edge; at least 8 px margin.
- Pixel finish: shared palette, binary alpha, no dither; readable at 1x and 2x nearest.
- Base and glint share the same silhouette; only the glint pixels differ.
- Art source: dreamina-canvas (GPT Image 2.5 Flare), recorded in provenance. No other object's size, palette, timing or notes are reused. The original `gold_mine` output is not overwritten.

## Research and references

- Owner requested a larger version because scaling the small PNG in the web game looked blurry; this build exports to `output/gold_mine_2x/`.
- No pixelfx id, no inherited palette and no inherited timing.
