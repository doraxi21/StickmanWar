# Đặc tả gameplay Stickfront

Ưu tiên triển khai chiến dịch Offline 1v1 (và mở rộng màn có tượng đặc trưng ở chế độ Online). Người chơi và Bot khai thác vàng, tuyển quân, sử dụng phép hỗ trợ định hướng, tranh đoạt thính tiếp tế rồi phá tượng đối phương về 0 máu. Tra vũ khí và hành vi chiến đấu từng lớp quân tại [đặc tả đơn vị](UNITS.md). Trạng thái triển khai thực tế nằm ở [tiến trình](../PROGRESS.md).

## Phân chia 3 khu vực mỗi bên & Bố trí mỏ vàng

Bản đồ đối xứng 2 nửa qua đường tâm `0`, mỗi bên gồm **3 khu vực**:

```text
[ An toàn ] | [ Phòng thủ (Tượng ở giữa) ] | [ Tấn công >>> 0 <<< Tấn công ] | [ Phòng thủ (Tượng ở giữa) ] | [ An toàn ]
```

- **Khu An toàn**: Địch không thể đi vào. Cung thủ và Pháp sư đứng ở mép khu an toàn có thể bắn ra ngoài để đẩy lùi/tiêu diệt địch. Quân cận chiến và thợ lùi sâu hơn bên trong.
- **Khu Phòng thủ**: Tượng mỗi phe đặt ở **chính giữa** khu phòng thủ.
- **Khu Tấn công**: Vùng giao tranh trung tuyến và tranh đoạt mỏ ngoài/thính.
- **Mỏ vàng (4 mỏ/phe, đan xen so le)**:
  - `1` mỏ nằm trong **khu An toàn**.
  - `1` mỏ nằm tại **ranh giao giữa An toàn–Phòng thủ và Tấn công**.
  - `2` mỏ nằm trong **khu Tấn công** (so le trên/dưới).
- **Thợ mỏ**: Mỗi bên khởi đầu với **1 thợ mặc định** (mua tối đa **4 thợ**, mỗi mỏ chỉ nhận 1 thợ).

## Chỉ huy toàn quân & Điều khiển nhóm riêng (Micro)

- **Lệnh toàn quân (`Rút / Thủ / Công`) luôn có mức ưu tiên cao nhất.** Mỗi lúc chỉ có một lệnh tổng hiệu lực; lệnh tổng mới thay lệnh tổng cũ và ghi đè các chỉ định riêng xung đột.
- **Chế độ chọn quân riêng**: Có nút bật chế độ chọn trên HUD (đổi con trỏ chuột). Người chơi click chọn 1 đơn vị hoặc quét chọn 1 nhóm (hiển thị vòng tròn dưới chân) rồi ra lệnh riêng ở thanh điều lệnh phụ nằm ngay dưới thanh lệnh tổng mà không ảnh hưởng toàn quân. Khi bỏ chọn hoặc bật lệnh tổng mới, đơn vị quay lại tuân theo lệnh tổng.
- **Ưu tiên đội hình**: Pháp sư và Cung thủ luôn ưu tiên giữ tuyến sau; Kiếm sĩ, Giáo khiên và Khổng lồ tiên phong đánh đầu.

### Quy tắc tự rút & Xuất kích theo tầng

1. **Tự rút của Thợ mỏ**: Khi có địch tràn vào khu Phòng thủ (dù không còn lính bảo vệ hay đang giao tranh với lính mình), thợ của cả hai bên mặc định tự rút về khu An toàn. Riêng người chơi nếu chọn thợ ở chế độ điều khiển riêng và chỉ định ép đào thì thợ ở lại đào — ngay khi bỏ chọn hoặc bật Rút toàn quân, thợ lập tức tự rút về khu An toàn.
2. **Cố thủ khu An toàn của Bot**: Khi Bot bị quét hết tuyến trước và mua mới Cung thủ/Pháp sư, chúng ở nguyên trong khu An toàn bắn ra ngoài, chỉ tiến ra triển khai sau khi Bot gọi thêm được `1–2` lính cận chiến đi trước.
3. **Thứ tự xuất kích của Người chơi**: Khi còn cờ Rút, cận chiến & thợ ở khu An toàn, chỉ cung/pháp sư bắn ra. Khi chuyển sang Thủ/Công: lính cận chiến lao ra trước → quân tầm xa tiến theo sau → thợ mỏ chỉ ra đào khi không còn địch trong vùng nguy hiểm (hoặc số địch `<= 1/2` đến `1/3` quân mình).

## Kinh tế, Điểm sức mạnh & AI Bot 4 mốc máu tượng

