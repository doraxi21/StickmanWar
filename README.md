# StickmanWar — HD Hi-Bit 1v1 Tactical Game

Phiên bản chính thức chạy trực tiếp trên trình duyệt bằng HTML/CSS, Canvas 2D HD Hi-Bit (`1280×720`, bản đồ toàn cảnh `6400×720` / 7 khu vực logic `3200×360`) và ES Modules thuần (`src/`), hỗ trợ 2 chế độ **Offline Chiến dịch (5 màn)** và **Online Đối xứng**.

## Chạy thử

Cần Node.js 22 trở lên. Trong thư mục gốc chạy:

```powershell
npm start
```

Mở trình duyệt tại http://127.0.0.1:4173 (dừng server bằng `Ctrl+C`).

- **Bố cục project chính**:
  - `index.html`, `style.css`, `server.mjs` — entrypoint và static server cục bộ.
  - `src/config/` — dữ liệu unit, phép, pack (khóa chọn độc quyền Online), bản đồ Offline/Online, và cân bằng 5 màn.
  - `src/engine/` — lõi mô phỏng độc lập DOM (`simulation.js`), Bot AI (`bot_ai.js`), và bộ vẽ HD Hi-Bit (`renderer.js`).
  - `src/ui/` — HUD tương tác (`hud.js`).
  - `assets/` — tài nguyên runtime thống nhất (`units/order`, `units/chaos`, `maps/03_frost`, `props`, `vfx` — không commit media nhị phân, tái tạo bằng `scripts/` + `drafts/image_recipes/`).
  - `old/` — toàn bộ mã nguồn, animation, assets, drafts và test cũ được lưu trữ an toàn để tham khảo.
- Xem chi tiết chỉ số, cân bằng Bot theo màn và cơ chế chiến đấu tại [đặc tả gameplay](docs/GAMEPLAY.md), [đặc tả đơn vị](docs/UNITS.md) và [tiến trình](PROGRESS.md).

## Kiểm tra

```powershell
npm run check
npm test
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
./tests/Validate-ProjectRules.ps1
./tests/Validate-Skills.ps1
git diff --check
```

Các bộ test kiểm tra đầy đủ lõi chiến đấu/kinh tế/cân bằng Bot 5 màn (`tests/simulation.test.mjs`), cấu trúc tài nguyên & dual map Offline/Online (`tests/test_main_assets.py`), hợp đồng UI (`tests/test_ui_contract.py`) và recipe sinh ảnh (`tests/test_image_recipes.py`). Khi kiểm thử trên trình duyệt, đối chiếu thêm theo [checklist trình duyệt](tests/Browser-Checklist.md).
