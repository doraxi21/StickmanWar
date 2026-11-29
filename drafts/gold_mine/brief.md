# Brief — gold_mine (resource node asset)

## Brief (6 lines)

1. Role and where it plays: static resource node sprite for the four mine spots in Stickman War; replaces the current vector placeholder. This is an asset object, not a VFX effect and not tied to any previous object.
2. View, directions, cast/travel/impact split: strict 2D side view, no facing animation; no cast/travel/impact phases. One sprite plus one glint variant of the same object.
3. Size, frame count, fps, loop or one-shot: 96x64 px transparent RGBA cell, pivot (48, 56) at ground contact; one static frame plus one glint variant; no animation or fps.
4. Palette and light hue: brighter gold and warm brown, with a few neutral grey-brown stone tones - #3b2a1c, #6b4a29, #a8792f, #d4a23f, #f2cf6a, #fff0b0 for the glint; no emissive glow, no coloured rim light.
5. Style, glow, clarity: pixel art at 1x with a shared small palette and binary alpha, no dither; chunky angular ore lumps, a few stone chips and a plain steel pickaxe, readable against a pale green battlefield.
6. Shape and beats: larger, taller mound of angular gold-bearing ore with brighter visible gold veins, several stone chunks mixed in, a small pickaxe stuck into the mound, and loose gold nuggets plus tiny flecks scattered on the ground around it; nothing touching the cell edge, ground line at the pivot.

## Suggestions (not applied)

- Two glint variants instead of one if the shine needs a stronger idle read.
- A wider cell (128x64) if the pickaxe crowds the ore lumps.
- Drop the pickaxe if miners holding their own tools make it redundant.

## States

| variant | frames | description |
|---|---|---|
| base | 1 | larger brighter ore mound, stone chips, gold veins, stuck pickaxe, loose gold |
| glint | 1 | same silhouette and palette, a few bright gold pixels added |

## Craft targets

- Cell 96x64; pivot (48, 56); no pixel on any cell edge; at least 4 px margin.
- Larger silhouette after finish: target roughly 60 px wide and 45 px tall while keeping the margin.
- Pixel finish: shared palette, binary alpha, no dither; readable at 1x and 4x nearest.
- Base and glint share the same silhouette; only the glint pixels differ.
- Art source: dreamina-canvas (GPT Image 2.5 Flare) after host_image failed on insufficient OpenCode credits; recorded in provenance. No other object's size, palette, timing or notes are reused.

## Research and references

- Existing game placeholder: `src/draw.mjs` `gold()` draws five angular gold chunks at the mine spots; this brief describes the replacement, not a copy of its geometry.
- Mines are placed at `MINES` x positions in `packages/game/level1.ts`; miners work at those spots.
- Reference image or pixelfx id: none. New asset drawn from this brief only.
