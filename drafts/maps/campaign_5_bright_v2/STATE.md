# STATE — map_campaign_5_bright_v2

- Phase: review
- Owner direction: bộ sáng cũ ổn nhưng cần giảm độ sáng, không chỉ ban ngày; Pale Bastion bị 3D ở chỗ tương tác. Chốt mood: hoàng hôn / đêm trăng / chiều muộn; dải đất chơi 165–180/255.
- Route: dreamina-canvas / dreamina_gpt_image_2_5_flare, t2i, 16:9, 2K, count 1.
- Credits: first pass 36 (12/map), correction 24 (Pale Bastion + Sunlit Steppe), total 60. Quote 36 và 24; confirmation not required.
- Final nodes:
  - Pale Bastion `node_8xx2wjmn43` / `bfcc5b70-3b73-4e02-8510-c40cd7d3ee7c` / submit `71f68ce2-c03f-4aca-8e63-1bb1be2bc0d5`.
  - Pale Marsh `node_3ptvj4vx3q` / `b88f91fc-d010-4a88-843b-36afe8c4c78d` / submit `9fab94ad-f783-4073-bd1c-d3d079301994`.
  - Sunlit Steppe `node_j85zh6mcse` / `516f347e-3579-4f24-a479-bd46d08afc3d` / submit `0f7d9858-4224-49c9-8eb7-e925a7e80a7c`.
- Discarded first pass:
  - Pale Bastion `node_zgtfy0seqp` / `31d849c2-861f-484a-a25e-4574386ac85a`: dải đất 97/255, quá tối.
  - Sunlit Steppe `node_51kt0c6k90` / `274db95c-b7d2-4056-89be-1c5b0acf7a93`: dải đất 121/255, quá tối.
- Output: `assets/map_campaign_5_bright_v2/pale_bastion.png`, `assets/map_campaign_5_bright_v2/pale_marsh.png`, `assets/map_campaign_5_bright_v2/sunlit_steppe.png`, `assets/map_campaign_5_bright_v2/provenance.json`. Generated media not committed.
- Post-process: Sunlit Steppe nâng dải đất bằng `grade_ground.py` (gamma 0.82, blend 55–70% chiều cao, 0 credit); raw ở `assets/map_campaign_5_bright_v2/raw/sunlit_steppe_v2b.png`.
- Measured band 75–100%: 180,6 / 178,7 / 165,4; dark pixels trong dải đất <1%.
- Prompts: `prompt_01_pale_bastion.txt`, `prompt_02_pale_marsh.txt`, `prompt_03_sunlit_steppe.txt`; node creation in `create_nodes.py`.
- Backup recipe: `drafts/image_recipes/map_campaign_5_bright_v2/provenance.json`.
- Next: owner visual verdict; kiểm tra độ phẳng Pale Bastion; sau đó thiết kế overlay đất riêng cho từng map.
