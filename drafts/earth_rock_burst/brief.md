# Brief — earth_rock_burst

## Brief (6 lines)

1. Role and where it plays: one-shot ground-impact burst of dirt clods, angular rock chips and thin dust; a standalone effect, not bound to a unit or caster.
2. View, directions, cast/travel/impact split: side view, 1 direction facing east plus engine mirror; anchor at the bottom-centre contact point, debris flies upward and splits left/right, never a top-down radial burst.
3. Size, frame count, fps, loop or one-shot: 96x96 px, 8 frames at 12 fps (~0.67 s), transparent RGBA, one-shot with the peak at frame 2.
4. Palette and light hue: earth ramp #2b1d14 -> #6b4a2b -> #a87945, stone ramp #8a9096 -> #c9cdd0, dust #d9c8a8; no emissive light, no glow hue.
5. Style, glow, clarity: soft-edged 1 px chips and chunky clods; glow none (light sheet is zero); clear solid debris over a thin dithered dust haze.
6. Shape and beats: ground crack -> upward fan of clods, chips and dust -> highest spread at frame 2 -> ballistic fall -> a few motes settle out without an empty cell.

## Suggestions

- Density: 5 dirt clods, 6 angular chips and 3 dust puffs; alternative 3/4/2 for a cleaner read with many units.
- Act: light hit at frame 0, ~0.05 s freeze, small shake; no baked knockback.
- Cell: 96x96 with pivot (48, 88); alternative 128x96 if the upward arc needs more headroom.
- Timing: 12 fps / 8 frames; alternative 12 fps / 6 frames for a snappier pop.
- Dust: dithered, low-cover; alternative no dust for a hard rock-only read.

## States

| state | frames | description |
|---|---|---|
| contact | 0 | crack at the ground, first chips rise |
| burst | 1 | clods and chips lift, dust starts |
| peak | 2 | highest, widest fan of mixed debris |
| fall | 3-5 | debris splits farther and falls back |
| settle | 6-7 | a few motes and dust wisps, no empty frame |

## Act

- Hit frame, weight, direction: frame 0, light ground hit, dir 0 along facing.
- Poses: none (shared effect, no character baked in).
- Target and react: none; the game owns knockback and camera shake.

## Craft targets

- Pivot (48, 88); no colour on any cell edge; at least 6 px margin.
- Glow none: all light sheets zero; clarity clear for debris, dust may be dithered.
- Last-frame limit: <= 5% of peak pixels; no empty frame.
- Upward arc must be visible at 1x: peak debris height well above the ground anchor.

## Research

- Ejecta are particles thrown out of an area; an impact excavates ground and rock and sprays debris outward - https://en.wikipedia.org/wiki/Ejecta
- Ejecta particle sizes range from ash to lapilli to larger bombs; the blanket thins outward - https://en.wikipedia.org/wiki/Ejecta
- Soil clods fracture along planes of weakness into smaller clods - https://www.sciencedirect.com/science/article/pii/S0016706122004682
- Higher impact intensity produces more, smaller rock fragments with higher flying velocity - https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2022.998521/full
- Dust lifted from the surface travels in suspension while heavier grains saltate - https://en.wikipedia.org/wiki/Dust_storm
- Reference image or pixelfx id: none; drawn from scratch with the beanfx kit.
