# Tiến trình Stickfront

Đọc cùng [kiến trúc đã chốt](HANDOFF.md). Cập nhật bảng khi một mốc có kết quả kiểm chứng hoặc có trở ngại ảnh hưởng đến bước tiếp theo.

| Mốc | Trạng thái | Bằng chứng hoặc tiêu chí hoàn thành |
|---|---|---|
| Demo với bot | Hoàn thành | Commit `7047171`. 10 test gameplay đạt trước khi chuyển lõi. |
| 1. Lõi TypeScript | Hoàn thành | 11 test đạt. Chrome headless đã tuyển quân, tấn công, chạy tới khi căn cứ thất thủ và chơi lại. Đồng hồ test được tăng tốc. |
| 2. Online 1v1 cùng máy | Chưa bắt đầu | Hai tab vào cùng phòng và thấy cùng kết quả. |
| 3. Online qua Internet | Chưa bắt đầu | Hai máy hoàn thành trận và kết nối lại đúng phòng. |

Bước tiếp theo là **Offline màn 1 — Kiếm sĩ**. Đã đặc tả, chưa triển khai. Làm vòng chơi gồm ba thợ, bốn mỏ mỗi phe, lệnh toàn quân/nhóm, hộ tống và AI Công/Thủ/Rút. Đọc [gameplay](docs/GAMEPLAY.md) và [đơn vị](docs/UNITS.md). Hai mốc Online tiếp tục sau nhánh Offline.
