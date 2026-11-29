# Brief — metal_clash_spark

## Brief (6 lines)

1. Role and where it plays: one-shot impact/hit spark for a metal-on-metal clash; common VFX overlay spawned at the contact point, not bound to a unit and with no caster.
2. View, directions, cast/travel/impact split: side view, 1 direction facing east plus engine mirror; single impact anchor, no cast or travel part.
3. Size, frame count, fps, loop or one-shot: 96x96 px; 6 frames at 12 fps (~0.5 s); one-shot with a 1-2 frame peak; transparent RGBA.
4. Palette and light hue: warm ember ramp #3a1020 -> #8a2a18 -> #e0601c -> #ffc040 -> #fff4d0; warm orange light, white reserved for the hottest cores.
5. Style, glow, clarity: soft (1 px rims, smooth additive light), medium glow, clear (solid colour pixels, no scene haze).
6. Shape and beats: branching fan of hot metal streaks; tight flash at contact -> fan spreads with forked embers -> sparks cool, dim and die without an empty frame.

## Suggestions

- Timing: 12 fps / 6 frames; alternative 24 fps / 12 frames for a smoother but twice-as-large sheet.
- Glow: medium; alternative subtle for a busy screen with many effects.
- Clarity: clear; alternative balanced with a small heat pool around the peak.
- Density: 8-10 streaks plus 2-3 forks; alternative 4-6 for a cleaner read at 1x.
- Act: light hit (~0.05 s freeze); alternative heavy for a heavier clash with a longer freeze and shake.
- Size: 96x96 px; alternative 64x64 px for crisper pixels and a cheaper sheet.

## States

| state | frames | description |
|---|---|---|
| contact | 0 | tight flash and the first fan of hot streaks |
| peak | 1 | full branching fan, white-hot orange core |
| spread | 2 | streaks reach full length, a few fork |
| dissolve | 3-5 | embers cool and dim, last frame keeps <= 4% of peak pixels (kit POP limit) |

## Act

- Hit frame, weight, direction: frame 0, light (generic clash), dir 0 along facing.
- Poses (windup, release, recover): none (effect is shared, no character pose baked in).
- Target and react: none specified; the game owns any knockback.
- Freeze, shake, push, flash, sound: light freeze ~0.05 s, small shake, no push baked in, `hit_light` cue.

## Craft targets

- Glow level and mean range: medium, mean 0.06-0.10.
- Clarity and cover range: clear, cover 5-20%.
- Last-frame limit: <= 4% of peak pixels (beanfx export checker).
- Edge margin: no colour or light above 0.02 on the cell edge.
- Pivot: contact point at (48, 48).

## Research

- Finding 1: a spark is an incandescent particle; struck steel particles become red hot and melt into globules - https://en.wikipedia.org/wiki/Spark_(fire)
- Finding 2: carbon in carbon steel burns explosively in the hot iron and produces branching sparks - https://en.wikipedia.org/wiki/Spark_(fire)
- Finding 3: grinder particles are ejected, oxidize, glow hot, then cool by convection and radiation - https://emergent-scientist.edp-open.org/articles/emsci/full_html/2019/01/emsci180006/emsci180006.html
- Finding 4: solid-particle spark colour follows black-body radiation (red/orange, gold, white) and larger particles last longer - https://en.wikipedia.org/wiki/Spark_(fire)
- Reference image or pixelfx id: none; drawn from scratch.
