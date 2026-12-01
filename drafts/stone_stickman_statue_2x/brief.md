# Brief — stone_stickman_statue_2x (stone statue prop, 2x)

## Brief (6 lines)

1. Role and where it plays: standalone stone statue prop for Stickman War, shown as a carved stickman in a battle scene; 2x-resolution version exported separately so the smaller original is not overwritten.
2. View, directions, cast/travel/impact split: strict 2D side view facing right; one pose only; no cast, travel, impact, facing set or animation phases.
3. Size, frame count, fps, loop or one-shot: 192x192 px transparent RGBA cell, pivot at the foot `(96, 184)`; one static frame; no fps and no loop.
4. Palette and light hue: granite grey only - deep contour `#252a2d`, shadow `#454d51`, mid stone `#6d777c`, light stone `#a6afb2`, chip highlight `#d4d9d8`; flat cel shading, no glow and no colour rim.
5. Style, glow, clarity: pixel art at 1x logical pixels with binary alpha, no dither, a dark chiselled outline and three stone value steps; readable against a pale green battlefield.
6. Shape and beats: head a round stone oval, torso a narrow diagonal stone column, right arm raised diagonally forward/up-right, left arm bent back, legs in a braced stride; rough carved joints, no pedestal, no scenery, no text.

## Owner pose reference

```text
    O /
 < / /
  /
/  >
```

## Craft targets

- Cell 192x192; pivot `(96, 184)` at foot contact; no pixel on any cell edge; at least 8 px margin.
- Pixel finish: 1 frame, binary alpha, no dither, shared granite palette; readable at 1x and 2x nearest.
- Silhouette: taller than it is wide, full body visible, no base or pedestal.
- Art source: `dreamina-canvas` with `dreamina_gpt_image_2_5_flare`; image route and cost recorded in provenance. The original `stone_stickman_statue` output is not overwritten.

## Research and references

- Owner-provided ASCII pose above is the only pose reference for this object.
- No pixelfx id, no inherited palette and no inherited timing.
