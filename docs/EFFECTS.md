# Kế hoạch Effects — Stickman War

## Nguyên tắc chung

- Effect render **riêng** (overlay PNG/GIF), không tích hợp vào animation unit
- Mỗi class có effect đặc trưng riêng
- Format: PNG frame RGBA + GIF loop, nền trong suốt
- Lưu tại: `animation/black/<unit>/effects/<effect_name>/`
- Effect chung (dùng cho nhiều unit): `animation/black/effects/<effect_name>/`

---

## Effect chung đã duyệt

| Effect | Mô tả | Thông số | Nguồn / output | Trigger |
|--------|-------|----------|----------------|---------|
| `metal_clash_spark_flecks` | Đốm lửa trắng-vàng rời rạc bắn ra, **không có lõi ở giữa** | 96×96 px, 6 frame @ 12 fps, pivot (48,48), side-view, mirror theo facing | `drafts/metal_clash_spark_flecks/metal_clash_spark_flecks.py` → `output/metal_clash_spark_flecks/` | Va chạm kim loại chung (block / parry / clash) |

- Chủ sở hữu đã duyệt bản 3 ngày 2026-11-29. Bản 1 (`metal_clash_spark`) và bản 2 (`metal_clash_spark_tiny`) chỉ giữ để so sánh, không dùng trong game.
- File sinh (PNG/GIF/sheet/JSON) nằm ở `output/`, không commit; tái tạo bằng script trong `drafts/` theo `animation/PIPELINE.md`.
- Engine lấy frame RGBA + JSON, spawn tại điểm va, `flipX` khi unit quay trái; effect không gắn unit/caster.

---

## Effects theo class

### ⚔️ Sparta (Giáo khiên)
| Effect | Mô tả | Size gợi ý | Trigger |
|--------|--------|-----------|---------|
| `clash_spark` | Tia sáng + tóe lửa khi vũ khí va nhau | 80×80 px | Khi block / parry |
| `slash_trail` | Vệt arc mờ dần theo cung chém | 160×160 px | slash_down, slash_jab |
| `shield_impact` | Vòng sáng bật ra khi đòn trúng khiên | 100×100 px | block thành công |
| `spear_throw_trail` | Vệt khói nhẹ theo sau giáo đang bay | 32×32 px (per-frame) | throw |

### 🔮 Mage (Pháp sư)
| Effect | Mô tả | Size gợi ý | Trigger |
|--------|--------|-----------|---------|
| `fireball_trail` | ✅ Có (mage/fireball) | — | cast_single |
| `explosion_fire` | ✅ Có | — | impact |
| `explosion_arcane` | ✅ Có | — | cast_aoe |
| **`burn`** ⭐ | **THIẾU** — Lửa thiêu đốt overlay lên target | Xem bảng bên dưới | Trạng thái burning |
| `cast_orb_glow` | Ánh sáng tỏa ra từ orb khi cast | 60×60 px | cast |

### 🏹 Archer (Cung thủ)
| Effect | Mô tả | Size gợi ý | Trigger |
|--------|--------|-----------|---------|
| `arrow_trail` | Vệt khói/nhòa theo sau tên | 16×8 px | Tên đang bay |
| `arrow_impact` | Nhỏ bụi/mảnh vỡ khi tên trúng | 48×48 px | Trúng đích |
| `bowstring_release` | Vòng rung nhỏ từ cung khi bắn | 40×40 px | attack |

### 🪨 Giant (Khổng lồ)
| Effect | Mô tả | Size gợi ý | Trigger |
|--------|--------|-----------|---------|
| `ground_crack` | Nứt đất, bụi vỡ ra khi dậm chân | 200×80 px | stomp |
| `stomp_dust` | Mây bụi lan ra hai bên | 160×60 px | stomp, walk nặng |
| `shockwave` | Vòng sóng mở rộng khi smash | 240×80 px | smash |
| `tree_swing_trail` | Vệt cây gậy khi vung | 180×180 px | smash |

### ⛏️ Miner (Thợ mỏ)
| Effect | Mô tả | Size gợi ý | Trigger |
|--------|--------|-----------|---------|
| `spark_mine` | Tóe lửa nhỏ liên tục khi đào | 48×48 px | mine loop |
| `rock_chip` | Mảnh đá bắn ra khi cuốc | 64×64 px | mine hit frame |
| `gold_collect` | Ánh vàng nhỏ khi nhặt vàng | 32×32 px | collect |

### 🗡️ Sword (Kiếm sĩ)
| Effect | Mô tả | Size gợi ý | Trigger |
|--------|--------|-----------|---------|
| `slash_trail` | Vệt arc theo cung chém (dùng chung Sparta) | 160×160 px | attack |
| `leap_impact` | Bụi + sáng khi đáp xuống sau nhảy | 120×60 px | leap_attack |
| `block_spark` | Tia lửa nhỏ khi đỡ đòn | 60×60 px | block |

---

## Burn effect — Chi tiết

> Ưu tiên cao vì Mage đã có các effect khác nhưng thiếu burn overlay.

**Mô tả:** Vài lưỡi lửa nhỏ nhảy lên từ đáy sprite target, loop 6–8 frame.

**Màu:** cam `(255,140,0)` → vàng `(255,220,0)` → đỏ `(200,50,0)`, alpha fade ở rìa và đỉnh.

**Kích thước theo target unit** (để align đúng vị trí):

| Target unit | Burn size | Offset Y (từ đáy sprite) |
|-------------|-----------|--------------------------|
| Sparta / Sword | 80×160 px | 0 (phủ từ chân lên) |
| Mage | 80×160 px | 0 |
| Archer / Miner | 80×140 px | 0 |
| Giant (sau scale 1.8×) | 100×200 px | 0 |

**Frames:** 8 frame, 80ms/frame, loop vô hạn khi đang burning.

---

## Thứ tự triển khai đề xuất

1. `burn` (Mage) — thiếu nhất, dùng ngay khi có Mage
2. `spark_mine` (Miner) — đơn giản, hiệu quả cao
3. `slash_trail` (Sparta/Sword) — dùng chung, làm 1 lần
4. `ground_crack` + `stomp_dust` (Giant) — visual impact mạnh
5. `clash_spark`, `shield_impact` (Sparta) — combat feel
6. Còn lại theo ưu tiên gameplay

---

## Ghi chú kỹ thuật

- Effect không có hitbox, chỉ là visual overlay
- Phaser 3: load effect sheet → `scene.add.sprite()` → play animation → destroy on complete
- Burn loop: `setLoop(true)`, destroy khi trạng thái burning kết thúc
- Effect spawn tại tọa độ unit, offset theo bảng trên
