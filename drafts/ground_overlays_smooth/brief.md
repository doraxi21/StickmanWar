# Brief — ground_overlays_smooth (smoother low-detail variants)

## Mục tiêu
- Tạo 2 biến thể overlay đất **mịn hơn, ít chi tiết hơn** từ 2 overlay currently approved-at-source (`output/ground_overlays/*_ground.png`).
- Đây là object/output riêng; **không ghi đè** overlay gốc, không ghi đè background, không tái dùng contract của object khác.
- Vẫn giữ nguyên kích thước 2560x1440, phần trên trong suốt và dải đất ở dưới để chồng lên background.

## Contract
- Input: `output/ground_overlays/ember_desert_ground.png`, `output/ground_overlays/frostreach_ground.png`.
- Output: `output/ground_overlays_smooth/ember_desert_ground_smooth.png`, `output/ground_overlays_smooth/frostreach_ground_smooth.png`.
- Alpha: giữ nguyên mask từ overlay gốc (binary, phần trên vẫn trong suốt hoàn toàn).
- Xử lý: deterministic in-project, không gọi Dreamina, không tốn credit.
- Mức giảm chi tiết: moderate — median filter làm mất nhiễu nhỏ, blur nhẹ, blend có giữ lại một phần chi tiết gốc, quantize palette số lượng thấp không dither.
- Preview: composite lên background tương ứng để tiện duyệt trực quan.

## Isolation
- Biến thể này chỉ lấy input từ overlay tương ứng của chính nó. Không dùng overlay/background kia làm mẫu, không kế thừa màu/timing từ hiệu ứng hay asset khác.
