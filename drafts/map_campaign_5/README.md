# Kế hoạch 5 màn — Stickfront campaign maps

Chốt ngày 02/12/2026 theo đề xuất đã duyệt. Đây là bản kế hoạch/thảo luận, chưa tạo art cho 3 map mới.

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
| 3 | Giáo khiên | Rift Pass — Hẻm núi Gió | Mới, chỉ có brief | Eo hẹp hợp thế thủ giữ tuyến, chọc giáo + làm chậm cộng hưởng. |
| 4 | Pháp sư | Sulfur Mire — Đầm lầy Phèn | Mới, chỉ có brief | Địch bị ép lên bãi nổi hẹp → tụ cụm, AoE quét rõ. |
| 5 | Khổng lồ | Elderwood — Rừng Cổ | Mới, chỉ có brief | Khoảng sân rộng để vung thân cây; cây cối là che chắn, không chắn gameplay. |

## Trình tự triển khai đề xuất

1. Chốt từng brief mới (đang chờ duyệt riêng từng map).
2. Sinh concept background riêng cho map 3 → 4 → 5, ghi provenance/credit riêng.
3. Sau khi background được duyệt, mới làm overlay đất riêng cho từng map; chiều cao/mask không copy từ 2 map cũ.
4. Tích hợp gameplay theo unit tương ứng, validate sau mỗi bước.

## Liên kết

- `map_03_rift_pass.md`
- `map_04_sulfur_mire.md`
- `map_05_elderwood.md`
