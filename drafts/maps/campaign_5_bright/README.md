# Bộ map sáng — campaign 5 (bản thay thế)

Tạo ngày 02/12/2026 sau khi đo độ tương phản: 3 map cũ (`assets/map_campaign_5/`) có dải đất chơi tối (62–95/255), làm stickman đen bị chìm. Bộ này thay thế bằng nền sáng, mục tiêu dải đất chơi ≥ 150/255.

## Nguyên tắc

- **Unit không cố định.** Mỗi map là môi trường độc lập; unit/tượng/vật phẩm/nhà sẽ được gán linh hoạt khi triển khai. Brief chỉ nêu gợi ý thế mạnh, không ràng buộc.
- Mỗi map có palette, lớp cảnh, bố cục riêng; không lấy map nào làm mẫu, kể cả 2 map đã duyệt.
- Concept 16:9, 2K, pixel art 16-bit; không unit, không UI, không chữ, không vũ khí trong ảnh.
- Không ghi đè bản cũ: ảnh mới nằm ở `assets/map_campaign_5_bright/`.

## 3 map

| Map | Tên | Đặc trưng | Gợi ý thế mạnh (không cố định) |
|---|---|---|---|
| 1 | Pale Bastion | Thành trì đá vôi trắng xám, vỡ nứt ở giữa | Điểm vỡ dồn mục tiêu; hợp thế thủ hoặc AoE |
| 2 | Pale Marsh | Đầm cạn bùn trắng, nước xanh nhạt, sậy vàng nhạt | Bãi nổi hẹp gom cụm; hợp giữ tuyến hoặc AoE |
| 3 | Sunlit Steppe | Thảo nguyên xanh nắng, trời xanh nhạt, đá sáng rải rác | Sân mở, tầm nhìn dài; hợp đòn quét hoặc bắn xa |

## Trạng thái

- Concept đã sinh ngày 02/12/2026: `assets/map_campaign_5_bright/` (không commit), node/credit trong `STATE.md`.
- Độ sáng dải đất chơi: Pale Bastion 195,2 / Pale Marsh 224,5 / Sunlit Steppe 190,1 — đều sáng hơn hẳn bộ cũ (62–95).
- Đang chờ duyệt trực quan. Chưa chọn bộ cũ hay bộ sáng làm campaign chính thức.
- **Bản kế tiếp:** `drafts/maps/campaign_5_bright_v2/` — giảm sáng vừa, mood hoàng hôn/đêm trăng/chiều muộn, Pale Bastion phẳng 2D hơn. Bộ trong thư mục này giữ làm bản so sánh.
- Recipe backup theo rule 4: `drafts/image_recipes/map_campaign_5_bright/provenance.json`.
