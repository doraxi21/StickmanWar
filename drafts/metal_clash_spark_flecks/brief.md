# Brief — metal_clash_spark_flecks (draft 3)

## Brief (6 lines)

1. Role and where it plays: shared one-shot metal clash spark overlay at the contact point; no unit, caster or character pose baked in.
2. View, directions, cast/travel/impact split: side view, 1 direction facing east plus engine mirror; flecks only, no cast or travel part.
3. Size, frame count, fps, loop or one-shot: same 96x96 px transparent cell, 6 frames at 12 fps (~0.5 s), pivot (48, 48), one-shot; drop-in replacement for drafts 1 and 2.
4. Palette and light hue: white-yellow flecks #ffc040 -> #ffe9a0 -> #ffffff with a dim amber tail #b86a18; pale warm light only around each fleck.
5. Style, glow, clarity: soft 1 px dots with a short outward tail; subtle glow (mean 0.04-0.07); solid pixels, no scene haze.
6. Shape and beats: 10 seeded flecks scattered in a ring, never at the contact point; small first scatter -> outward drift -> only one ember remains, with no central core at any frame.

## Purpose of the follow-up

The owner preferred draft 2's small read and asked to remove the middle entirely: just white-yellow flecks flying apart. Draft 2 stays untouched for comparison.

## Suggestions (not applied)

- Drop to 8 flecks: even sparser if several clashes overlap on screen.
- Shorten to 4 frames at 12 fps: quicker pop if the 0.5 s drift still feels long.
- Use only #ffe9a0 and #ffffff: purer white-yellow if the amber tail still reads as a core colour.

## States

| state | frames | description |
|---|---|---|
| contact | 0 | first scattered flecks, no centre flash |
| peak | 1 | 10 white-yellow flecks with 1 px outward tails |
| spread | 2 | flecks drift outward |
| dissolve | 3-5 | fewer flecks, last frame keeps 1 px (<= 5% of peak) |

## Act

- Hit frame, weight, direction: frame 0, light (generic clash), dir 0 along facing.
- Poses/target/react: none; the game owns knockback.

## Craft targets

- No colour and no light within 3 px of the pivot in any frame.
- Peak about 21 px across the scattered ring; no core disc.
- Subtle glow: mean 0.04-0.07; clear solid pixels, no haze.
- Last-frame limit: <= 5% of peak pixels; no empty frame.
- Pivot (48, 48); mirror pivot (48, 48).

## Research

- Inherited from drafts 1-2: struck steel ejects incandescent particles that oxidize and cool - https://en.wikipedia.org/wiki/Spark_(fire)
- Inherited from drafts 1-2: hot solid particles glow red/orange/yellow/white and larger ones last longer - https://en.wikipedia.org/wiki/Spark_(fire)
- Reference image or pixelfx id: none; redrawn from draft 2 with the core removed, no reuse.
