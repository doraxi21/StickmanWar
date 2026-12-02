# STATE — dusk_dust_wind

## Draft

- Name: `dusk_dust_wind`
- Brief: `drafts/dusk_dust_wind/brief.md`
- Phase: review
- Owner request: weather bụi/gió hoàng hôn cho Pale Bastion, visual-only, 0 credit (skill `beanfx`).
- Last tracked commit: `849320d` (trước draft này)

## Decisions

- 2026-12-02/intake: weather overlay là ambient loop, không caster/target, không chia cast/travel/impact.
- 2026-12-02/intake: side view 1 hướng, gió cố định sang phải; engine không flip (`runtime_mirror: false`, sheet `west` trỏ cùng file).
- 2026-12-02/intake: cell 192×108, 48 frame @ 24 fps, loop kín, pivot `(0, 108)`.
- 2026-12-02/intake: palette hoàng hôn khô 5 bậc + 2 màu nắng; haze dùng alpha thấp, hạt bụi opaque.
- 2026-12-02/intake: glow subtle, clarity balanced; giữ trống ≥2 px quanh cell, cửa sổ biên 2→16 px.
- 2026-12-02/plan: mọi chuyển động dùng hàm tuần hoàn chu kỳ 48 frame; tốc độ trôi 4 px/frame để `f=48` trùng `f=0`.
- 2026-12-02/plan: dải bụi vẽ theo cột với mật độ noise + gust; grit nảy theo saltation; wisp dùng `fxkit.puff` trên grid gương để nắng đến từ phải.
- 2026-12-02/build: bỏ 5 vệt haze trên cao, còn 6 vệt dài alpha thấp để không đọc thành mưa.
- 2026-12-02/build: glint bắt nắng lặp qua mép loop bằng birth `f0` và `f0 - FRAMES`.
- 2026-12-02/review: light cover 3,2 % thấp hơn hàng `balanced` 20–40 % vì đây là lớp thời tiết không tự phát sáng; clarity đánh giá bằng mây bụi alpha (colour cover 10,1 %), không bằng diện tích sáng. Mean 0,063 vẫn trong hàng `subtle` 0,04–0,07.

## Open questions

- Chờ owner duyệt hình: đọc dải bụi ở 1x, hướng gió, mật độ, và mức haze.
- Nếu cần dày hơn cho sandstorm: tăng density/haze, không tăng glow.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed
- review: pending (chờ owner)
- export: passed (sheet + JSON + preview đã ghi)
- retro: pending

## Metrics

- Size, frames, fps, loop: 192×108, 48 frame, 24 fps, loop
- Peak frame and pixels: f30, 2588 px
- Colour cover median: 10,1 % cell
- Light cover median: 3,2 % bbox (weather layer, non-emissive)
- Mean median: 0,063 (subtle range 0,04–0,07)
- Last-frame share: n/a (loop)
- Loop seam: 1506 px, median step 1477 px (seam ≈ 1 step)
- Edge margins: colour và light đều trống ở ring ngoài; cửa sổ biên 2→16 px
- Pivot: `(0, 108)`
- Sheet files: `dusk_dust_wind.png`, `_color.png`, `_light.png`, `.json`, `preview.gif`, `contact.png`, `strip.png`, `peak_1x/4x.png`, `peak_base.png`

## Next step

- Owner duyệt contact/gif; nếu đạt, chuyển `phase: done` và chốt kit README. Nếu chưa, sửa một điểm lớn nhất (mật độ dải hoặc độ dày haze) rồi build lại.

## Lessons

- Hàm thời gian phải có chu kỳ đúng bằng số frame; nếu không, seam loop sẽ lộ dù `ex.check` chỉ so frame cuối với frame đầu.
- Đặt cửa sổ biên vào cả màu và light để vừa qua edge check vừa không cắt dải bụi giữa cell.
- Với lớp thời tiết, đừng ép light cover theo hàng `balanced`: bụi không phát sáng, chỉ viền bắt nắng.
