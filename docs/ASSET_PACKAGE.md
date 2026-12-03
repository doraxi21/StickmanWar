# Asset package — prop, FX, illustration

Schema: `docs/schemas/asset-package.schema.json` (`stickman-war.asset-package.v1`).

Mục tiêu: **một item = một package nhiều layer**. Engine load package, chọn state của layer `base`, rồi bật layer `fx`/`light` theo trigger. Không flatten FX vào ảnh tĩnh.

## Nguyên tắc

- Mỗi package self-contained. Không dùng `extends` hay `inherits`.
- `cell`, `pivot`, `baseline`, `anchor`, `collision` đều tính bằng **art px** của world (`640×360`).
- `frameSize` và `frames` phải khớp từng layer.
- `states` map tên state tới frame index hoặc range `[from, to]`.
- `trigger` mô tả khi nào layer hoạt động: `manual`, `state`, `transition`, `interval`, `event`.
- `end`: `loop`, `hold`, `remove`.
- `blend`: `normal`, `add`, `multiply`, `screen`.
- Ảnh sinh ra phải có `provenance` với `route`, `model` (nếu có) và `credit`. Recipe/prompt nằm trong `drafts/`, không commit ảnh.
- Illustration phải có `textSlots`; chữ luôn là text/CSS.

## Vai trò layer

| Role | Ý nghĩa |
|---|---|
| `base` | Frame tĩnh hoặc state gốc |
| `fx` | Hiệu ứng động, có thể loop hoặc one-shot |
| `light` | Layer sáng cộng dồn, tách riêng để bật/tắt |
| `shadow` | Layer bóng riêng nếu cần |

## Ví dụ — `wood_barricade`

File được commit: `drafts/pale_bastion_defense/wood_barricade/package.json`.

```json
{
  "schema": "stickman-war.asset-package.v1",
  "id": "wood_barricade",
  "kind": "prop",
  "cell": [96, 64],
  "pivot": [48, 58],
  "baseline": 58,
  "layers": [
    {
      "id": "base",
      "role": "base",
      "pattern": "wood_barricade_{state}.png",
      "frames": 3,
      "states": { "intact": 0, "damaged": 1, "destroyed": 2 }
    }
  ],
  "provenance": {
    "route": "dreamina-canvas",
    "model": "dreamina_gpt_image_2_5_flare",
    "credit": 12,
    "recipe": "drafts/pale_bastion_defense/wood_barricade/provenance.json"
  }
}
```

`export.py` ghi manifest dạng này vào `assets/pale_bastion_defense/wood_barricade/manifest.json` khi chạy local. Ảnh PNG vẫn nằm ngoài git.

## FX nhiều layer

Một prop package sau này có thể có:

```json
{
  "id": "burn",
  "role": "fx",
  "file": "fx_burn.png",
  "frames": 8,
  "fps": 12,
  "loop": true,
  "blend": "add",
  "anchor": [48, 40],
  "z": 10,
  "trigger": { "on": "state", "state": "damaged" },
  "end": "loop"
}
```

 và một layer sáng riêng:

```json
{
  "id": "burn_light",
  "role": "light",
  "file": "fx_burn_light.png",
  "frames": 8,
  "fps": 12,
  "loop": true,
  "blend": "add",
  "anchor": [48, 40],
  "z": 11
}
```

FX one-shot dùng `end: "remove"` và có thể khai `trigger.gap_s` để engine biết nhịp nối/đứt quãng.

## Illustration

`result_pale_bastion` là `kind: "illustration"`:

- `cell`: `640×360`, khớp world.
- `variants`: `victory`, `defeat`, `draw`.
- 1 base image do Dreamina sinh; 3 overlay deterministic bằng code/FX.
- `textSlots` định vị tiêu đề, mô tả và nút; không bake chữ.

## Loader stub

`src/assets.mjs` là loader/validator tối thiểu:

- `validatePackage(pkg)` — kiểm tra contract, ném lỗi nếu sai.
- `resolveFrame(pkg, state, layerId)` — trả về frame, range và file cần load.
- `activeFx(pkg, event)` — chọn layer FX theo trigger.
- `loadAssetPackage(url)` — fetch JSON rồi validate.

Loader chưa vẽ gì; mục đích là chứng minh schema dùng được trước khi sản xuất hàng loạt.

## Migration

`wood_barricade` đã được migrate từ schema cũ `stickman-war.wood_barricade.v2` sang schema chung mà **không đổi PNG**. State, pivot, palette và provenance giữ nguyên. Test `tests/test_wood_barricade.py` và `tests/assets.test.mjs` kiểm tra migration này.
