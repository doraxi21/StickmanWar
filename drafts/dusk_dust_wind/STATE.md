# STATE — dusk_dust_wind

## Draft

- Name: `dusk_dust_wind`
- Brief: `drafts/dusk_dust_wind/brief.md`
- Phase: review v2
- Owner request: weather bụi/gió hoàng hôn cho Pale Bastion, visual-only, 0 credit (skill `beanfx`).
- Owner feedback 2026-12-03: bản v1 "hơi dày" và "chạy liên tục"; cần bản nhỏ/loãng, có thể nối hoặc chạy đứt quãng.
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
- 2026-12-03/review: v1 (192×108, 48 frame, loop kín) bị **superseded** vì dày và chạy liên tục.
- 2026-12-03/intake v2: giữ cell 192×108 để khớp lớp phủ; đổi sang **one-shot 20 frame @ 24 fps** (0,83 s), `LOOP=False`, `end: remove`.
- 2026-12-03/plan v2: chỉ còn 2 dải rất mỏng sát đất (h 2,3 và 1,5 px), ~14 grit, bỏ toàn bộ vệt haze cao; thêm 2 hạt lắng cố định để không frame nào trống.
- 2026-12-03/plan v2: gust có envelope lên nhanh – đỉnh giữa – tan trước frame cuối; engine trigger lại sau gap 0,5–1,6 s hoặc nối hai burst.
- 2026-12-03/build v2: preview gif thêm 0,5 s trống sau burst để thấy đúng nhịp đứt quãng; sheet vẫn chỉ 20 frame.

## Open questions

- Chờ owner duyệt hình v2: độ loãng, độ cao burst, và nhịp burst/gap.
- Nếu vẫn còn dày: giảm còn 1 dải hoặc hạ `h` dải dưới; không tăng glow.
- Nếu quá mỏng ở 1x: tăng nhẹ `h` hoặc thêm 1 dải thứ ba rất mỏng, không quay lại haze cao.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed
- review: pending (chờ owner duyệt v2)
- export: passed (sheet + JSON + preview đã ghi)
- retro: pending

## Metrics

- Size, frames, fps, loop: 192×108, 20 frame, 24 fps, one-shot (`loop: false`)
- Peak frame and pixels: f11, 547 px
- Colour cover median: 1,4 % cell
- Light cover median: 0,9 % bbox (weather layer, non-emissive)
- Mean median: 0,054 (subtle range 0,04–0,07)
- Last-frame share: 2 px, 0,4 % of peak (limit 5 %)
- Footprint: y 93–105; không có pixel phía trên `y = 88`
- Loop seam: n/a (one-shot); seam 0, median step 288 px chỉ để tham chiếu
- Edge margins: colour và light đều trống ở ring ngoài; cửa sổ biên 2→16 px
- Pivot: `(0, 108)`
- Sheet files: `dusk_dust_wind.png`, `_color.png`, `_light.png`, `.json`, `preview.gif`, `contact.png`, `strip.png`, `peak_1x/4x.png`, `peak_base.png`

## Next step

- Owner duyệt contact/gif v2. Nếu đạt, chuyển `phase: done`, cập nhật kit README và hỏi asset kế tiếp (`stone_barricade` 12 credit hoặc tượng/banner 24 credit).
- Nếu chưa, chỉnh một điểm lớn nhất (số dải hoặc độ dày) rồi build lại; giữ one-shot.

## Lessons

- Với weather "đứt quãng", one-shot + metadata `chainable`/`gap_s` rõ hơn loop kín: engine chủ động nhịp, asset không tự chạy mãi.
- `ex.check` cấm frame trống và yêu cầu frame cuối ≤5 % peak, nên one-shot cần một vài hạt lắng cố định ở cả frame đầu và frame cuối.
- `check_seeds` kiểm tra frame chẵn với seed khác, nên hạt lắng phải độc lập seed; hạt ngẫu nhiên chỉ dùng cho phần gust.
- Bỏ haze cao giảm mạnh cảm giác dày mà không cần giảm số dải quá tay.
- Preview gif nên thêm khoảng trống sau burst để người duyệt thấy nhịp chạy đứt quãng, tránh hiểu nhầm là loop liên tục.
