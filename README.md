# Stickfront — frontend gameplay demo

Demo 1v1 cục bộ bằng HTML/CSS, Canvas 2D và JavaScript thuần, với lõi luật chơi TypeScript. Đây là mô phỏng để đánh giá vòng lặp gameplay, chưa phải multiplayer.

## Chạy thử

Cần Node.js 22 trở lên. Trong thư mục project chạy `npm install` để cài TypeScript, sau đó chạy `npm start`, sau đó mở http://127.0.0.1:4173. Dừng server bằng Ctrl+C.

- Màn 1 bắt đầu với 500 vàng, 3 thợ, 4 mỏ và 1 kiếm sĩ mỗi bên. Phím 2 tuyển kiếm sĩ. Q thủ, W rút, E công; Space tạm dừng.
- Chọn từng đơn vị trên bản đồ hoặc bằng các nút có số, rồi chọn lệnh riêng và vị trí. Gửi một thợ cùng hai kiếm sĩ ở gần tới một mỏ địch còn trống. Esc hủy chọn điểm.
- Khi địch vào vùng nhà, thợ tự rút. Chỉ định lại mỏ để ép đào trong nguy hiểm. Toàn quân Rút hủy ép đào. Tượng có 1.600 máu; ba vạch thưởng ở 75%, 50%, 25%.
- Thông số kinh tế và nhịp tấn công của bot dùng để chơi thử. Xem [tiến trình](PROGRESS.md), [bàn giao](HANDOFF.md), [đặc tả gameplay](docs/GAMEPLAY.md) và [đặc tả đơn vị](docs/UNITS.md).

## Kiểm tra

```powershell
npm test
npm run check
./tests/Validate-ProjectRules.ps1
./tests/Validate-Skills.ps1
git diff --check
```

Các test Node kiểm tra lõi dùng chung và luật Màn 1 (kinh tế, tuyển quân, lệnh toàn quân/nhóm, hộ tống, tự rút, chiến đấu, kết thúc trận, pause/reset và dữ liệu thời gian không hợp lệ). Khi kiểm thử giao diện trên trình duyệt, đối chiếu theo [checklist trình duyệt](tests/Browser-Checklist.md). Hai validator PowerShell kiểm tra quy tắc project và cài đặt skill trên máy hiện tại, không thay thế kiểm thử game trong trình duyệt.
