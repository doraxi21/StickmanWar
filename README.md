# Stickfront — frontend gameplay demo

Demo 1v1 cục bộ bằng HTML/CSS, Canvas 2D và JavaScript thuần, với lõi luật chơi TypeScript. Đây là mô phỏng để đánh giá vòng lặp gameplay, chưa phải multiplayer.

## Chạy thử

Cần Node.js 22 trở lên. Trong thư mục project chạy `npm install` để cài TypeScript, sau đó chạy `npm start`, sau đó mở http://127.0.0.1:4173. Dừng server bằng Ctrl+C.

- Tuyển quân bằng nút hoặc phím 1–4. Mỗi bên bắt đầu với 500 vàng, hai thợ mỏ và một kiếm sĩ.
- Thợ mỏ tạo 8 vàng/giây. Giới hạn 24 đơn vị mỗi bên. Tuyển quân tức thì.
- Q: phòng thủ/rút quân. W: giữ vị trí. E: tấn công. Quân tự đánh trong tầm.
- Space: tạm dừng. Chơi lại khôi phục trạng thái ban đầu.
- Phá căn cứ 1.600 máu để thắng. Đồng hồ chỉ đo thời lượng, không giới hạn trận.
- Đối thủ giả lập tuyển một quân mỗi 6 giây khi đủ vàng và luôn tấn công.
- Chuyển tab hoặc mở hướng dẫn tự tạm dừng.

## Phạm vi và hình ảnh

Assets tạm được vẽ bằng Canvas/SVG trong `src/draw.mjs`, không tải tài nguyên bên ngoài. Tham chiếu bố cục từ hình concept đã trao đổi: hai căn cứ đối diện, chiến trường ngang, bảng tuyển quân bên dưới; dùng bảng màu xanh xám và vàng đất. Giao diện co giãn cho màn hình nhỏ, ưu tiên desktop. Sau khi duyệt gameplay có thể làm assets riêng trong chat khác mà không phải chờ chúng để thử demo.

Chưa có online, 2v2, thính, điểm chiếm giữ, luật hết giờ, âm thanh hay lưu tiến trình. Lá cờ giữa bản đồ chỉ là trang trí. Combat một chiều đơn giản, quân có thể chồng lên nhau; thông số chưa cân bằng. Dữ liệu trong trình duyệt có thể sửa, không dùng mô phỏng này làm máy chủ tin cậy cho online.

## Kiểm tra

```powershell
npm test
npm run check
./tests/Validate-ProjectRules.ps1
./tests/Validate-Skills.ps1
git diff --check
```

Các test Node kiểm tra kinh tế, tuyển quân, lệnh đội hình, chiến đấu, kết thúc trận, pause/reset và dữ liệu thời gian không hợp lệ. Hai validator PowerShell kiểm tra quy tắc project và cài đặt skill trên máy hiện tại, không thay thế kiểm thử game trong trình duyệt.
