# Stickfront · Bàn giao triển khai web game 1v1

**Bắt đầu từ mốc 1 — tách luật chơi sang TypeScript và giữ trận với bot chơi được.** Mục tiêu cuối là hai người trên hai máy vào cùng phòng qua Internet, mỗi người điều khiển quân riêng và cùng thấy kết quả khi một căn cứ bị phá.

## Điểm xuất phát ngày 20/11/2026

Bản demo làm mốc là commit `7047171` trên nhánh `main`. Khi tiếp nhận, đọc [quy tắc project](AGENTS.md), kiểm tra `git status` và `git log -5 --oneline` để tính cả thay đổi sau mốc này.

| Đọc file | Điều cần biết trước khi sửa |
|---|---|
| [Luật chơi](src/game.mjs) | Chứa trạng thái trận, tuyển quân, mệnh lệnh, bước mô phỏng và quyết định tuyển quân của bot. Đây là điểm bắt đầu của mốc 1. |
| [Điều khiển trình duyệt](src/app.mjs) | Nối nút bấm và phím tắt với mô phỏng. Hiện trình duyệt tự chạy trận và tự tạm dừng khi chuyển tab. |
| [Hình ảnh](src/draw.mjs) | Canvas vẽ chiến trường, SVG vẽ biểu tượng quân. Assets tạm đủ dùng trong cả ba mốc. |
| [Server demo](server.mjs) | Phục vụ file web qua HTTP. Hiện hai tab mở hai trận với bot độc lập. |
| [Test gameplay](tests/game.test.mjs) và [checklist trình duyệt](tests/Browser-Checklist.md) | Mốc đối chiếu hành vi khi chuyển lõi. Xem [README](README.md) để chạy demo và tra phím điều khiển. |

Với Node.js 22 trở lên, chạy `npm start` từ gốc repo rồi mở `http://127.0.0.1:4173`. Mỗi bên bắt đầu với 500 vàng, hai thợ mỏ và một kiếm sĩ. Bốn loại quân gồm thợ mỏ, kiếm sĩ, lính khiên, cung thủ. Ba lệnh là phòng thủ, giữ vị trí và tấn công. Căn cứ có 1.600 máu. Những con số này là thông số demo để kiểm tra hồi quy, có thể cân bằng sau.

## Kiến trúc đã thống nhất

Giữ một Git repo. Các đường dẫn bên dưới là **cấu trúc đích**.

| Thư mục | Công nghệ và trách nhiệm |
|---|---|
| `apps/web/` | TypeScript, HTML/CSS, Canvas 2D và Vite. Client nhận thao tác, gửi lệnh và vẽ trạng thái trận. |
| `apps/server/` | Node.js, TypeScript và Colyseus qua WebSocket. Mỗi phòng có hai người. Server gắn kết nối với người chơi, chạy mô phỏng và gửi trạng thái cho cả hai. |
| `packages/game/` | Luật chiến đấu và kinh tế bằng TypeScript, độc lập với DOM, Canvas và kết nối mạng. Trận với bot và phòng online dùng chung bộ luật. |
| `tests/` | Kiểm tra luật chơi, sau đó bổ sung kiểm thử đồng bộ giữa hai client. |

Ví dụ, khi A tuyển kiếm sĩ, client A gửi loại quân muốn tuyển. Server xác định người gửi, kiểm tra vàng và giới hạn quân, trừ tiền và tạo quân trong cùng một lần xử lý. Hai client nhận kết quả từ phòng. Đồng hồ mô phỏng online chạy trên server, nên khi A chuyển tab, B vẫn chơi tiếp. Vàng, quân, máu căn cứ và kết quả nằm trong bộ nhớ phòng. Bản đầu dùng mã phòng. Tài khoản và lưu lịch sử có thể bàn khi cần.

Phạm vi hiện tại là **1v1**. Các ý tưởng 2v2, chiếm tài nguyên giữa bản đồ, thả thính và phân thắng thua theo vàng khi hết giờ được để lại cho giai đoạn sau. Đồng hồ demo chỉ hiển thị thời lượng trận.

## Thứ tự triển khai và cách biết đã xong

1. **Lõi TypeScript, demo cục bộ.** Chạy bộ test hiện tại làm mốc. Chuyển luật trong `src/game.mjs` vào `packages/game/`, nối demo và test vào cùng lõi. Để quyết định của bot ở chế độ chơi với máy để sau này phòng hai người có thể dùng cùng bước mô phỏng. Hoàn thành khi kiểm tra kiểu và test vượt qua, đồng thời chơi được vòng tuyển quân → ra lệnh → giao tranh → kết thúc và chơi lại trên trình duyệt.
2. **Online 1v1 trên cùng máy.** Tab A tạo phòng, tab B nhập mã. Hai người tiêu vàng và điều khiển quân độc lập. Kiểm tra thiếu vàng, phòng đã đủ người và chuyển tab giữa trận. Hoàn thành khi hai tab thấy cùng quân, máu căn cứ và đội thắng theo kết quả server.
3. **Online qua Internet.** Chạy frontend và server ở môi trường thử nghiệm. Hai người trên hai máy chơi trọn một trận. Thử ngắt kết nối và vào lại đúng phòng, đúng người chơi với trạng thái hiện hành. Ghi rõ kết quả quan sát trên hai máy.

Sau mỗi thay đổi, cập nhật test liên quan và tạo commit theo quy tắc project. Với checkout tại thời điểm bàn giao, chạy `npm test`, `npm run check`, `./tests/Validate-ProjectRules.ps1`, `./tests/Validate-Skills.ps1` và `git diff --check`. Lệnh `npm run check` hiện kiểm tra cú pháp JavaScript. Khi thêm TypeScript ở mốc 1, bổ sung kiểm tra kiểu.

**Câu mở đầu cho chat mới**

> Đọc AGENTS.md và HANDOFF.md trong project Stickfront, đối chiếu với repo hiện tại rồi triển khai mốc 1. Giữ demo với bot chơi được, cập nhật test, chạy validation và commit trước khi bàn giao.