- **Kinh tế cơ bản**: Thu nhập nền mặc định (`50 vàng/giây`) + mỗi thợ đang đào cộng thêm (`100 vàng/giây`, cần cân bằng thực nghiệm qua playtest). Màn càng cao Bot có lợi thế vàng khởi đầu lớn hơn người chơi.
- **Chống lăn cầu tuyết (Comeback Boost của Bot)**: Khi toàn bộ lính chiến của Bot bị quét sạch và đang ở thế bất lợi, Bot kích hoạt tiếp viện khẩn `+200 vàng/giây trong 5 giây` (có thời gian hồi để tránh kéo dài vô hạn). Hết 5 giây nếu vẫn không đẩy lùi được người chơi, hiệu ứng tự tắt.
- **Điểm sức mạnh tổng (Power Score)**: Mỗi unit có một trọng số sức mạnh riêng (`Miner = 0`, `Sword = 10`, `Archer = 16`, `Sparta = 28`, `Mage = 45`, `Giant = 75`) để đánh giá tương quan lực lượng hai bên và điều phối hành vi Bot.
- **Đội hình theo màn**: Mỗi màn ưu tiên gọi 1 unit chủ lực của màn đó + 1 unit khung (`Sword`/`Archer`) + 1 unit phụ ngẫu nhiên, giữ form mở màn ổn định rồi tăng tiến theo tỷ lệ (ví dụ `3 Kiếm : 4 Cung` → `6 Kiếm : 8 Cung`).
- **4 mốc chiến thuật của Bot theo %HP tượng** (có biên độ ngẫu nhiên kết hợp tương quan Điểm sức mạnh):
  1. `75%–100% HP`: Ưu tiên Thủ; chỉ cử `2–5` quân thám thính/quấy rối tuyến trước; hầu như không dùng phép.
  2. `50%–75% HP`: Đẩy nhiều quân hơn sang Công nhưng vẫn giữ một phần ở lại Thủ; dùng phép hỗ trợ rất ít để ưu tiên vàng mua quân.
  3. `25%–50% HP`: Dốc toàn lực tấn công và sử dụng phép hỗ trợ thường xuyên hơn.
  4. `0%–25% HP`: Bảo toàn tổng điểm sức mạnh quanh vùng phòng thủ và xả phép mạnh để lật thế.

## Phép hỗ trợ định hướng (Tích trữ & Thi triển)

Ngoài triệu hồi lính, cả Người chơi và Bot có thể dùng vàng mua và tích trữ **4 phép hỗ trợ định hướng** (không dùng quả cầu lửa làm phép toàn cục):

1. **Tạo Khiên (`shield`)**: Tạo lá chắn hấp thụ sát thương cho quân mình trong vùng chọn.
2. **Làm Chậm (`slow`)**: Tạo vùng băng giá giảm tốc di chuyển & tốc đánh của địch.
3. **Sét Đánh (`lightning`)**: Giáng tia sét sát thương cao + choáng ngắn tại điểm chọn.
4. **Vụ Nổ (`explosion`)**: Kích nổ diện rộng sát thương lớn tại điểm chọn.

- **UI tích trữ**: Mỗi ô phép có nút dấu **`+`** ở góc phải trên để mua tích trữ nhiều lần (không bắt buộc dùng ngay) và hiển thị **số lượng đang có** ở góc phải dưới. Bấm vào ô phép sẽ chuyển con trỏ sang ngắm định hướng rồi click vị trí để tung chiêu.

## Sự kiện Thính tiếp tế (Supply Drop — mỗi 30 giây)

- Cứ khoảng mỗi **30 giây**, một hòm thính rơi xuống vùng giao tranh trung tuyến mang thưởng ngẫu nhiên (**`1000 vàng`** hoặc **phép hỗ trợ miễn phí**).
- Lính chạm thính sẽ nhặt và hiển thị biểu tượng thính trên đầu, phải **mang sống về tới tọa độ tâm tượng nhà mình** mới tính thu thập thành công (bị hạ giữa đường thì thính rơi ra tại chỗ để phe kia cướp).
- **Điều kiện tranh thính**: Người chơi phải đang bật lệnh tổng **Công** hoặc cử **nhóm điều khiển riêng** tiến ra thì lính mới chạy đi nhặt (không tự phá đội hình khi đang Thủ/Rút). Bot ưu tiên tranh thính và tập trung chặn cướp nếu người chơi nhặt trước.

## Phân biệt phe Người chơi vs Bot

- Ngoài bảng màu đội hình (Người chơi: đen thép – lam băng; Bot: đỏ thẫm – đồng tối), quân Bot có **phụ kiện phân biệt rõ về hình dáng** (sừng giáp/mào gai trên mũ chiến binh, khăn đỏ ở thợ mỏ, chóp vương miện hắc ám ở pháp sư/khổng lồ và tượng đá hắc diện thạch viền đỏ).
