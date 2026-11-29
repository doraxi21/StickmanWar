# STATE — metal_clash_spark

## Draft

- Name: metal_clash_spark
- Brief: `drafts/metal_clash_spark/brief.md`
- Phase: intake
- Owner request: shared metal-on-metal clash spark effect, first of the common VFX set; no unit bound.
- Last tracked commit: 701339a

## Decisions

- 2026-11-29/intake: role is a one-shot hit/impact spark; the sheet is a standalone overlay with no caster.
- 2026-11-29/intake: side view, one direction plus mirror, per project PIPELINE.md.
- 2026-11-29/intake: owner chose 96x96 px, 12 fps / 6 frames, branching fan shape, warm ember palette.
- 2026-11-29/intake: soft style, medium glow, clear clarity, 8-10 streaks with 2-3 forks.
- 2026-11-29/intake: `setup.sh` could not run because bash is unavailable; the venv and kit imports were verified manually with PowerShell.

## Open questions

- Owner visual verdict on the peak frame and gif; pending (review phase).

## Gates

- intake: passed
- plan: pending
- build: pending
- verify: pending
- review: pending
- export: pending
- retro: pending

## Metrics

- Size, frames, fps, loop: 96x96, 6, 12, one-shot.
- Peak frame and pixels: pending.
- Cover median: pending.
- Mean median: pending.
- Last-frame share: pending.
- Edge margins: pending.
- Pivot: (48, 48).

## Next step

- Read `references/plan.md`, then record timeline, hit and target in this file.

## Lessons

- bash is not installed in this workspace; run the setup checks with PowerShell instead.
