# Pale Bastion defense kit

Bộ prop phòng thủ cho chiến trường Pale Bastion. Đây là **các object độc lập**, không phải một tileset và không gắn cố định với unit nào.

## Nguyên tắc

- Mỗi prop có spec, palette, kích thước, pivot và collision riêng; không lấy prop này làm chuẩn cho prop khác.
- Prop là ảnh tĩnh pixel art, nền trong suốt; hiệu ứng (glow, rally, thời tiết) là overlay riêng, không bake vào prop.
- State `intact / damaged / destroyed` sẽ được chốt riêng cho từng prop sau khi dáng gốc được duyệt.
- Không thêm unit, UI, chữ hoặc mặt đất vào ảnh prop.

## Danh sách và thứ tự

| # | Asset | Vai trò | Trạng thái |
|---|---|---|---|
| 1 | `wood_barricade` | Rào gỗ chặn đường, HP thấp, có thể cháy | **3 state intact/damaged/destroyed đã tạo**, chờ duyệt hình |
| 2 | `stone_barricade` | Ụ đá chặn tên, HP cao | Chưa tạo |
| 3 | `spike_barricade` | Rào chông gây sát thương khi áp sát | Chưa tạo |
| 4 | `guard_statue` | Tượng vệ binh, aura giáp | Chưa tạo |
| 5 | `banner_monument` | Bia/cột cờ, buff rally | Chưa tạo |
| 6 | `dusk_dust_wind` | Hiệu ứng bụi/gió hoàng hôn | **Bản one-shot 20 frame đã tạo (0 credit, code-drawn)**, chờ duyệt hình v2 |

## Chi phí đã dùng

- `wood_barricade`: 12 credit (Dreamina, 1 ảnh 1:1 2K).
- `dusk_dust_wind`: 0 credit (dựng bằng Python/beanfx, không gọi model ảnh).
- Các prop còn lại: chưa sinh, chưa tốn credit. Giá mỗi ảnh dự kiến 12 credit; sẽ báo lại trước khi chạy.

## Đường dẫn

- Draft/spec/prompt: `drafts/pale_bastion_defense/<asset>/`
- Ảnh local: `assets/pale_bastion_defense/<asset>/` (không commit)
- Provenance mirror: `drafts/image_recipes/pale_bastion_defense/<asset>/provenance.json`
