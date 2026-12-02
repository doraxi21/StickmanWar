# Kế hoạch 5 màn — Stickfront campaign maps

Chốt ngày 02/12/2026 theo đề xuất đã duyệt. Concept cho 3 map mới đã sinh ngày 02/12/2026, đang chờ duyệt trực quan; art nằm ở `assets/map_campaign_5/` và không commit.

> **Đã có bộ thay thế sáng hơn:** `drafts/maps/campaign_5_bright/` (Pale Bastion, Pale Marsh, Sunlit Steppe). Bộ trong thư mục này giữ làm bản cũ để so sánh, không phải bản đang đề xuất dùng.

## Nguyên tắc

- 5 màn = 5 unit chiến đấu. **Thợ mỏ** là vai trò kinh tế xuất hiện ở mọi màn, không chiếm một màn riêng.
- Hai map đầu đã duyệt giữ nguyên; không chỉnh background hay overlay smooth của chúng.
- Mỗi map là thực thể độc lập: palette, lớp cảnh, độ cao đất, nhịp và overlay được chốt riêng. Không dùng map trước làm mẫu, không kế thừa thông số tự động.
- Quy ước chung ở cấp chiến dịch: concept 16:9, pixel art 16-bit, không unit/UI/chữ trong ảnh. Mọi giá trị cụ thể nằm trong brief riêng của từng map.

## Bảng màn

| Màn | Unit | Map | Trạng thái | Lý do ghép |
|---|---|---|---|---|
| 1 | Kiếm sĩ | Ember Desert | Đã duyệt (background + ground smooth) | Sa mạc mở, ít chỗ né → học áp sát/chém trực diện. |
| 2 | Cung thủ | Frostreach | Đã duyệt (background + ground smooth) | Tầm nhìn dài trên băng; địch trượt chậm khi áp sát → có thời gian bắn. |
| 3 | Giáo khiên | Rift Pass — Hẻm núi Gió | Concept đã sinh, chờ duyệt | Eo hẹp hợp thế thủ giữ tuyến, chọc giáo + làm chậm cộng hưởng. |
| 4 | Pháp sư | Sulfur Mire — Đầm lầy Phèn | Concept đã sinh, chờ duyệt | Địch bị ép lên bãi nổi hẹp → tụ cụm, AoE quét rõ. |
| 5 | Khổng lồ | Elderwood — Rừng Cổ | Concept đã sinh, chờ duyệt | Khoảng sân rộng để vung thân cây; cây cối là che chắn, không chắn gameplay. |

## Trình tự triển khai đề xuất

1. Duyệt concept từng map mới (đang chờ ý kiến trực quan).
2. Sau khi background được duyệt, mới làm overlay đất riêng cho từng map; chiều cao/mask không copy từ 2 map cũ.
3. Tích hợp gameplay theo unit tương ứng, validate sau mỗi bước.

## Liên kết

- `STATE.md`: node, credit, output.
- Prompt: `prompt_03_rift_pass.txt`, `prompt_04_sulfur_mire.txt`, `prompt_05_elderwood.txt`.
- Brief: `map_03_rift_pass.md`, `map_04_sulfur_mire.md`, `map_05_elderwood.md`.
- Art đã sinh: `assets/map_campaign_5/` (không commit) cùng `provenance.json`.
