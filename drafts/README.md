# drafts — nguồn tạo asset

Thư mục này chứa brief, prompt và script tái tạo. File sinh ra nằm ở `assets/` và không commit.

## Cây chính

```text
drafts/
  maps/
    concepts/       2 background đã duyệt (Ember Desert, Frostreach)
    campaign_5/     bộ map 3-5 cũ (tối), giữ để so sánh
    campaign_5_bright/  bộ sáng ban ngày (giữ để so sánh)
    campaign_5_bright_v2/ bộ chỉnh sáng vừa, mood hoàng hôn/đêm trăng/chiều muộn
  ground_overlays/
    source/         prompt, raw và script key magenta của overlay gốc
    smooth/         bản mịn đã duyệt
    flat/           bản phẳng thử nghiệm
  pale_bastion_defense/
    wood_barricade/ rào gỗ: spec, prompt, finish, states, export
  dusk_dust_wind/   weather bụi/gió hoàng hôn: burst one-shot, brief, STATE, script beanfx (0 credit)
  <effect>/         draft hiệu ứng (giữ nguyên tên cũ)
  <asset>/          draft asset (giữ nguyên tên cũ)
```

## Quy ước

- Map: mỗi màn một brief riêng; palette, overlay và thông số không tự kế thừa giữa các màn.
- Overlay: `source/` là đầu vào; `smooth/` và `flat/` là biến thể deterministic, 0 credit.
- Effect/asset cũ giữ nguyên vị trí để không gãy đường dẫn đã ghi trong `docs/` và test.
- Script chạy từ thư mục project, không phụ thuộc `cwd` khi có thể tính path từ `__file__`.
- Backup ảnh: xem `image_recipes/` — lưu prompt/provenance để tái tạo; ảnh thật vẫn nằm ở `assets/` và không commit.
