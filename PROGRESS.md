# Tiến trình StickmanWar

Đọc cùng [kiến trúc đã chốt](HANDOFF.md). Cập nhật bảng khi một mốc có kết quả kiểm chứng hoặc có trở ngại ảnh hưởng đến bước tiếp theo.

| Mốc | Trạng thái | Bằng chứng hoặc tiêu chí hoàn thành |
|---|---|---|
| 1. Nâng cấp `v3` HD Hi-Bit lên Project Chính & Lưu trữ `old/` | Hoàn thành | Tách ES Modules chuẩn tại `src/` (`config/`, `engine/`, `ui/`), gộp toàn bộ tài nguyên runtime sạch vào `assets/`, chuyển mã/animation/drafts/tests cũ sang `old/`. Chạy trực tiếp `npm start` tại `http://127.0.0.1:4173`. |
| 2. Cân bằng Chiến dịch 5 Màn, HUD Chia Đôi & Dual Map Offline/Online (Map 3) | Hoàn thành | Vàng khởi đầu ngang nhau `500◆`; Tượng Bot `+100 HP`/màn (`2500..2900`); giá unit riêng cho Bot (`-20%` unit chủ lực màn, `+5%` 4 unit còn lại; Người chơi giữ nguyên gốc); thu nhập Bot tăng dần (`+0/+3/+5/+7/+9` cả nền & thợ); nhịp tuyển Bot `1.25s / 0.9s`; khi bị tấn công Bot đánh liên tục không lùi (chỉ Thợ lùi), Cung/Pháp sư dàn 3 lớp trước/giao/sau khu Thủ–An toàn; chi viện quân miễn phí tách biệt hồi `60s` (`50–75%` x1 trừ Giant, `25–50%` x1 đủ 5 loại, `0–25%` 3/3/3/3 + 2 Giant vượt trần 24 unit); HUD chia đôi đối xứng 2 bên; sinh đủ `map.offline.json` & `map.online.json`. |
| 3. Mở rộng Map 1, 2, 4, 5 & Chế độ Online/Event | Đang chờ bàn luận | Xây dựng 4 bản đồ chiến dịch còn lại, hệ thống Pack quân, Sự kiện trận đấu và nâng cấp UI/UX. |

**Trọng tâm hiện tại:** Project chính HD Hi-Bit (`1280×720`) với đầy đủ 6 unit × 2 phe độc lập (Order vs Chaos), 5 phép hỗ trợ, Thính `30s`, cân bằng Bot 5 màn và dual map Offline/Online cho Map 3 Đêm Băng đã vượt qua toàn bộ test tự động. Bước tiếp theo sẽ bàn chi tiết thiết kế Map 1, 2, 4, 5, Pack unit Online, Event và UI/UX.
