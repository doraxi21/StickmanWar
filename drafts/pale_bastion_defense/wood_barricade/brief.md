# Brief — wood_barricade (rào gỗ chặn đường)

1. **Vai trò:** prop chiến trường độc lập cho game stickman side-view; rào gỗ đặt trên dải đất để chặn đường đi, HP thấp, có thể bị phá hoặc cháy. Không gắn với unit nào, không có hành vi chiến đấu riêng, không phụ thuộc object khác. Ba state `intact` / `damaged` / `destroyed` dùng chung cell và pivot; hai state sau được dẫn xuất deterministic từ frame intact, 0 credit.
2. **Góc nhìn:** strict 2D side view, flat profile, facing none; pose tĩnh cho cả ba state; không animation, không hướng trái/phải.
3. **Kích thước:** cell 96x64 px RGBA, pivot `(48, 58)` trên đường chân; ba frame tĩnh (`intact`, `damaged`, `destroyed`); không fps, không loop.
4. **Palette:** palette gỗ sồi ấm riêng cho object này — contour `#1f0a07`, shadow `#3b1a07`, mid wood `#773b0b`, light wood `#b76002`, highlight `#f3bf7d`, dây thừng và đinh lấy trong cùng dải ấm; tối đa 16 màu sau pixel finish. Không dùng lại palette của prop khác.
5. **Style:** pixel art 1x, binary alpha, không dither, outline tối dày, 3 bước sáng tối; đọc rõ trên dải đất hoàng hôn Pale Bastion. Không glow, không shine, không soft shadow.
6. **Hình:** hai cọc gỗ nghiêng nhẹ, ba tấm ván ngang, một thanh chéo, dây thừng quấn mối nối, đinh tối nhỏ, đầu ván sứt; thế rào thấp và rộng hơn cao, silhouette liền một khối. Không chông sắt, không đá, không cờ, không nền, không mặt đất, không nhân vật, không chữ.

## Ghi chú riêng

- Object isolation: kích thước, palette, pivot, state và collision của rào gỗ này không áp dụng cho `stone_barricade`, `spike_barricade` hay bất kỳ prop nào khác.
- Ảnh nguồn: `drafts/pale_bastion_defense/wood_barricade/prompt/prompt.txt`; node `node_yy543vrmqw`.
