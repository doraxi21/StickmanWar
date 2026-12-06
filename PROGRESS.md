# Tiến trình StickmanWar

Đọc cùng [kiến trúc đã chốt](HANDOFF.md). Cập nhật bảng khi một mốc có kết quả kiểm chứng hoặc có trở ngại ảnh hưởng đến bước tiếp theo.

| Mốc | Trạng thái | Bằng chứng hoặc tiêu chí hoàn thành |
|---|---|---|
| 1. Nâng cấp `v3` HD Hi-Bit lên Project Chính & Lưu trữ `old/` | Hoàn thành | Tách ES Modules chuẩn tại `src/` (`config/`, `engine/`, `ui/`), gộp toàn bộ tài nguyên runtime sạch vào `assets/`, chuyển mã/animation/drafts/tests cũ sang `old/`. Chạy trực tiếp `npm start` tại `http://127.0.0.1:4173`. |
| 2. Cân bằng Chiến dịch 5 Màn, HUD Chia Đôi & Dual Map Offline/Online (Map 3) | Hoàn thành | Vàng khởi đầu ngang nhau `500◆`; Tượng Bot `+100 HP`/màn (`2500..2900`); giá unit riêng cho Bot (`-20%` unit chủ lực màn, `+5%` 4 unit còn lại; Người chơi giữ nguyên gốc); thu nhập Bot tăng dần (`+0/+3/+5/+7/+9` cả nền & thợ); nhịp tuyển Bot `1.25s / 0.9s`; khi bị tấn công Bot đánh liên tục không lùi (chỉ Thợ lùi), Cung/Pháp sư dàn 3 lớp trước/giao/sau khu Thủ–An toàn; chi viện quân miễn phí tách biệt hồi `60s` (`50–75%` x1 trừ Giant, `25–50%` x1 đủ 5 loại, `0–25%` 3/3/3/3 + 2 Giant vượt trần 24 unit); HUD chia đôi đối xứng 2 bên; sinh đủ `map.offline.json` & `map.online.json`. |
| 3. Mở rộng Đủ 5 Bản Đồ HD, 4 Pack Chơi Thật & Giao diện Trang chủ + BGM/SFX | Hoàn thành | Dựng đủ 5 bản đồ chiến dịch HD `6400×720` kèm 32 prop 2D Side-View mới (`Map 1 Thảo Nguyên`, `Map 2 Hẻm Núi`, `Map 3 Đêm Băng`, `Map 4 Tàn Tích Huyền Bí`, `Map 5 Pháo Đài Dung Nham`) và dual `map.offline.json`/`map.online.json`; dựng trọn 4 Pack chơi thật (`Order`, `Chaos`, `Sylvan`, `Inferno` — 24 bộ unit, 140 sprite sheet, 4 tượng, 4 khiên tượng); giao diện Trang chủ **StickmanWar** phong cách Midnight Citadel + Chọn Màn Offline + Chọn Pack + Setting + tổng hợp Nhạc nền (BGM) & Hiệu ứng chiến đấu (SFX). |
| 4. Multiplayer Online & Sự kiện (Event) | Sẵn sàng mở rộng | Đã có sẵn khung map đối xứng `map.online.json`, khóa chọn Pack độc quyền và HUD chia đôi 2 bên dùng chung. |

**Trọng tâm hiện tại:** Toàn bộ bản chơi Offline hoàn chỉnh của **StickmanWar** (5 bản đồ HD riêng biệt, 4 Pack quân độc lập, giao diện Trang chủ / Chọn Màn / Chọn Pack / Setting + Nhạc nền & SFX, cân bằng 5 màn & chi viện mốc HP) đã vượt qua toàn bộ bộ kiểm thử tự động.
