# Brief — dusk_dust_wind (Pale Bastion weather burst)

Ngày chốt: 2026-12-02. Bản v2 chỉnh ngày 2026-12-03 theo phản hồi owner: bản trước "hơi dày" và "chạy liên tục"; bản này nhỏ/loãng hơn, chạy one-shot để engine nối các burst hoặc chạy đứt quãng.

## Trạng thái

- v1 — 192×108, 48 frame @ 24 fps, loop kín, 3 dải + grit + haze — đã bị **superseded**, không dùng tiếp.
- v2 — một cơn gust ngắn, one-shot, không loop; giữ nguyên cell 192×108 để khớp lớp phủ Pale Bastion.

## Brief (6 dòng)

1. **Vai trò và nơi chạy:** một cơn bụi/gió ngắn phủ thấp lên dải đất Pale Bastion; visual-only, engine tự quyết định có gắn modifier sau này hay không.
2. **Góc nhìn, hướng, chia cast/travel/impact:** side view, 1 hướng vẽ (gió thổi sang phải); không caster, không target, không chia phần.
3. **Kích thước, frame, fps, loop:** cell 192×108, 20 frame @ 24 fps (0,83 s), **one-shot**; pivot gốc dưới-trái `(0, 108)`.
4. **Palette và light hue:** shadow `#3a2438`, deep `#6b4630`, mid `#a9713f`, light `#d9a45f`, pale `#f2d7a2`; nắng chiều `#ffb45c`, core `#fff1cf` chỉ ở viền hứng nắng.
5. **Style, glow, clarity:** pixel art cứng, bụi opaque + viền pale 1 px, không dither trên hạt động; glow **subtle**; clarity **sparse** — hai dải rất mỏng sát mặt đất, không có mảng haze cao.
6. **Shape và beats:** gust vào nhanh, dày nhất ở giữa clip rồi tan trước frame cuối; hai hạt lắng giữ mặt đất đọc được, không kéo thành loop.

## Timeline (one-shot)

| state | frames | mô tả |
|---|---|---|
| `burst` | 0–19 | toàn bộ cơn gust 0,83 s; không tách state |

- `0–2`: vài hạt lắng, dải bụi bắt đầu nhú.
- `3–7`: gust dựng lên, hai dải mỏng chạy sang phải.
- `8–13`: đỉnh; viền hứng nắng rõ nhất, grit nảy nhiều nhất.
- `14–19`: tan dần; frame 19 gần như trống, engine xóa sprite.

## Chaining

- Engine gọi state `burst`, sau đó để trống **0,5–1,6 s** rồi gọi lại — đây là chế độ chạy đứt quãng.
- Muốn liền mạch hơn thì nối hai burst sát nhau; không cần seam vì mỗi burst tự tan.
- `end: remove`: frame cuối không được giữ làm trạng thái thường trú.

## Suggestions

- **Cell:** 192×108 giữ khớp lớp phủ; alternative 128×72 nhỏ hơn nhưng lệch tỉ lệ pixel so với kit.
- **Timing:** 24 fps / 20 frame; alternative 16 frame rẻ hơn nhưng gust gắt hơn.
- **Density:** 2 dải mỏng + ~14 grit; alternative 1 dải rất nhẹ nếu cần kín đáo hơn nữa.
- **Glow:** subtle; alternative medium cho cảm giác ma thuật hơn, không hợp mood hoàng hôn khô.
- **Clarity:** sparse; alternative balanced sẽ quay lại cảm giác dày như v1.

## Research

- Dust storm do gust front nâng bụi; hạt mịn đi lơ lửng (suspension), hạt thô nảy theo saltation và lăn theo creep; tầm nhìn giảm mạnh khi bụi dày — [Dust storm, Wikipedia](https://en.wikipedia.org/wiki/Dust_storm).
- Trong vận chuyển bởi gió, saltation chiếm khoảng 50–70%, suspension 30–40%, creep 5–25%; phần lớn cát di chuyển trong khoảng 50 cm sát mặt — [Aeolian processes, Wikipedia](https://en.wikipedia.org/wiki/Aeolian_processes).
- Gợn cát (ripple) chạy vuông góc với hướng gió; bước nảy quyết định khoảng cách gợn, nên dải bụi thấp có nhịp đều theo phương ngang — [Aeolian processes, Wikipedia](https://en.wikipedia.org/wiki/Aeolian_processes).
- Bụi mịn tán xạ ánh sáng: phía hứng nắng ấm và sáng hơn, phía khuất tối và ngả tím; với nắng thấp, viền trên của dải bụi bắt sáng mạnh nhất.
- Gió mạnh tạo dải bụi dài, đứt quãng theo từng con gust chứ không phải một khối đều; khoảng trống giữa các gust giúp đọc chuyển động ở 1x — đây là cơ sở cho bản one-shot.

## Craft targets

- Glow level: subtle, `light_gain` 1.0; đèn chỉ ở viền trên dải bụi và vài hạt bắt nắng.
- Clarity: sparse; colour cover mục tiêu khoảng 0,8–3,0 % cell, peak 400–900 px.
- Footprint: không vẽ cao quá `y = 88`; toàn bộ burst nằm sát mặt đất.
- Last-frame limit: frame 19 giữ ≤5 % pixel của peak (one-shot `end: remove`).
- Edge margin: giữ trống ít nhất 2 px quanh cell; cửa sổ biên tắt dần 2→16 px.
- Pivot: `(0, 108)` gốc dưới-trái.

## Ghi chú engine

- One-shot, hướng gió cố định sang phải, **không flip** theo facing unit.
- Trigger theo nhịp: burst → nghỉ 0,5–1,6 s → burst; có thể nối hai burst nếu muốn dày hơn.
- Có thể tile ngang; phần biên đã tắt dần nên engine chồng tile 2–4 px hoặc đặt một lớp duy nhất phủ dải đất.
- Không bake vào prop/map; đây là lớp thời tiết riêng.
