# StickmanWar

**StickmanWar** là tựa game chiến thuật thời gian thực 2D đối kháng **1v1** chơi trực tiếp trên trình duyệt. Người chơi khai thác vàng, chiêu mộ đội quân, điều khiển đội hình, tung phép thuật chiến thuật, tranh đoạt tiếp tế và ứng phó với những biến cố bất ngờ giữa chiến trường để đánh sập tượng của đối phương.

---

## Chế độ chơi

### Offline — Chiến dịch 5 màn
Vượt qua 5 vùng đất khác nhau với độ khó và chiến thuật AI tăng dần:
1. **Thảo Nguyên Bình Minh**
2. **Hẻm Núi Hoàng Hôn**
3. **Đêm Băng Giá**
4. **Phế Tích Cổ Ngữ**
5. **Thành Trì Núi Lửa**

### Online / LAN — Đấu 1v1 đối xứng
- **Cân bằng tuyệt đối:** Tài nguyên, giá quân, máu tượng và vị trí mỏ vàng đối xứng gương 100% giữa hai bên; cả hai người chơi đều thấy quân mình xuất phát từ bên trái.
- **Sảnh phòng & Ghép trận:** Danh sách phòng chờ trực tiếp, tạo phòng tùy chọn mật khẩu, vào nhanh bằng mã mời 6 ký tự (bỏ qua mật khẩu) và nút **Ghép trận 1v1** tự động.
- **Phòng chờ & Tải trận đồng bộ:** Khóa chọn thế lực (Pack) độc quyền không trùng nhau, tùy chỉnh bản đồ và số lượt tạm dừng, màn hình tải trận đồng bộ để cả hai vào trận cùng lúc.
- **Tương tác trong trận:** Tạm dừng có giới hạn lượt & đếm ngược đồng bộ `3–2–1`, yêu cầu đồng thuận khi chơi lại nhanh hoặc trở lại phòng chờ, và hộp chat trong trận có màu tên theo Pack đang chọn.

---

## 4 Thế lực (Pack)

- **Order Cổ Điển** — Đội quân trật tự với tông xanh ngọc cổ điển.
- **Chaos Huyết Thiết** — Lực lượng hắc ám sắc đỏ sắt thép.
- **Sylvan Rừng Xanh** — Chiến binh cổ thụ mang sắc xanh rừng thẳm.
- **Inferno Dung Nham** — Quân đoàn lửa rực mang sắc cam dung nham.

---

## Hệ thống quân đội & Chiến thuật

### 6 Lớp đơn vị
- **Thợ mỏ:** Khai thác vàng tại các mỏ để duy trì kinh tế (không tốn giới hạn quân số).
- **Kiếm sĩ:** Cận chiến cơ động, có khả năng đỡ đòn và nhảy bổ mở giao tranh.
- **Cung thủ:** Xạ thủ tầm xa, bắn tên cầu vồng yểm trợ tuyến sau.
- **Giáo khiên:** Tanker tuyến đầu bền bỉ, đỡ đòn mạnh, biết phóng giáo và rút kiếm cận chiến.
- **Pháp sư:** Sát thương phép diện rộng mạnh mẽ bằng cầu lửa và nổ phép.
- **Khổng lồ:** Chiến binh hạng nặng càn quét diện rộng và phá tượng đối phương.

### 5 Phép hỗ trợ & Biến cố chiến trường
- **Phép hỗ trợ:** Khiên Quân, Khiên Tượng, Băng Gai (làm chậm), Sét Đánh (gây choáng) và Bom Nấm (nổ diện rộng).
- **Điều binh linh hoạt:** Ba lệnh toàn quân (**Rút / Thủ / Công**) kết hợp chế độ **Chọn nhóm (Micro)** để chỉ định riêng điểm công, điểm thủ hoặc ép thợ mỏ bám mỏ.
- **Hòm tiếp tế (Thính) & Sự kiện giữa trận:** Tranh đoạt hòm tiếp tế rơi ở trung tâm bản đồ để nhận vàng hoặc phép, đồng thời đối mặt các sự kiện bất ngờ giữa trận như sự xuất hiện của **Quỷ Chaos**.

---

## Tài liệu

- [Hướng dẫn cài đặt, chạy dự án, kiểm thử & deploy](docs/SETUP.md)
- [Đặc tả gameplay & cơ chế chiến đấu](docs/GAMEPLAY.md)
- [Đặc tả đơn vị](docs/UNITS.md)
- [Tiến trình dự án](PROGRESS.md)
