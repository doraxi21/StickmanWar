# Đặc tả gameplay Stickfront

Ưu tiên triển khai chiến dịch Offline 1v1. Người chơi và AI khai thác vàng, tuyển quân rồi phá tượng đối phương. Tra vũ khí và hành vi chiến đấu tại [đặc tả đơn vị](UNITS.md). Trạng thái triển khai thực tế nằm ở [tiến trình](../PROGRESS.md).

## Chỉ huy và ưu tiên lệnh

**Cả ba lệnh toàn quân (Công, Thủ, Rút) có cùng mức ưu tiên cao nhất trong phạm vi áp dụng.** Mỗi lúc chỉ có một lệnh tổng hiệu lực. Lệnh tổng mới thay lệnh tổng cũ và hủy nhiệm vụ riêng xung đột. Trong lúc lệnh tổng còn hiệu lực, chỉ định cá nhân hoặc nhóm phải phù hợp với lệnh đó: có thể chỉ điểm tiến công khi đang Công, nhưng không thể ra lệnh riêng đứng thủ trái với toàn quân Công. Lệnh riêng bị từ chối không được xếp hàng.

Công và Thủ điều khiển lính chiến; thợ tiếp tục theo quy tắc khai thác và tự bảo vệ bên dưới. Rút áp dụng cho cả lính và thợ, xóa chỉ định ép đào và đưa toàn bộ về khu an toàn. Với lệnh riêng, chọn đơn vị hoặc nhóm, chọn Công/Thủ rồi bấm vị trí. Con trỏ đổi thành kiếm, khiên hoặc cuốc; Esc hoặc chuột phải hủy chọn điểm.

### Thợ quyết định theo thứ tự từ trên xuống

1. Toàn quân Rút đang bật: bỏ nhiệm vụ và rút. Xóa cờ ép đào.
2. Người chơi chủ động chỉ định đào tiếp trong nguy hiểm: thợ tiếp tục đào dù bị đánh, cho đến khi có lệnh rút có hiệu lực hoặc đợt nguy hiểm kết thúc.
3. Thợ bị đánh trong vùng thủ: tự rút, kể cả khi còn lính bảo vệ. Thợ đang bị đánh ở mỏ địch cũng tự rút theo luật hộ tống.
4. Với nguy cơ xâm nhập vùng thủ nhà: ngay khi có địch vào vùng thủ, thợ tự rút về khu an toàn, kể cả khi còn lính mình bảo vệ và thợ chưa trúng đòn. Chỉ thợ được người chơi chỉ định đào tiếp trong đợt nguy hiểm này mới ở lại. Khi vùng thủ yên, thợ ở nhà có thể đào bình thường dù không có lính gác.
5. Thợ của AI Offline đã rút thì đợi **vùng thủ nhà AI hết địch** mới tự ra mỏ, kể cả khi viện quân xuất hiện hoặc thợ đã ngừng mất máu. Toàn quân Rút còn bật thì vẫn ở lại khu an toàn.

## Bản đồ, hộ tống và kinh tế

- Mỗi bên có vùng thủ cạnh tượng và khu an toàn phía sau. Địch không thể đi vào khu an toàn. Khi rút, cung thủ và pháp sư đứng ở mép để đánh xa, quân cận chiến và thợ lùi sâu hơn nhưng vẫn hiện diện. Đòn đánh xa đủ tầm vẫn gây sát thương. Đơn vị rời khu an toàn trở lại là mục tiêu bình thường.
- Ưu tiên đánh lính hoặc thợ địch có thể tiếp cận trong phạm vi giao chiến trước tượng. Quân cận chiến không vượt ranh giới để đuổi mục tiêu. Khi chỉ còn mục tiêu không thể tiếp cận, chúng đánh tượng.
- Mỗi phe khởi đầu với 3 thợ và 4 mỏ. Thợ nhận mỏ gần còn trống theo thứ tự đến, một chỗ cho mỗi mỏ. Nâng cấp về sau mở tối đa 4 thợ. Có thể chọn thợ rồi bấm vào mỏ cụ thể của phe mình hoặc đối phương.
- Gửi thợ sang mỏ địch cần 2 điểm hộ tống mỗi thợ. Một lính thường góp 1 điểm, khổng lồ góp 4. Ví dụ 1 khổng lồ + 2 lính thường đủ cho 3 thợ. Kiểm tra khi xuất phát và khi bổ sung thợ, chỉ tính lính còn sống, thực sự đi cùng và chưa cam kết cho đoàn khác. Nếu mất người dọc đường, báo thiếu hộ tống và chặn gửi thêm thợ. Khi địch uy hiếp mà không còn ai bảo vệ, áp dụng thứ tự tự rút ở trên.
- Lính đánh tượng nhận vàng nhỏ theo máu thực mất. Mỗi vạch máu bị phá thưởng lớn đúng một lần cho phe tấn công. Ba màn đầu có vạch 75%, 50%, 25%. Hai màn cuối có năm vạch ở 5/6, 4/6, 3/6, 2/6, 1/6 máu. Tượng về 0 kết thúc trận. Giá trị vàng cụ thể cần chơi thử.

## Chiến dịch và AI

| Màn | Quân mở thêm và ưu tiên khi đã đủ đội hình nền |
|---|---|
| 1 | Kiếm sĩ |
| 2 | Cung thủ |
| 3 | Giáo khiên |
| 4 | Pháp sư |
| 5 | Khổng lồ |

Mở quân cộng dồn. Mỗi màn có kịch bản tuyển theo kinh tế và số quân còn sống. Ví dụ, giữ tỷ lệ kiếm:cung là 1:2 khi tăng từ 2 kiếm + 4 cung lên 4 kiếm + 8 cung. Sau ngưỡng đội hình nền, xét vàng hiện có, chênh lệch lực lượng và quân chủ lực của màn để quyết định tuyển hay giữ vàng. FSM chỉ huy chuyển Thủ → Công khi đủ lực lượng, Công → Rút khi thiệt hại lớn hoặc mất tuyến trước, Rút → Thủ sau khi tập hợp. Tăng vàng miễn phí và viện quân theo ngưỡng máu là ý tưởng cân bằng để xem xét sau.
