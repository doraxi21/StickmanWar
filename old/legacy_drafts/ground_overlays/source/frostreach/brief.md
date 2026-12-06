# Brief — ground_overlay_frostreach (bottom overlay)

## Mục tiêu
- Lớp đất phẳng overlay đặt lên phần dưới background Frostreach. Object riêng, không ghi đè background/map cũ.
- Dùng làm lớp tương tác chính và có thể lấy kích thước/mask để giới hạn di chuyển.

## Contract
- Kích thước: 2560x1440 PNG RGBA, cùng kích thước background `assets/map_concepts/frostreach.png`.
- Vùng đất: ~40% chiều cao từ đáy (khoảng 576px từ đáy), phần trên trong suốt.
- View: 2D side-view, dải đất ngang chạy hết chiều ngang.
- Style: pixel art 16-bit, crisp chunky pixels, limited palette, phù hợp Frostreach (tuyết, đất băng, đá lạnh, gồ ghề nhẹ).
- Chi tiết: đất phẳng nhìn chung, có vài vết nứt băng/tuyết, gồ ghề, đá/texture nhỏ; không có nhân vật, UI, text, castle.
- Output: `assets/ground_overlays/frostreach_ground.png` + provenance/manifest nếu cần. Draft/output media tách riêng.
- Route: Dreamina CLI `dreamina_gpt_image_2_5_flare`, quote trước khi chạy.

## Isolation
- Không tái dùng size/palette/timing từ object khác; chỉ tham chiếu mood Frostreach đã có.
