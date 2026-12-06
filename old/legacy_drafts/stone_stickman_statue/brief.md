# Brief — stone_stickman_statue (stone statue prop)

## Brief (6 lines)

1. Role and where it plays: standalone stone statue prop for Stickman War, shown as a carved stickman in a battle scene; no combat behaviour and no dependence on any other object.
2. View, directions, cast/travel/impact split: strict 2D side view facing right; one pose only; no cast, travel, impact, facing set or animation phases.
3. Size, frame count, fps, loop or one-shot: 96x96 px transparent RGBA cell, pivot at the foot `(48, 92)`; one static frame; no fps and no loop.
4. Palette and light hue: granite grey only - deep contour `#252a2d`, shadow `#454d51`, mid stone `#6d777c`, light stone `#a6afb2`, chip highlight `#d4d9d8`; flat cel shading, no glow and no colour rim.
5. Style, glow, clarity: pixel art at 1x with binary alpha, no dither, a dark chiselled outline and three stone value steps; readable against a pale green battlefield.
6. Shape and beats: head a round stone oval, torso a narrow diagonal stone column, right arm raised diagonally forward/up-right, left arm bent back, legs in a braced stride; rough carved joints, no pedestal, no scenery, no text.

## Owner pose reference

```text
    O /
 < / /
  /
/  >
```

Interpretation: the right arm is the upper diagonal stroke going up and forward to the right; the left arm is the angled stroke behind the body; the leg strokes form a braced stance.

## Craft targets

- Cell 96x96; pivot `(48, 92)` at foot contact; no pixel on any cell edge; at least 4 px margin.
- Pixel finish: 1 frame, binary alpha, no dither, shared granite palette; readable at 1x and 4x nearest.
- Silhouette: taller than it is wide, full body visible, no base or pedestal.
- Art source: `dreamina-canvas` with `dreamina_gpt_image_2_5_flare`; image route and cost recorded in provenance. No other object's size, palette, timing, pose or notes are reused.

## Suggestions (not applied)

- A cracked variant if the statue needs a damaged look.
- A separate stone pedestal if the scene needs a heavier anchor.
- A dust puff if the statue is meant to crumble.

## Research and references

- Owner-provided ASCII pose above is the only pose reference for this object.
- No pixelfx id, no inherited palette and no inherited timing.
