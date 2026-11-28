# Kiến trúc kỹ thuật — Stickman War

## Tổng quan

Game web 2D side-view, chơi online realtime qua server. Asset là PNG/GIF frame-based, render bằng canvas/WebGL phía client.

---

## Stack đã chốt

### Client — Phaser 3
- Render engine: **Phaser 3** (Canvas / WebGL tùy thiết bị)
- Spritesheet: PNG atlas hoặc GIF frame riêng lẻ
- Color tint runtime: `sprite.setTint(0xAA0000)` → dùng cho enemy variant, không cần fork asset
- WebSocket: Phaser 3 có built-in socket client

### Server — Node.js + Colyseus
- **Colyseus**: game server framework chuyên biệt cho web multiplayer
  - Room-based: mỗi trận = 1 room, tự quản lý lifecycle
  - State sync delta: chỉ gửi thay đổi trạng thái, tiết kiệm băng thông
  - Client SDK có sẵn cho Phaser 3
- **Node.js** runtime, có thể deploy lên Railway / Fly.io / VPS

```
[Browser A] ──WebSocket──┐
                          ├── [Colyseus Room] ── Game Logic (Node.js)
[Browser B] ──WebSocket──┘
```

---

## Quy ước Asset

### Thư mục
```
animation/
  black/          ← asset gốc (source of truth)
    <unit>/
      <anim>/     ← frame PNG + sheet PNG + GIF
      items/      ← projectile/item PNG
  test/           ← workspace phát triển (không dùng trong game)
```

### Kích thước canvas per unit
| Unit | Canvas | Sprite bbox (thực tế) | Scale giant |
|------|--------|----------------------|-------------|
| Sparta | 400×400 | ~91×205 px | 1.0× |
| Mage | 400×400 | ~109×226 px | 1.0× |
| Archer | 400×400 | ~133×162 px | 1.0× |
| Miner | 400×400 | ~150×178 px | 1.0× |
| Sword | 400×400 | ~161×157 px | 1.0× |
| Giant | 480×480 | ~154×195 px | **1.8–2.0×** in-engine |

> **Giant**: asset giữ nguyên 480×480, engine scale lên 1.8–2.0× khi render.
> Nếu sau khi test trông không đủ "giant", mới cân nhắc redraw canvas 700×700.

### Enemy variant (màu)
- **Không fork asset**. Dùng Phaser `setTint()` hoặc shader palette-swap runtime.
- Màu enemy tham khảo: maroon `#500505` ≈ `(80, 5, 5)`
- Có thể mở rộng N màu tùy ý (PvP 4 người, v.v.) mà không cần thêm file.

### Format output
- Frame đơn: `<anim>_NN.png` (RGBA, nền trong suốt)
- Spritesheet: `<anim>_sheet.png` (N frame × canvas_w, canvas_h)
- GIF: `<anim>.gif` (binary alpha, transparency=255)
- Projectile/item: PNG riêng trong `items/`

---

## Pipeline asset hiện tại

```
generate_<unit>.py  →  PNG frames + sheet + GIF
                    →  Lưu vào animation/test/<unit>/
                    →  Copy/move sang animation/black/<unit>/ khi đạt chuẩn
```

Mọi thay đổi code: chạy script → `Validate-ProjectRules.ps1` PASS → git commit.

---

## Ghi chú tương lai

- [ ] Viết Phaser 3 loader tự động đọc folder structure `animation/black/`
- [ ] Colyseus schema cho game state (units, gold, statue HP)
- [ ] Shader palette-swap cho enemy tint
- [ ] CI/CD: GitHub Actions build + deploy lên Fly.io
