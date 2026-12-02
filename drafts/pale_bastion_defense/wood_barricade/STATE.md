# STATE — wood_barricade

## Object

- Name: `wood_barricade`
- Brief: `drafts/pale_bastion_defense/wood_barricade/brief.md`
- Spec: `drafts/pale_bastion_defense/wood_barricade/spec.json`
- Phase: review
- Owner request: gói Pale Bastion defense kit; bắt đầu bằng barricade, sau đó tượng/bia và hiệu ứng.
- Class: prop / destructible ground barricade. Art source: `dreamina-canvas` với `dreamina_gpt_image_2_5_flare`.

## Decisions

- 2026-12-02/intake: object độc lập, không gắn unit; state intact làm trước, `damaged`/`destroyed` làm sau khi duyệt dáng.
- 2026-12-02/plan: dùng `master_still.py prompt` để sinh prompt chuẩn prop, key magenta `#FF00FF`, pixel finish 1x, cell 96x64, pivot `(48,58)`.
- 2026-12-02/build: Dreamina quote `maxCredits=12`, không cần approval token; node `node_yy543vrmqw`, submit `cd225e80-a493-4534-bdc8-a1379d8c5464`, resource `05db6f6e-4743-4459-8ef4-3b49b34e390c`, ảnh 2048x2048.
- 2026-12-02/build: `master_still approve` keyed nền magenta gần đúng (key estimate `(241,7,249)`, coverage 0.774), không warning; master bbox `[159,205,865,819]`.
- 2026-12-02/build: master có 291 px shard rời ở góc trên trái. `prepare_frames.py` giữ component 4-connected lớn nhất để silhouette rào là một khối liền.
- 2026-12-02/build: `finish_frames pixel` target height 52, canvas 96x64, anchor `(48,58)`; kết quả 14 màu, binary alpha, bbox 72x52, margin 12/12/6/6, outline 1 px.
- 2026-12-02/build: `export.py` ghi PNG, preview 1x/4x trên nền xám trung tính, manifest và provenance.

## Contract

- Size, frames, loop: 96x64 RGBA, 1 frame intact, no fps, no loop.
- Pivot: `(48,58)`. Facing: none. Directions: 1. Mirror: not needed.
- Alpha: binary. Palette: 14 màu ấm gỗ/dây thừng (xem `manifest.json`).
- Output: `assets/pale_bastion_defense/wood_barricade/` gồm `wood_barricade_base.png`, `preview_1x.png`, `preview_4x.png`, `manifest.json`, `provenance.json`. Generated media không commit.
- Backup recipe: `drafts/image_recipes/pale_bastion_defense/wood_barricade/provenance.json`.

## Gates

- intake: passed
- plan: passed
- build: passed
- verify: passed (test + validation)
- review: pending owner visual verdict
- export: passed for standalone PNG; game integration not requested
- retro: pending owner verdict

## Next step

- Chờ owner xem dáng intact. Nếu đạt: làm `damaged`/`destroyed` cho chính object này, rồi mới sang `stone_barricade`.
- Chưa sinh thêm prop nào; chưa tiêu thêm credit.

## Lessons

- Ảnh Dreamina 2K 1:1 trả 2048x2048 và nền magenta có sai số màu; `master_still approve` vẫn key được bằng key estimate.
- Ảnh sinh có thể kèm mảnh rời; phải kiểm tra component và dọn bằng script deterministic trước khi finish.
