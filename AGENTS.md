# Quy tắc bắt buộc khi thực thi

Quy định trong tệp `AGENTS.md` này áp dụng bắt buộc cho **toàn bộ dữ liệu, mã nguồn, tài liệu và tài nguyên (assets/animation) trong `D:\Stickman war`**.

Trước mỗi lần thực thi công việc trong project, phải đọc và tuân thủ các quy tắc sau:

1. Sau khi hoàn thành mỗi thay đổi, bắt buộc phải tạo một Git commit tương ứng để phục vụ việc theo dấu (tracking) và khôi phục mã nguồn (rollback) sau này.
2. Sau mỗi thay đổi, bắt buộc phải viết mới hoặc cập nhật các bài kiểm thử (tests) liên quan; đồng thời phải đảm bảo toàn bộ các bài kiểm thử và quy trình xác thực (validation) đều vượt qua (passed) trước khi bàn giao cho người dùng.
3. (object isolation) Mỗi đối tượng/effect là thực thể độc lập. Mọi yếu tố của đối tượng này (kích thước, nhịp, frame, pivot, palette, timeline, states, act, glow, mật độ, tài liệu, research) **không tự động áp dụng** sang đối tượng khác. Không dùng đối tượng/effect đã tạo làm mẫu, tham chiếu hay quy chuẩn chung cho đối tượng mới nếu người dùng không yêu cầu rõ. Khi tạo đối tượng mới, chỉ dùng thông tin do người dùng đưa cho chính đối tượng đó hoặc được hỏi và chốt riêng cho nó; mọi yếu tố của đối tượng cũ không còn liên quan, kể cả ghi chú "kế thừa", "copy từ", "dựa trên" trong brief/STATE/docs.
4. **Không commit ảnh/generated media** (`assets/`, PNG/GIF/sprite sheet/preview/render). Mỗi lần tạo ảnh qua Dreamina hoặc tool sinh ảnh phải lưu lại **file prompt + recipe/provenance có thể commit** trong `drafts/` (prompt text, model, route, node/submit/resource IDs, tham số size/ratio/resolution/count, credit/cost, output path dự kiến, script tạo node/run nếu có). Đặt tại `drafts/<nhóm>/<asset>/` hoặc `drafts/image_recipes/<asset>/provenance.json` để có thể xóa `assets/` và tái tạo khi cần backup.

## Chọn và kết hợp skill

- Áp dụng hướng dẫn trong [Skills.md](Skills.md); chỉ đọc mục liên quan, không nạp toàn bộ các SKILL.md.
- Ponytail Full là mặc định cho tác vụ code: giải pháp nhỏ nhất hoàn chỉnh, tái sử dụng code và trả lời tập trung. Addy bổ sung workflow chuyên môn khi cần. Sửa nhỏ không bắt buộc phỏng vấn, spec, kế hoạch hay release.
- Các skill Ponytail phụ trợ (review/audit/debt/gain/help) và nhóm Matt chỉ dùng khi người dùng yêu cầu; các phụ thuộc của Matt được đọc khi luồng được gọi cần chúng. Không tự mở phỏng vấn hoặc khảo sát kiến trúc.
- `stop ponytail`, `normal mode` hoặc `ponytail off` tắt Ponytail trong chat hiện tại; không tự bật lại đến khi người dùng yêu cầu. Lite/Ultra chỉ bật theo yêu cầu; chat mới mặc định Full.
- Không chạy hai quy trình phỏng vấn, TDD hay review tương đương nối tiếp chỉ vì đã cài cả hai. Giữ validation, xử lý lỗi và kiến trúc hiện có; tests và commit phía trên luôn bắt buộc.
- Graphify: dùng graph có sẵn khi hữu ích; chỉ dựng/cập nhật khi phân tích cấu trúc hoặc được yêu cầu. Kiểm tra nguồn hiện tại trước khi sửa; không bật watcher nền.
- Không tự cài OmniRoute, đổi provider/model hay chạy workflow nhiều agent cho việc nhỏ. Khi skill được gọi cần sub-agent, giới hạn theo phạm vi công việc.
