# Brief — Pale Bastion v2 (Thành trì trắng, hoàng hôn sớm)

## Vai trò

Môi trường chiến trường riêng biệt, **không gắn cố định với unit nào**. Gợi ý thế mạnh: một điểm vỡ duy nhất ở giữa dồn mục tiêu vào một trục, thuận lợi cho thế thủ hoặc đòn diện rộng. Có thể gán lại cho bất kỳ unit/tượng/vật phẩm nào khi lắp gameplay.

## Mood và ánh sáng

- Hoàng hôn sớm, nắng cuối ngày còn chiếu rõ lên đá vôi; trời chuyển hồng tro và xanh tím nhạt nhưng mặt đất chưa tối.
- Dải đất chơi mục tiêu 165–180/255, sáng hơn silhouette đen nhưng dịu hơn bộ bright cũ.
- Không dùng hoàng hôn tối, không chuyển thành cảnh đêm, không phủ bóng nặng lên dải đất.

## Thế giới và lớp cảnh

- Thành trì đá vôi trắng, tường cao đứng ở hai đầu; một vết vỡ lớn ở giữa là lối đi duy nhất.
- Lớp xa: trời hồng tro/xanh tím nhạt, đồi đá sáng mờ. Lớp giữa: tường thành xếp khối, bậc vỡ, vết nứt chạy dọc, mảnh vôi rơi. Lớp gần: dải sân đá phẳng, nhìn ngang, làm mặt trận.
- **Dải tương tác phải phẳng 2D**: nhìn side-on, mặt đất edge-on, không sân 3D, không sàn nghiêng, không điểm tụ, không gờ nổi, không bậc cao gần camera. Vật cản chỉ nằm sát biên.
- Giữ điểm vỡ giữa mở, không dựng chướng ngại cản dải đi lại.

## Palette riêng

- Đá vôi trắng ngà, xám ấm sáng, xám tro mềm cho bóng, vàng nhạt/bụi ở vết nứt, trời hồng tro và xanh tím nhạt.
- Không dùng trắng tuyết/ice blue của Frostreach, không dùng đá xám tím của Rift Pass, không dùng cát ochre hay rêu xanh đậm.

## Nguyên tắc thiết kế riêng

- Nền sáng vừa để stickman đen nổi rõ; không làm tối dải đất để “có mood”.
- Điểm vỡ tạo một trục tiến công rõ ràng, không làm mê cung nhiều lối.
- Không thêm unit, vũ khí, thanh máu, chữ hay UI vào concept.
- Khi làm overlay đất sau này: mask/chiều cao chốt riêng cho map này, không copy map khác.

## Trạng thái

- Ảnh cuối: `assets/map_campaign_5_bright_v2/pale_bastion.png`, node `node_8xx2wjmn43`, prompt `prompt_01_pale_bastion.txt`. Đang chờ duyệt trực quan, nhất là độ phẳng dải tương tác.
