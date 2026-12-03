# UI/UX — Stickfront pixel UI

## Phase 0 chốt ngày 2026-12-03

| Quyết định | Giá trị |
|---|---|
| Phong cách | Pixel UI dạng code/SVG, không raster panel |
| Font body | VT323, vendor WOFF2 + OFL |
| Font heading | Tiny5, vendor WOFF2 + OFL |
| World | Pixel art |
| Scale world | `640×360` art px, render `2×` = `1280×720` CSS |
| Map Pale Bastion | Tạo lại ở `640×360`, không dùng concept `2560×1440` làm final |
| Result | 1 illustration nền + 3 state overlay `victory / defeat / draw`, dự kiến 12 credit |
| FX package | Nhiều layer trong một package, không flatten |
| Scope màn hình | Battle HUD, Pause, Result |

Một ngoại lệ có chủ đích so với object isolation: **UI kit được phép dùng chung token, icon và component**. Quy tắc độc lập vẫn áp cho prop, FX và illustration: mỗi package có palette, pivot, provenance và schema riêng, không `extends`/`inherits`.

## Ba lớp scale — đọc kỹ trước khi vẽ bất cứ thứ gì

```text
Art resolution / world px:   640×360   ← sprite, prop, tọa độ game, map pixel
Render scale:                ×2        ← 1 art px = 2 CSS px
CSS canvas:                  1280×720  ← kích thước hiển thị trên web
Viewport:                    ví dụ 1920×1080 ← cửa sổ trình duyệt
```

`640×360` **không phải kích thước màn hình**. Đây là độ phân giải logic của thế giới. `1280×720` mới là kích thước canvas trên web.

Trên viewport `1920×1080`, canvas `1280×720` chiếm khoảng **2/3 khung**, phần còn lại dùng cho bảng hướng dẫn. Layout mục tiêu:

```text
┌──────────────────────────────┬──────────────┐
│ Battle canvas 1280×720       │ Guide panel  │
│ world 640×360, render 2×     │ ~1/3 khung   │
└──────────────────────────────┴──────────────┘
```

Responsive:

- `≥1720px`: canvas cố định `1280px`, guide chiếm phần còn lại.
- `1280–1719px`: canvas coã về `min(72vw, 1280px)`, guide thu hẹp hoặc xuống dưới.
- `<1280px`: canvas full width, guide thành drawer/tab.

Canvas dùng `image-rendering: pixelated`. Không scale UI bằng `transform: scale()`.

## Grid và component

- Đơn vị UI: 1 CSS px; không trộn với world art px.
- Icon grid: `16`, `24`, `32`.
- Spacing: `2`, `4`, `8`, `12`, `16`.
- Touch target tối thiểu: `44px`.
- Border vuông, hard shadow, không gradient mềm, không bo trừ khi radius cố định 2px.
- Team khác nhau bằng **hình dạng + icon**, không chỉ màu.
- Mọi label là text sống; không bake chữ vào ảnh hay SVG icon.

## Palette token

| Token | Giá trị | Dùng cho |
|---|---|---|
| `bg` | `#10191e` | Nền trang |
| `panel` | `#1a252b` | Panel, modal |
| `line` | `#334047` | Viền |
| `text` | `#f3f0e6` | Chữ chính |
| `muted` | `#a5b3b8` | Chữ phụ |
| `gold` | `#e8ba66` | Vàng, nhấn, focus |
| `teamBlue` | `#81c8cb` | Đội người chơi |
| `teamRed` | `#e99981` | Đối thủ, danger |
| `success` | `#9fd28a` | Trạng thái tốt |
| `outline` | `#080d10` | Outline pixel |

Palette UI là token dùng chung. Palette của prop/FX/illustration vẫn nằm trong package riêng.

## Typography

- Body và số: **VT323**, tối thiểu `16px`, line-height `1.25`.
- Heading: **Tiny5**, tối thiểu `24px`, dùng `32px` cho tiêu đề màn.
- Dự phòng nếu Tiny5 gãy dấu ở cỡ nhỏ: VT323 hoặc Handjet, nhưng phải test lại.
- Font được vendor tại `ui/fonts/` kèm OFL. Không phụ thuộc Google Fonts CDN.
- Trang test: `ui/font-spike.html`.

Chuỗi test bắt buộc: `Tuyển quân`, `Phòng thủ`, `Rút lui`, `Tấn công`, `Giáo khiên`, `Khổng lồ`, `Chiến thắng`, `Tạm dừng`, và đủ dấu `ạảấầẩẫậắằẳẵặẹẻẽếềểễệốồổỗộớờởỡợụủứừửữựỳỵỷỹđĐƯƠ`.

## Component tối thiểu

| Nhóm | Component |
|---|---|
| Khung | Panel, modal, tooltip, toast/notice |
| Điều khiển | Button, keycap, toggle, tab, close |
| Dữ liệu | HP bar segment, population bar, cooldown bar, badge |
| HUD | Scoreboard, economy readout, unit card, roster chip, order button, toolbar |
| Cursor | default, select, attack, defend, mine, invalid |

Mỗi button có state: `normal / hover / pressed / disabled / focus / selected`.

## Screen scope

- **Battle HUD**: scoreboard, economy, recruitment, orders, selection, toolbar, notice.
- **Pause**: modal dùng chung, nút tiếp tục/chơi lại.
- **Result**: illustration làm nền, text slot sống, nút chơi lại. Chưa làm menu/campaign/settings.

`ui/manifest.json` khai báo `resultArt.package = result_pale_bastion`. Package này gồm 1 base illustration và 3 overlay deterministic; chỉ base được sinh bằng image model, overlay là code/FX, tổng dự kiến 12 credit. Không commit PNG/GIF.

## Rủi ro đã chặn

- Scale contract chốt trước khi sinh map/illustration -> không phải làm lại artwork.
- Font test trước khi layout -> tránh layout vỡ khi đổi font.
- DPR matrix `1 / 1.25 / 1.5 / 2 / 3` nằm trong `tests/Browser-Checklist.md`.
- Schema + loader stub trước khi sản xuất icon/FX -> asset có thể load thật.
- Prop/FX/illustration không thừa kế lẫn nhau; mọi package tự chứa palette/provenance.
