# Kiểm thử trình duyệt — Stickfront Demo (Màn 1)

Chạy `npm start` từ gốc repo rồi mở `http://127.0.0.1:4173`. Checklist này kiểm tra các hành vi giao diện và điều khiển ngoài phạm vi test Node.

## Giao diện, phím tắt và vòng đời trận

- Trạng thái khởi đầu: mỗi bên có 3 thợ mỏ, 4 mỏ và 1 kiếm sĩ; quân số `4 / 24`, vàng `500`, thu nhập `+24 vàng / giây`, máu tượng hai bên `1.600 / 1.600`, lệnh toàn quân mặc định là `Phòng thủ`.
- Tuyển kiếm sĩ bằng nút hoặc phím `2`: quân số tăng từ `4 / 24` lên `5 / 24`, trừ `150` vàng và hiện thông báo trạng thái. Nút tuyển bị khóa khi thiếu vàng, đủ 24 quân hoặc đang tạm dừng.
- Lệnh toàn quân & phím tắt: `Q` Phòng thủ, `W` Rút lui, `E` Tấn công cập nhật trạng thái nút (`aria-pressed`) và thanh trạng thái; các phím tắt vẫn hoạt động sau khi đã bấm vào nút khác. `Space` bật/tắt Tạm dừng; `Esc` hoặc chuột phải hủy chế độ chọn điểm.
- Tạm dừng & Hướng dẫn: bấm `Tạm dừng` làm đồng hồ ngừng chạy và khóa nút tuyển quân/lệnh; bấm `Tiếp tục` khôi phục bình thường. Mở `? Hướng dẫn` tự tạm dừng trận và chuyển focus vào hộp thoại; đóng hộp thoại khôi phục lại trạng thái tạm dừng trước đó.
- Chơi lại: bấm `Chơi lại` đưa máu hai căn cứ về `1.600 / 1.600`, quân số về `4 / 24`, vàng `500`, lệnh về `Phòng thủ` và đồng hồ về `00:00`.
- Bố cục & console: kiểm tra ở độ rộng `1440px`, `1024px`, `768px` và `320px` không có tràn ngang; console trình duyệt không có lỗi hay cảnh báo.

## Ca nghiệm thu Offline Màn 1

- Khi toàn quân `Tấn công`, giao một nhóm lính lệnh `Thủ tại điểm`: lệnh bị từ chối vì xung đột, nhóm tiếp tục `Tấn công`. Đổi toàn quân sang `Phòng thủ` rồi giao riêng `Công tại điểm`: bị từ chối, nhóm vẫn `Phòng thủ`. Cả hai lệnh tổng đều cho phép thợ đào khi vùng nhà an toàn.
- Cho địch vào vùng thủ khi còn lính bảo vệ và thợ chưa trúng đòn: thợ tự rút ngay. Thử lại khi không còn lính gác: cùng kết quả. Chỉ định lại mỏ cho một thợ đang rút: chỉ thợ đó trở lại mỏ để ép đào trong nguy hiểm.
- Bật toàn quân `Rút lui` rồi chỉ định lại mỏ cho thợ: thợ vẫn rút về khu an toàn, cờ ép đào bị xóa và thợ không tự chạy lệnh cũ khi đổi sang lệnh tổng khác.
- Sau khi thợ AI rút vì có địch trong vùng thủ nhà AI, đưa viện quân AI về khi vẫn còn địch trong vùng thủ: thợ AI chưa ra mỏ. Khi địch cuối cùng rời vùng thủ và lệnh tổng cho phép: thợ AI tự quay lại mỏ.
- Bấm nút tên thợ trên thanh `#roster` rồi bấm mỏ nhà trống: hiện `Đã giao mỏ cho thợ.`. Chọn riêng kiếm sĩ: bỏ chọn thợ khỏi danh sách; bấm vị trí trên đất khi đang `Phòng thủ` hoặc `Tấn công`: hiện `Đã giao vị trí cho nhóm.`. Giữ `Shift` hoặc bật `Chọn nhóm` để chọn cùng lúc 1 thợ và 2 kiếm sĩ ở gần rồi bấm mỏ địch còn trống để kiểm tra hộ tống.

Khi nghiệm thu xong một mốc mới, ghi kết quả quan sát vào [PROGRESS.md](../PROGRESS.md).
