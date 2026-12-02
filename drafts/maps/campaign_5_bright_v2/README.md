# Bộ map campaign 5 — v2 (hoàng hôn / đêm trăng / chiều muộn)

Tạo ngày 02/12/2026 sau feedback bộ `campaign_5_bright`: giữ hướng nền sáng để stickman đen nổi, nhưng giảm độ sáng vừa phải và đa dạng thời gian trong ngày. Bộ cũ vẫn giữ nguyên để so sánh, không ghi đè.

## Nguyên tắc

- **Unit không cố định.** Mỗi map là môi trường độc lập; unit/tượng/vật phẩm/nhà sẽ được gán linh hoạt khi triển khai. Brief chỉ nêu gợi ý thế mạnh, không ràng buộc.
- Mỗi map có palette, lớp cảnh, bố cục riêng; không lấy map nào làm mẫu.
- Concept 16:9, 2K, pixel art 16-bit; không unit, không UI, không chữ, không vũ khí trong ảnh.
- Dải đất chơi mục tiêu **165–180/255** (đo 75–100% chiều cao), đủ sáng cho silhouette đen nhưng dịu hơn bộ bright cũ.
- Pale Bastion phải là **dải tương tác phẳng, side-on 2D**, không sân 3D, không sàn nghiêng, không điểm tụ.

## 3 map

| Map | Tên | Mood | Đặc trưng | Gợi ý thế mạnh (không cố định) |
|---|---|---|---|---|
| 1 | Pale Bastion | Hoàng hôn sớm | Thành trì đá vôi trắng xám, vỡ nứt ở giữa; dải đất phẳng 2D | Điểm vỡ dồn mục tiêu; hợp thế thủ hoặc AoE |
| 2 | Pale Marsh | Đêm trăng | Đầm cạn bùn trắng, nước xanh nhạt, sậy vàng nhạt dưới trăng | Bãi nổi hẹp gom cụm; hợp giữ tuyến hoặc AoE |
| 3 | Sunlit Steppe | Chiều muộn còn nắng | Thảo nguyên xanh, nắng vàng thấp, đá sáng rải rác | Sân mở, tầm nhìn dài; hợp đòn quét hoặc bắn xa |

## Trạng thái

- Ảnh cuối nằm ở `assets/map_campaign_5_bright_v2/` (không commit).
- Đo dải đất 75–100%: Pale Bastion 180,6 / Pale Marsh 178,7 / Sunlit Steppe 165,4.
- Đang chờ duyệt trực quan, đặc biệt là độ phẳng của dải tương tác Pale Bastion.
- Recipe backup theo rule 4: `drafts/image_recipes/map_campaign_5_bright_v2/provenance.json`.
