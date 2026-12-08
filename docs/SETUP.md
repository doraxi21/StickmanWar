# Hướng dẫn cài đặt, chạy dự án, kiểm thử & Deploy

Tài liệu này gom toàn bộ hướng dẫn kỹ thuật cho **StickmanWar** (tách riêng khỏi `README.md`).

---

## 1. Yêu cầu môi trường

- **Node.js 22 trở lên** — chạy game, server LAN/Online và kiểm thử JS (**không cần chạy `npm install`**, runtime không phụ thuộc gói npm ngoài).
- **Python 3** (qua `.venv` trong dự án, có `Pillow`) — chỉ cần khi chạy bộ test Python kiểm tra tài nguyên hoặc chạy các script dựng ảnh trong `scripts/`.

Nếu cần khởi tạo lại môi trường Python:

```powershell
python -m venv .venv
.\.venv\Scripts\pip install pillow
```

---

## 2. Chạy dự án cục bộ & LAN

### Chạy cục bộ (1 máy)

```powershell
npm start
```

Mở trình duyệt tại `http://127.0.0.1:4173` (dừng server bằng `Ctrl+C`).

### Chạy chế độ LAN (nhiều máy cùng Wi-Fi)

```powershell
npm run start:lan
```

Terminal sẽ in địa chỉ dạng `http://192.168.x.x:4173`. Máy khác cùng mạng chỉ cần mở địa chỉ đó bằng trình duyệt (không cần copy thư mục dự án; nếu Windows Firewall hỏi quyền cho `node.exe` ở lần đầu, chọn **Allow**).

---

## 3. Bố cục thư mục chính

- `index.html`, `style.css`, `server.mjs` — giao diện chính và HTTP/WebSocket server.
- `server/` — WebSocket server thuần RFC 6455 (`websocket.mjs`) và quản lý phòng chờ, ghép trận, tải trận đồng bộ (`rooms.mjs`).
- `src/config/` — chỉ số đơn vị (`units.js`), phép (`spells.js`), Pack (`packs.js`), bản đồ (`maps.js`), cân bằng 5 màn (`stages.js`).
- `src/engine/` — lõi mô phỏng độc lập DOM (`simulation.js`), Bot AI (`bot_ai.js`), bộ vẽ Canvas 2D (`renderer.js`).
- `src/net/` — client Online/LAN, đồng bộ snapshot và lật góc nhìn cho phe 2 (`online_client.js`).
- `src/ui/` — HUD chiến đấu (`hud.js`), quản lý màn hình (`screens.js`), âm thanh (`audio_engine.js`, `audio_settings.js`), hồ sơ tên người chơi (`player_profile.js`), nền động menu (`menu_backdrop.js`).
- `assets/` — tài nguyên runtime (không commit file ảnh/media vào Git; xem mục 5 để đóng gói khi deploy).
- `scripts/` — script hỗ trợ dựng ảnh và tải tài nguyên khi deploy (`fetch_assets.mjs`).
- `docs/` — tài liệu gameplay, đơn vị, UI, kỹ thuật và hướng dẫn chạy.
- `tests/` — bộ kiểm thử JS, Python và quy tắc dự án.
- `old/` — lưu trữ mã nguồn và tài nguyên cũ để tham khảo.

---

## 4. Kiểm thử & Xác thực

```powershell
npm run check
npm test
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
./tests/Validate-ProjectRules.ps1
./tests/Validate-Skills.ps1
git diff --check
```

Khi kiểm thử trực tiếp trên trình duyệt, đối chiếu thêm [checklist trình duyệt](../tests/Browser-Checklist.md).

---

## 5. Deploy & Đẩy bản cập nhật mới lên Render.com

Dự án đã có sẵn file cấu hình [`render.yaml`](../render.yaml) (Node 22, vùng **Singapore**, gói Free, endpoint `/health`).

### Trường hợp A: Chỉ sửa code / giao diện / gameplay (không đổi ảnh trong `assets/`)

```powershell
git push origin main
```

Render sẽ tự động nhận commit mới và deploy lại trong ~30–60 giây.

### Trường hợp B: Có thêm hoặc sửa ảnh trong `assets/` (sprite mới, map mới, quái sự kiện mới...)

Vì thư mục `assets/` không commit lên Git, cần cập nhật gói `assets.tar.gz` trên GitHub Releases:

1. **Nén lại thư mục `assets/` trên máy bạn:**
   ```powershell
   npm run pack:assets
   ```
   *(Tạo ra file `assets.tar.gz` mới nhất ở thư mục gốc; file này đã được bỏ qua trong `.gitignore`.)*
2. **Đẩy code mới lên GitHub:**
   ```powershell
   git push origin main
   ```
3. **Up `assets.tar.gz` mới lên GitHub Releases:**
   - Vào trang repo trên GitHub → **Releases** → **Draft a new release**.
   - Đặt tag mới (ví dụ `assets-v2`), đính kèm file `assets.tar.gz` vừa nén → bấm **Publish release**.
   - Chuột phải vào file `assets.tar.gz` → **Copy link address**.
4. **Cập nhật trên Render:**
   - Mở Dashboard Render → chọn Web Service `stickman-war` → mục **Environment**.
   - Đổi giá trị biến **`ASSETS_ARCHIVE_URL`** sang link `assets-v2` mới copy → bấm **Save, rebuild, and deploy**.
   - *(Nếu bạn up đè lên tag cũ cùng tên link thì vào **Manual Deploy → Clear build cache & deploy**.)*
