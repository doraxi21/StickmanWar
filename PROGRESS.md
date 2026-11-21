# Tiến trình Stickfront

Đọc cùng [kiến trúc đã chốt](HANDOFF.md). Cập nhật bảng khi một mốc có kết quả kiểm chứng hoặc có trở ngại ảnh hưởng đến bước tiếp theo.

| Mốc | Trạng thái | Bằng chứng hoặc tiêu chí hoàn thành |
|---|---|---|
| Demo với bot | Hoàn thành | Commit `7047171`. 10 test gameplay đạt trước khi chuyển lõi. |
| 1. Lõi TypeScript | Hoàn thành | 11 test đạt. Chrome headless đã tuyển quân, tấn công, chạy tới khi căn cứ thất thủ và chơi lại. Đồng hồ test được tăng tốc. |
| 2. Online 1v1 cùng máy | Chưa bắt đầu | Hai tab vào cùng phòng và thấy cùng kết quả. |
| 3. Online qua Internet | Chưa bắt đầu | Hai máy hoàn thành trận và kết nối lại đúng phòng. |

**Offline màn 1 — Kiếm sĩ:** Đã có demo chơi được, 3 thợ và 4 mỏ mỗi phe, lệnh tổng/nhóm, hộ tống, thưởng tượng và AI gom quân rồi công/rút. Kiểm thử luật bằng Node và vòng chơi tăng tốc trên Chrome. Tiếp theo: chơi thử cân bằng màn 1 trước khi sang màn Cung thủ. Hai mốc Online để sau nhánh Offline.
