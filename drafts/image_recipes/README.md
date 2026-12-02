# Image recipes (backup, no images)

Thư mục này lưu **prompt + provenance/recipe** để tái tạo ảnh khi cần backup.
**Không lưu PNG/GIF/generated media** trong git.

## Quy ước

- Mỗi asset tạo bằng Dreamina/image generator phải có trong `drafts/`:
  - prompt gửi generator (`prompt*.txt` hoặc `prompt/prompt.txt`)
  - recipe/provenance commit được: model, route, node/submit/resource IDs, tham số quan trọng, credit, đường dẫn output dự kiến, sha256/size nếu có.
- File trong đây là bản mirror từ `assets/**/provenance.json` tại thời điểm tạo, để có thể tái tạo mà không cần giữ ảnh.
- Ảnh thật nằm local ở `assets/` (bị gitignore). Có thể xóa `assets/` và tạo lại từ prompt/recipe/script.

## Dreamina

- Canvas hiện tại: https://dreamina.capcut.com/ai-tool/ai-canvas/fc2ebd47-ea96-43cf-a050-21e4f8317cdc
- CLI: `dreamina-canvas` (đã cài). Dùng `dreamina-canvas model list --type image` và xem `drafts/maps/*/create_nodes.py` làm mẫu.

## Nhóm đã có recipe

- `gold_mine/`, `gold_mine_2x/`, `stone_stickman_statue/`, `stone_stickman_statue_2x/` — prompt ở `drafts/<asset>/prompt/`, provenance mirror + `run.json` ở đây/drafts.
- `map_concepts/`, `map_campaign_5/`, `map_campaign_5_bright/`, `map_campaign_5_bright_v2/` — prompt ở `drafts/maps/...`, script tạo node `create_nodes.py` trong cùng thư mục; riêng v2 có thêm `grade_ground.py` để nâng dải đất deterministic.
- `pale_bastion_defense/wood_barricade/` — prompt ở `drafts/pale_bastion_defense/wood_barricade/prompt/`, node do `create_node.py` tạo; `states.py` dẫn xuất damaged/destroyed, finish/export deterministic ghi đè 0 credit.
- `ground_overlays/ember_desert_ground/`, `ground_overlays/frostreach_ground/` — prompt ở `drafts/ground_overlays/source/...`, script `create_ground_overlays.py` / `run_ground_overlays.py`.
- Các biến thể deterministic (smooth/flat) không tiêu credit, có script riêng trong `drafts/ground_overlays/`.
