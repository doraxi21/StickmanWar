# Brief — ground_overlays_flat (flatter, lower-detail ground overlays)

## Mục tiêu
- Tạo 2 biến thể overlay đất **phẳng hơn, ít chi tiết hơn rõ rệt** từ overlay gốc, để thay thế lựa chọn bản smooth vừa rồi nếu user thấy vẫn gồ ghề.
- Đây là object/output riêng; **không ghi đè** overlay gốc, không ghi đè bản smooth, không ghi đè background.
- Vẫn giữ 2560x1440, phần trên trong suốt, dải đất ở dưới.

## Contract
- Input: `output/ground_overlays/ember_desert_ground.png`, `output/ground_overlays/frostreach_ground.png`.
- Output: `output/ground_overlays_flat/ember_desert_ground_flat.png`, `output/ground_overlays_flat/frostreach_ground_flat.png`.
- Alpha: giữ nguyên mask từ overlay gốc; ground bbox/chiều cao không đổi.
- Xử lý: deterministic in-project, 0 credit, không Dreamina.
- Params mạnh hơn bản smooth: median 15, Gaussian 3.0, wide blur 14, chỉ giữ 5% chi tiết gốc, quantize 18 màu, không dither.
- Preview: composite lên background tương ứng.

## Isolation
- Mỗi biến thể chỉ dùng overlay gốc tương ứng của chính nó. Không dùng bản smooth làm mẫu, không kế thừa contract của asset/VFX khác.
