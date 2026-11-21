# Browser validation — frontend demo

Handoff entry check: from [HANDOFF.md](../HANDOFF.md), follow the README launch instructions and confirm the initial local match has two miners and one sword unit per side before exercising the controls below.

Use `npm start`, then open http://127.0.0.1:4173. This checklist covers UI behavior beyond the Node simulation tests.

- Recruit a miner and a sword unit: population increases by two, income changes from +16 to +24, spending is shown in status messages.
- Select Attack, Hold, Defend: selected state and status message match each order.
- Pause: clock stops, recruitment and orders disable. Resume restores controls.
- Open Help: modal receives focus and simulation pauses. Close returns to the prior pause state.
- Restart: bases return to 1600 health, population to 3, initial order to Defend, clock restarts.
- Keyboard: 1–4 recruit, Q/W/E issue orders even after clicking a button. Tab/Enter activate native buttons. Space on a focused button retains normal button activation.
- Inspect desktop at 1440px and layouts at 1024, 768, 320px; no horizontal document overflow.
- Check browser console for warnings/errors.

Observed 2026-11-15 in the in-app browser: recruitment, income, Attack, Hold, pause/resume, Help, Restart passed; desktop/mobile screenshots inspected; no horizontal overflow at 320/768/1024/1440; console warnings/errors empty. End-of-match outcomes and ranged combat covered by Node tests. Real-device performance and online multiplayer are not validated by this checklist.
When reviewing a milestone, record the observed outcome in [PROGRESS.md](../PROGRESS.md).
## Offline màn 1 — ca nghiệm thu sau khi triển khai

- Cho địch vào vùng thủ còn lính bảo vệ: thợ chưa trúng đòn tiếp tục đào. Để thợ trúng đòn: thợ tự rút. Thử lại khi người bảo vệ cuối cùng chết hoặc rời vùng: thợ tự rút dù chưa trúng đòn.
- Chọn thợ vừa tự rút và ép đào: thợ quay lại mỏ. Bật Toàn quân Rút rồi chỉ định lại mỏ: thợ vẫn rút và không tự chạy lệnh cũ khi gỡ cờ.
- Sau khi thợ AI rút, đưa viện quân về khi vẫn còn địch trong vùng thủ: thợ chưa ra. Cho địch cuối cùng rời vùng khi lệnh tổng cho phép: thợ ra mỏ.
