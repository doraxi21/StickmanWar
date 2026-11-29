# Brief — metal_clash_spark_tiny (draft 2)

## Brief (6 lines)

1. Role and where it plays: tiny one-shot impact/hit spark for a metal-on-metal clash; shared VFX overlay at the contact point, still not bound to a unit or caster.
2. View, directions, cast/travel/impact split: side view, 1 direction facing east plus engine mirror; a single small impact anchor, no cast or travel part.
3. Size, frame count, fps, loop or one-shot: same 96x96 px transparent cell and pivot (48, 48) as draft 1 so it drops in directly; 6 frames at 12 fps (~0.5 s), one-shot.
4. Palette and light hue: same warm ember ramp #3a1020 -> #8a2a18 -> #e0601c -> #ffc040 -> #fff4d0; light ramp ends at pale amber #fff0b0, white kept to at most one hot pixel.
5. Style, glow, clarity: soft, 1 px rims; subtle glow (mean 0.04-0.07) instead of draft 1's medium glow; clear solid pixels with no scene haze.
6. Shape and beats: only 4-6 very short streaks about 11 px long with 1-2 forks; tight small flash -> brief fan -> cool to 1-2 seeded embers.

## Purpose of the follow-up

Smaller, quieter sparks: the owner wants a few tiny flecks flying off, not a dense or heavy burst. Draft 1 stays untouched for comparison.

## Suggestions (not applied)

- Fewer frames: 4 frames at 12 fps if the 0.5 s tail still reads too long.
- One fork instead of two: cleaner at 1x when several clashes land at once.
- Lower flash k from 0.36 to 0.30: slightly dimmer contact pop while keeping the ember trail.
- Smaller cell: 64x64 px with pivot (32, 32) only if the engine can swap sizes; the 96x96 cell is kept for a direct replacement.

## States

| state | frames | description |
|---|---|---|
| contact | 0 | small flash and the first short streaks |
| peak | 1 | 4-6 short flecks, 1-2 forks, pale amber core |
| spread | 2 | flecks drift a little further, no new bright embers |
| dissolve | 3-5 | dim motes, last frame keeps <= 5% of peak pixels |

## Act

- Hit frame, weight, direction: frame 0, light (generic clash), dir 0 along facing.
- Poses/target/react: none; the game owns knockback.

## Craft targets

- Peak drawing about 20 px across inside the 96x96 cell; far from the cell edge.
- Subtle glow: mean 0.04-0.07; clear clarity: solid colour pixels, no haze.
- Last-frame limit: <= 5% of peak pixels; no empty frame.
- Pivot (48, 48); mirror pivot (48, 48).

## Research

- Inherited from draft 1: struck steel ejects incandescent particles that oxidize and cool; carbon sparks fork - https://en.wikipedia.org/wiki/Spark_(fire)
- Inherited from draft 1: grinder particles glow hot then cool by convection and radiation - https://emergent-scientist.edp-open.org/articles/emsci/full_html/2019/01/emsci180006/emsci180006.html
- Reference image or pixelfx id: none; redrawn smaller from draft 1, no reuse.
