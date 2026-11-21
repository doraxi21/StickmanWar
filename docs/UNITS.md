# Đặc tả đơn vị Stickfront

Đây là thiết kế đích của chiến dịch Offline. Lệnh, vùng bản đồ, mỏ và điều kiện tự rút được định nghĩa trong [đặc tả gameplay](GAMEPLAY.md).

| Đơn vị | Vai trò và hành vi |
|---|---|
| Thợ mỏ | Khai thác mỏ được giao. Khi đi cùng đoàn công, thợ đào mỏ địch, còn lính giao tranh và đánh tượng. Thợ có thể bị hạ. |
| Kiếm sĩ | Tiên phong, áp sát và chém mỗi 0,5 giây khi có mục tiêu trong tầm. |
| Cung thủ | Giữ tuyến sau và bắn từ xa. Tên có thời gian bay để mục tiêu kịp phản ứng. |
| Giáo khiên | Khi công có thể ném giáo mở giao tranh rồi dùng kiếm và khiên. Khi thủ dùng khiên và chọc giáo mỗi 2 giây, gây sát thương và làm chậm. Nếu đối thủ áp sát được thì rút kiếm, chém mỗi 0,5 giây. |
| Pháp sư | Đứng tuyến sau, gây sát thương diện rộng quanh điểm trúng. |
| Khổng lồ | Cầm thân cây, di chuyển và ra đòn chậm, nhiều máu và có thể bị hạ. |

## Giáo và khiên

Dùng một trạng thái loại trừ lẫn nhau. Quy ước mã đề xuất: `0 = Held` (đang cầm), `1 = Stowed` (vẫn mang nhưng đã cất), `2 = Thrown` (đã ném). Lính cất giáo để rút kiếm vẫn có thể lấy lại giáo khi trở về thế thủ. Giáo đã ném chỉ được cấp lại khi lính thực sự vào vùng thủ nhà mình. Điểm thủ do người chơi đặt giữa sân không cấp giáo.

Khi tiến, lính có thể dừng để giơ khiên trước mũi tên đang đến rồi đi tiếp. Xét hướng và đường bay tại điểm va chạm: tên gặp mặt khiên chính diện bị chắn, tên vượt mép khiên rồi trúng người vẫn gây sát thương. Với kiếm, một lần chặn thành công nhát chém chính diện bắt đầu hồi chiêu đỡ kiếm 2 giây. Trong khoảng đó, nhát chém tiếp theo vẫn gây sát thương.

Tầm ném, khoảng cách bắt đầu giơ khiên, mức làm chậm, sát thương và bán kính phép cần được cân bằng khi chơi thử từng màn.
