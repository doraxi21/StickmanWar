# Skills — cách dùng và kết hợp

Cập nhật: 13/11/2026. Cài đặt dùng chung trên máy tại `C:/Users/Admin/.codex/skills`; quy tắc phối hợp dưới đây được áp dụng cho project này qua `AGENTS.md`. Project khác vẫn tuân theo AGENTS.md riêng.

## Đã cài và active có nghĩa gì?

**Đã cài** là có file skill trên máy. **Tự chọn khi phù hợp** nghĩa là Codex có thể đọc skill cho tác vụ liên quan, không chạy toàn bộ bộ skill mỗi lượt. **Gọi chủ động** nghĩa là `policy.allow_implicit_invocation: false` trong `agents/openai.yaml`: chỉ dùng khi bạn yêu cầu. Không có tiến trình skill chạy nền.

| Bộ | Trạng thái | Kích hoạt và vai trò |
| --- | --- | --- |
| [Addy Osmani](https://github.com/addyosmani/agent-skills) | 25 skill đã có | 24 skill chuyên môn bổ sung cho Ponytail theo nhu cầu; router `using-agent-skills` gọi chủ động. |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | 6 skill đã có | Ponytail Full mặc định cho tác vụ code; `ponytail` cho phép tự chọn. Năm skill review/audit/debt/gain/help vẫn gọi chủ động. |
| [Matt Pocock](https://github.com/mattpocock/skills) | Cài chọn lọc 5 skill | Cả 5 gọi chủ động hoặc được đọc làm phụ thuộc của luồng bạn gọi. Không cài trùng TDD/debug/review. |
| [Graphify](https://github.com/Graphify-Labs/graphify) | Skill + CLI `graphifyy 0.9.100` | Dùng graph để tra cứu cấu trúc khi hữu ích; không tự dựng graph cho mọi câu hỏi. |
| [OmniRoute](https://github.com/cheaper-inference/OmniRoute) | Chưa cài, chưa kích hoạt | Gateway nhiều provider; chỉ thiết lập khi có nhu cầu và yêu cầu riêng. Không cấp thêm quota. |

Không thay phiên bản Addy/Ponytail/Graphify. Đã bật tự chọn cho `ponytail` và cập nhật quy tắc dùng chung tại `C:/Users/Admin/.codex/AGENTS.md` để mặc định Full cho tác vụ code; không bật các skill phụ trợ. Nhóm Matt lấy từ commit `5863806dd4e15c63174bee4e7515a4256792ecfa`. Giữ nguyên nội dung upstream và các file tham chiếu; thêm chế độ gọi chủ động cho ba skill hỗ trợ. Hash của bản đã cấu hình nằm trong `tests/skills-installation.json`.

## Cách sử dụng hằng ngày

Ponytail Full áp dụng cho tác vụ viết, sửa, refactor và review code; không ép lên trò chuyện thông thường. Đây là cách làm gọn, không phải một vòng review bổ sung. Addy chỉ bổ sung chuyên môn còn cần. Bạn có thể giao việc bằng tiếng Việt bình thường; không phải ghi tên skill mỗi lần. Dùng `$tên-skill` khi muốn chọn cụ thể. Skill mới có thể được nhận diện từ lượt tiếp theo; nếu chưa xuất hiện, mở chat mới.

| Công việc | Luồng nên dùng | Phần bỏ qua khi không cần |
| --- | --- | --- |
| Sửa lỗi nhỏ | `debugging-and-error-recovery` → test hồi quy → sửa → validation → commit | Không phỏng vấn, spec, graph hay khảo sát toàn repo. |
| Tính năng đã rõ | `incremental-implementation` + `test-driven-development` → review phù hợp → validation → commit | Không hỏi lại các quyết định đã chốt; không viết spec dài cho thay đổi nhỏ. |
| Ý tưởng còn mơ hồ | `interview-me` **hoặc** Matt `grill-with-docs` | Không chạy cả hai vòng phỏng vấn. Matt thích hợp khi cần thống nhất thuật ngữ và ghi quyết định. |
| Code quá rườm rà | Ponytail Full; thêm `code-simplification` khi cần refactor chuyên sâu | Không giảm kiểm tra đầu vào, xử lý lỗi hoặc tests để giảm số dòng. |
| Khó hiểu kiến trúc | Graphify nếu hữu ích + Matt `improve-codebase-architecture` khi được gọi | Không khảo sát định kỳ, dựng graph lặp lại hoặc tự refactor mọi đề xuất. |
| Chuẩn bị bàn giao | Một luồng review chính → toàn bộ tests/validation → commit | Không chạy review Addy rồi Ponytail chỉ để lặp lại cùng nội dung. |

Các skill hỗ trợ chỉ đọc khi cần. Không bật chuỗi spec → plan → build → ship cho mọi yêu cầu. Ưu tiên tìm file bằng `rg`, đọc vùng liên quan, tái sử dụng kết quả còn hợp lệ. Chỉ chạy lại kiểm tra khi có thay đổi hoặc nghi vấn mới; không bỏ kiểm tra bắt buộc của project.

## Ví dụ gọi

```text
Sửa lỗi này trong phạm vi nhỏ nhất, bổ sung test hồi quy, chạy validation và commit.

Dùng $ponytail full; giữ validation, xử lý lỗi và kiến trúc hiện có.

Dùng $grill-with-docs để chốt ý tưởng hệ thống lính, chỉ hỏi quyết định còn thiếu.

Dùng $improve-codebase-architecture khảo sát riêng phần chiến đấu; báo cáo trước, chưa sửa code.

Dùng $code-review-and-quality review thay đổi hiện tại.
```

Ponytail Full là mặc định trong chat mới. Nói `stop ponytail`, `normal mode` hoặc `ponytail off` để tắt trong chat hiện tại; không tự bật lại đến khi bạn yêu cầu. Có thể yêu cầu `ponytail lite` hoặc `ponytail ultra`; Ultra không bật mặc định vì sẽ chất vấn phạm vi yêu cầu. Lệnh gọi ở đây là yêu cầu trong chat, không phải lệnh PowerShell.

## Nhóm Matt được cài

| Skill | Vai trò |
| --- | --- |
| `grill-with-docs` | Điểm vào cho phỏng vấn + ghi thuật ngữ/quyết định; cần `grilling` và `domain-modeling`. |
| `improve-codebase-architecture` | Khảo sát điểm cần cải thiện kiến trúc; cần `codebase-design`, và dùng hai skill hỗ trợ trên khi thảo luận ứng viên. |
| `grilling` | Phỏng vấn các quyết định chưa rõ, không hỏi lại thông tin có thể tự tra cứu. |
| `domain-modeling` | Chuẩn hóa thuật ngữ và quyết định có giá trị lâu dài. |
| `codebase-design` | Nguyên tắc thiết kế module và interface, phục vụ khảo sát kiến trúc. |

Nếu host không có công cụ tên “Skill”, đọc `SKILL.md` của skill phụ thuộc trong thư mục cài đặt, theo cơ chế skill của Codex; không giả vờ gọi một công cụ không tồn tại. Chỉ đọc phụ thuộc khi luồng đang dùng cần đến.

Quy ước tài liệu: thuật ngữ ở `GLOSSARY.md`, quyết định quan trọng ở `docs/adr/`. Chỉ tạo khi có nội dung thật; chưa tạo thuật ngữ hoặc quyết định game giả định. Không cài bộ issue tracker/triage vì chưa cần. Những luồng Matt này có thể dùng sub-agent và báo cáo HTML; chỉ chạy khi giá trị phân tích xứng đáng với chi phí. Chỉ thị cụ thể của bạn luôn quyết định phạm vi.

## Các skill Addy và Ponytail hiện có

Addy — làm rõ: `interview-me`, `idea-refine`, `spec-driven-development`, `constraint-driven-development`.

Addy — lập kế hoạch/triển khai: `planning-and-task-breakdown`, `incremental-implementation`, `test-driven-development`, `context-engineering`, `source-driven-development`, `doubt-driven-development`, `frontend-ui-engineering`, `api-and-interface-design`.

Addy — kiểm tra/cải thiện: `browser-testing-with-devtools`, `debugging-and-error-recovery`, `code-review-and-quality`, `code-simplification`, `security-and-hardening`, `performance-optimization`.

Addy — vận hành/tài liệu: `git-workflow-and-versioning`, `ci-cd-and-automation`, `deprecation-and-migration`, `documentation-and-adrs`, `observability-and-instrumentation`, `shipping-and-launch`. Router tùy chọn: `using-agent-skills`.

Ponytail: `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`.

Có skill không đồng nghĩa công cụ phụ thuộc đã kết nối: ví dụ Chrome DevTools MCP phải khả dụng trước khi dùng workflow DevTools. Các plugin tài liệu, ảnh, bảng tính hiện có vẫn dùng khi đúng loại công việc; không nằm trong chuỗi phát triển bắt buộc.

## Graphify và bảo trì

- CLI riêng: `C:/Users/Admin/.codex/tools/graphify/Scripts/graphify.exe`; Python riêng cùng thư mục. Không cài lại vào Python hệ thống.
- Giữ `graphify-out/` riêng từng project. Loại dependency, cache, build output và secrets khỏi phân tích khi công cụ hỗ trợ. Không bật watcher hay tạo graph ở lần thiết lập này.
- Trước khi nâng cấp, đối chiếu thay đổi upstream và giữ chế độ Full tự chọn của Ponytail chính, chế độ gọi chủ động của skill phụ trợ/Matt/router, tài liệu tham chiếu cùng tùy chỉnh hiện có. Không cài đồng thời bản plugin và bản file gây trùng skill.
- Hash thay đổi sau nâng cấp là tín hiệu phải review rồi cập nhật manifest, không sửa test để che lỗi cài đặt.
- Chưa đo mức tiết kiệm token/thời gian trên project; không lấy số benchmark của tác giả làm kết quả của máy này.

## Kiểm tra cài đặt

Chạy từ thư mục project bằng PowerShell:

```powershell
./tests/Validate-ProjectRules.ps1
./tests/Validate-Skills.ps1
git diff --check
```

Validator kiểm tra hướng dẫn được nối vào AGENTS.md, file cài đặt, hash, mặc định Ponytail Full trong cấu hình dùng chung, chế độ gọi chủ động của Matt/Ponytail phụ trợ/router, cùng CLI Graphify. Đây là kiểm tra cài đặt trên máy này; chưa thay thế chạy thử các workflow tương tác hoặc kiểm thử gameplay. Clone project sang máy khác không tự cài các skill dùng chung.
