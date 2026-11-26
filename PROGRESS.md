# Tiến trình Stickfront

Đọc cùng [kiến trúc đã chốt](HANDOFF.md). Cập nhật bảng khi một mốc có kết quả kiểm chứng hoặc có trở ngại ảnh hưởng đến bước tiếp theo.

| Mốc | Trạng thái | Bằng chứng hoặc tiêu chí hoàn thành |
|---|---|---|
| 1. Lõi TypeScript & Demo Offline Màn 1 | Hoàn thành | Đã chuyển lõi mô phỏng sang `packages/game/game.ts` và `packages/game/level1.ts`, bỏ wrapper demo cũ `src/game.mjs`. Bộ test Node và `npm run check` vượt qua; vòng chơi Màn 1 trên trình duyệt đã kiểm tra tuyển quân, chọn đơn vị/nhóm, công/rút và chơi lại. |
| 2. Online 1v1 cùng máy | Chưa bắt đầu | Hai tab vào cùng phòng và thấy cùng kết quả. |
| 3. Online qua Internet | Chưa bắt đầu | Hai máy hoàn thành trận và kết nối lại đúng phòng. |

**Trọng tâm hiện tại — Offline Màn 1 (Kiếm sĩ):** Đã có bản chơi thử cục bộ với 3 thợ và 4 mỏ mỗi phe, lệnh tổng/nhóm, hộ tống mỏ địch, thưởng tượng (75% / 50% / 25%) và AI gom quân công/rút. Bước tiếp theo: chơi thử cân bằng Màn 1 trước khi triển khai Màn 2 (Cung thủ). Hai mốc Online thực hiện sau nhánh Offline.
