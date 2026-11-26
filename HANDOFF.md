# Stickfront · Bàn giao triển khai web game 1v1

**Đọc [PROGRESS.md](PROGRESS.md) để xác định mốc tiếp theo.** Mục tiêu cuối là hai người trên hai máy vào cùng phòng qua Internet, mỗi người điều khiển quân riêng và cùng thấy kết quả khi một căn cứ bị phá.

## Hiện trạng mã nguồn

Demo hiện tại là **Offline Màn 1 · Kiếm sĩ**, sử dụng lõi luật chơi TypeScript dùng chung trong `packages/game/`. Đọc [quy tắc project](AGENTS.md), kiểm tra `git status` và `git log -5 --oneline` trước khi chỉnh sửa.

| Đọc file | Điều cần biết trước khi sửa |
|---|---|
| [Luật Màn 1 & AI](packages/game/level1.ts) | Luật chiến dịch Màn 1 (mỏ vàng, hộ tống, tự rút khi có xâm nhập, thưởng máu tượng) và AI cục bộ. |
| [Lõi dùng chung](packages/game/game.ts) | Định nghĩa `TYPES`, `BASE_HP`, khởi tạo trận, tuyển quân và bước mô phỏng cơ bản. |
| [Điều khiển trình duyệt](src/app.mjs) | Nối nút bấm, chọn đơn vị/nhóm, chỉ điểm bản đồ và phím tắt với mô phỏng. Trình duyệt tự chạy trận và tự tạm dừng khi chuyển tab. |
| [Hình ảnh](src/draw.mjs) | Canvas vẽ chiến trường, SVG vẽ biểu tượng quân. Assets tạm đủ dùng trong cả ba mốc. |
| [Server demo](server.mjs) | Phục vụ file web qua HTTP. Hiện hai tab mở hai trận với bot độc lập. |
| [Test gameplay](tests/level1.test.mjs), [test lõi](tests/game.test.mjs) và [checklist trình duyệt](tests/Browser-Checklist.md) | Mốc đối chiếu hành vi và kiểm thử trình duyệt. Xem [README](README.md) để chạy demo và tra phím điều khiển. |

Với Node.js 22 trở lên, chạy `npm start` từ gốc repo rồi mở `http://127.0.0.1:4173`. Ở Màn 1 hiện tại, mỗi bên bắt đầu với 500 vàng, 3 thợ mỏ, 4 mỏ và 1 kiếm sĩ; ba lệnh toàn quân là **Phòng thủ (Q)**, **Rút lui (W)** và **Tấn công (E)**; căn cứ (tượng) có 1.600 máu với ba vạch thưởng ở 75%, 50%, 25%. Lộ trình mở quân ở các màn tiếp theo (Cung thủ, Giáo khiên, Pháp sư, Khổng lồ) nằm trong [đặc tả gameplay](docs/GAMEPLAY.md) và [đặc tả đơn vị](docs/UNITS.md).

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

1. **Lõi TypeScript, demo cục bộ (Đã hoàn thành).** Đã chuyển lõi mô phỏng vào `packages/game/game.ts` và `packages/game/level1.ts`, nối demo và bộ test vào cùng lõi TypeScript, đồng thời giữ AI cục bộ ở nhánh offline để phòng online hai người sau này dùng chung lõi mô phỏng.
2. **Online 1v1 trên cùng máy.** Tab A tạo phòng, tab B nhập mã. Hai người tiêu vàng và điều khiển quân độc lập. Kiểm tra thiếu vàng, phòng đã đủ người và chuyển tab giữa trận. Hoàn thành khi hai tab thấy cùng quân, máu căn cứ và đội thắng theo kết quả server.
3. **Online qua Internet.** Chạy frontend và server ở môi trường thử nghiệm. Hai người trên hai máy chơi trọn một trận. Thử ngắt kết nối và vào lại đúng phòng, đúng người chơi với trạng thái hiện hành. Ghi rõ kết quả quan sát trên hai máy.

Sau mỗi thay đổi, cập nhật test liên quan và tạo commit theo quy tắc project. Trước khi bàn giao, chạy `npm test`, `npm run check` (gồm `tsc --noEmit` và `node --check`), `./tests/Validate-ProjectRules.ps1`, `./tests/Validate-Skills.ps1` và `git diff --check`.

**Câu mở đầu cho chat mới**

> Đọc AGENTS.md và HANDOFF.md trong project Stickfront, đối chiếu với repo hiện tại rồi triển khai mốc tiếp theo trong PROGRESS.md. Giữ demo với bot chơi được, cập nhật test, chạy validation và commit trước khi bàn giao.
