# Brief — dusk_dust_wind (Pale Bastion weather overlay)

Ngày chốt: 2026-12-02. Weather visual-only, chưa gắn modifier gameplay.

## Brief (6 dòng)

1. **Vai trò và nơi chạy:** ambient loop phủ lên dải đất Pale Bastion trong một cơn gió hoàng hôn; chỉ visual, engine tự quyết định có gắn modifier sau này hay không.
2. **Góc nhìn, hướng, chia cast/travel/impact:** side view, 1 hướng vẽ (gió thổi sang phải); không caster, không target, không chia phần.
3. **Kích thước, frame, fps, loop:** cell 192×108, 48 frame @ 24 fps (2,0 s), loop kín; pivot gốc dưới-trái `(0, 108)`.
4. **Palette và light hue:** shadow `#3a2438`, deep `#6b4630`, mid `#a9713f`, light `#d9a45f`, pale `#f2d7a2`; nắng chiều `#ffb45c`, core `#fff1cf` chỉ ở viền hứng nắng.
5. **Style, glow, clarity:** pixel art cứng, bụi opaque + viền pale 1 px, không dither trên hạt động; glow **subtle** (bụi không tự phát sáng, chỉ bắt nắng); clarity **balanced** (haze thấp mỏng, phần lớn cell vẫn trống).
6. **Shape và beats:** ba dải gió thấp + grit nảy (saltation) + haze mỏng phía trên; gió vào từ trái, dày ở giữa cell, mỏng dần sang phải rồi nối về frame 0.

## Timeline (loop)

| state | frames | mô tả |
|---|---|---|
| `loop` | 0–47 | toàn bộ chu kỳ 2,0 s; không tách state |

- `0–11`: dải vào từ trái, thưa, grit bắt đầu nảy.
- `12–23`: dày lên giữa cell, haze thấp rõ hơn.
- `24–35`: đỉnh; dải dày nhất, viền nắng mạnh, grit nảy rõ.
- `36–47`: thoát sang phải, mỏng về trạng thái khớp frame 0.

## Suggestions

- **Cell:** 192×108; alternative 128×72 dày hơn nhưng ít chỗ thở, 256×144 nhiều chi tiết hơn nhưng nặng sheet.
- **Timing:** 24 fps / 48 frame; alternative 16 fps / 32 frame rẻ hơn nhưng gió giật hơn.
- **Density:** 3 dải + ~44 grit + ~21 wisp; alternative 5 dải đọc như bão nhưng dễ nhoè ở 1x.
- **Glow:** subtle; alternative medium cho cảm giác ma thuật hơn, không hợp mood hoàng hôn khô.
- **Clarity:** balanced; alternative hazy cho sandstorm, sẽ phủ bẩn dải đất sáng.

## Research

- Dust storm do gust front nâng bụi; hạt mịn đi lơ lửng (suspension), hạt thô nảy theo saltation và lăn theo creep; tầm nhìn giảm mạnh khi bụi dày — [Dust storm, Wikipedia](https://en.wikipedia.org/wiki/Dust_storm).
- Trong vận chuyển bởi gió, saltation chiếm khoảng 50–70%, suspension 30–40%, creep 5–25%; phần lớn cát di chuyển trong khoảng 50 cm sát mặt — [Aeolian processes, Wikipedia](https://en.wikipedia.org/wiki/Aeolian_processes).
- Gợn cát (ripple) chạy vuông góc với hướng gió; bước nảy quyết định khoảng cách gợn, nên dải bụi thấp có nhịp đều theo phương ngang — [Aeolian processes, Wikipedia](https://en.wikipedia.org/wiki/Aeolian_processes).
- Bụi mịn tán xạ ánh sáng: phía hứng nắng ấm và sáng hơn, phía khuất tối và ngả tím; với nắng thấp, viền trên của dải bụi bắt sáng mạnh nhất.
- Gió mạnh tạo dải bụi dài, đứt quãng theo từng con gust chứ không phải một khối đều; khoảng trống giữa các gust giúp đọc chuyển động ở 1x.

## Craft targets

- Glow level: subtle, `light_gain` 1.0; đèn chỉ ở viền trên dải bụi và vài hạt bắt nắng.
- Clarity: balanced; cover mục tiêu khoảng 8–18% cell.
- Last-frame limit: không áp dụng (loop).
- Edge margin: giữ trống ít nhất 2 px quanh cell; cửa sổ biên tắt dần 2→16 px.
- Pivot: `(0, 108)` gốc dưới-trái.

## Ghi chú engine

- Overlay lặp vô hạn; hướng gió cố định sang phải, **không flip** theo facing unit.
- Có thể tile ngang; phần biên đã tắt dần nên engine chồng tile 2–4 px hoặc đặt một lớp duy nhất phủ dải đất.
- Không bake vào prop/map; đây là lớp thời tiết riêng.
