# Đặc tả gameplay Stickfront

Ưu tiên triển khai chiến dịch Offline 1v1 (và mở rộng màn có tượng đặc trưng ở chế độ Online). Người chơi và Bot khai thác vàng, tuyển quân, sử dụng phép hỗ trợ định hướng, tranh đoạt thính tiếp tế rồi phá tượng đối phương về 0 máu. Tra vũ khí và hành vi chiến đấu từng lớp quân tại [đặc tả đơn vị](UNITS.md). Trạng thái triển khai thực tế nằm ở [tiến trình](../PROGRESS.md).

## Phân chia 7 khu vực bản đồ & Bố trí mỏ vàng

Bản đồ chuẩn rộng **`3200×360`** (`5` khung hình `640×360`), chia thành **7 khu vực** (khu An toàn thu gọn bằng `1/2`, ngăn với khu Phòng thủ bằng **chông gỗ hướng về phía trước**, loại bỏ hoàn toàn vạch đứt/cờ đánh dấu nhân tạo):

```text
an toàn____|-----thủ------|>>>>>công>>>>>|...........giao tranh (960px).............|<<<<<<công<<<<<|----thủ-----|____an toàn
```

- **Khu An toàn (gọn 1/2 chiều rộng hiển thị)**: Địch không thể vượt qua chông gỗ để vào. Cung thủ & Pháp sư đứng sát phía sau chông gỗ có thể bắn ra ngoài; lính cận chiến & thợ rút sâu hơn về phía sau rìa camera (vẫn tồn tại sẵn trong scene để chuyển cờ là lao ra ngay không bị trễ tải).
- **Khu Phòng thủ (`520px`/phe)**: Tượng mỗi bên đặt chính giữa. Khi Thủ (`Q`), tuyến thủ tự động đẩy lên bằng **vị trí thợ mỏ đứng cao nhất + `1` chiều cao Khổng lồ (`96px`)** (không thấp hơn Tượng + `1` Giant), trải đội hình hàng chéo để luôn bảo vệ an toàn toàn bộ thợ đang đào và Tượng.
- **Khu Giao tranh chính (`960px` = 1.5 màn hình ở giữa)**: Vùng đụng độ trung tuyến rộng rãi và là nơi **Thính tiếp tế** (dù thả góc Side-View 2D) rơi xuống.
- **Mỏ vàng (4 mỏ/phe, 1 thợ khởi đầu, tối đa 4 thợ)**:
  - **Chế độ Offline**: Phe Người chơi đặt mỏ #1 **ngay sau tượng trong khu Phòng thủ**, mỏ #2 ở ranh Phòng thủ–Tấn công, 2 mỏ ở khu Tấn công. Phe Bot giữ mỏ #1 nằm trong **khu An toàn** để tăng độ thử thách.
  - **Chế độ Online**: Cả 2 bên bố trí mỏ đối xứng hoàn toàn như nhau.

## Cân bằng chỉ số, Trần quân số (`24 unit`, không tính Thợ mỏ) & Tầm bắn theo chuẩn chiều cao Giant

Lấy chiều cao Khổng lồ (`GIANT_H = 96px` tọa độ logic) làm thước đo chuẩn; giới hạn tối đa **`24 unit`** (chỉ tính lính chiến đấu, **Thợ mỏ = `0 unit`**, giới hạn riêng tối đa `4/4` thợ):

| Đơn vị | Giá (◆) | Máu | Sát thương | Quy đổi `unit` | Tầm đánh | Điểm sức mạnh |
|---|---:|---:|---|---:|---|---:|
| Thợ mỏ (`miner`) | 150 | 100 | Khai thác `+35◆/s` | **0** *(tối đa 4 thợ)* | Cận | 0 |
| Kiếm sĩ (`sword`) | 125 | 100 | `14` (chém) / `28` (nhảy chém) | **1 unit** | Cận | 10 |
| Cung thủ (`archer`) | 300 | 75 | `12` (thẳng) / `20–26` (vòng cung) | **1 unit** | Tối đa **`3 × Giant`** (`288px`) | 16 |
| Giáo khiên (`sparta`) | 500 | 420 | `20` (chọc làm chậm) / `18` (kiếm) / `75` (ném giáo) | **2 unit** | Cận | 30 |
| Pháp sư (`mage`) | 1200 | 150 | `45` (đơn) / `65` (AOE) | **4 unit** | Tối đa **`2.5 × Giant`** (`240px`) | 50 |
| Khổng lồ (`giant`) | 1500 | 1050 | `42` (đập AOE) / `30` (dậm) | **4 unit** | Cận | 75 |

- **Thu nhập nền**: `+12◆/s` + `+35◆/s` mỗi thợ đang đào. Tượng mỗi bên `2500 HP` (mốc `75% / 50% / 25%`).
- **Mũi tên vật lý của Cung thủ**: Mảnh, tốc độ bay nhanh, giới hạn cứng tầm tối đa **`3 × Giant` (`288px`)** (không tự động bắn xuyên bản đồ). Mũi tên trượt găm đất sẽ tự xóa sau **`1 giây`**.

## Chỉ huy toàn quân

- Điều khiển gọn nhẹ nhịp độ nhanh với 3 lệnh toàn quân: **`Rút [W]`**, **`Thủ [Q]`**, **`Công [E]`** (đã lược bỏ chế độ chọn nhóm lẻ).
- **Tự rút của Thợ**: Địch tràn vào khu Phòng thủ → thợ tự rút về khu An toàn; khi lệnh `Thủ` bật, lính tự động dâng cao hơn thợ xa nhất `1 × Giant` để bọc lót.

## Bot AI: Chủ động tấn công dồn dập, giữ 3–5 quân thủ & 4 mốc HP (không cộng dồn)

- **Thế đánh chủ động**: Khi Bot áp đảo về lực chiến (`>= 1.15×`) hoặc quân số (`hơn >= 2 lính chiến đấu`), Bot lập tức **tấn công dồn dập** trên mọi giai đoạn, đẩy cả Cung thủ & Pháp sư lên tuyến chiến đấu; chỉ giữ **`3–5` lính ngẫu nhiên** ở lại giữ nhà/mỏ.

- **Buff theo 4 mốc %HP tượng Bot (tách biệt theo mốc hiện tại, KHÔNG cộng dồn)**:
  1. `75%–100% HP`: Không buff thêm gì; ưu tiên Thủ, cử `2–5` quân thám thính.
  2. `50%–75% HP`: Được buff tiếp tế vàng khẩn khi bị tấn công (cooldown **`45s`**).
  3. `25%–50% HP`: Cộng thêm **`+15◆/s`** + tung miễn phí **1 phép ngẫu nhiên** khi bị tấn công (cooldown **`40s`**).
  4. `0%–25% HP`: Cộng thêm **`+30◆/s`** + tung miễn phí **2 phép ngẫu nhiên** khi bị tấn công (cooldown **`40s`**).
- **Phép Bot tự mua bằng dòng tiền thật (tách riêng với buff mốc HP)**: Bot luôn ưu tiên mua Thợ → Lính trước khi trích vàng dư mua phép; chọn phép theo xác suất trọng số:
  - Khi **Thủ** (đủ sức mạnh & địch tràn đông, KHÔNG dùng Khiên cho nhóm thủ rảnh): địch ở xa → ưu tiên **Băng Gai**; ở giữa → ưu tiên **Sét**; sát tượng → ưu tiên **Vụ Nổ Nấm**.
  - Khi **Công**: giao tranh căng ở giữa → ưu tiên **Khiên** (chỉ bật khi hàm `isInActiveCombat` xác nhận đang đánh nhau) > **Vụ Nổ Nấm** > **Sét** > **Băng Gai**; khi áp sát khu thủ người chơi và chết nhiều → ưu tiên **Khiên** bảo vệ + **Sét/Băng** chặn đường rút về khu An toàn.

## 5 Phép hỗ trợ tích trữ (`patch-gg/pixelfx`) & Sự kiện Thính tiếp tế (`30s`)

- **Phạm vi thi triển phép định hướng**: Trong **nửa sân nhà** được cast tự do mọi vị trí; khi sang **nửa sân địch**, tầm cast tối đa bị giới hạn tại **`vị trí quân cao nhất bên mình + 1 chiều cao Giant (+96px)`** (hiển thị đường giới hạn trực quan khi ngắm phép).

1. **Khiên Quân (`275◆ · Z`)**: Thêm thanh giáp xanh ngay trên thanh máu từng lính (không vẽ vòm tròn rối mắt), tồn tại **`30s`**.
2. **Khiên Tượng (`300◆ · G`, kích hoạt ngay)**: Bọc vòm khiên năng lượng 360° (`holy/divine-shield` của `pixelfx`) quanh Tượng nhà, cộng **`+450` giáp hấp thụ sát thương** (tối đa `600`, hiệu lực **`15s`**) kèm thanh giáp xanh trên thanh máu Tượng.
3. **Băng Gai (`225◆ · X`)**: Mũi nhọn băng (`ice/ice-spikes`) trồi lên theo sóng từ mặt đất rồi vỡ tan, giảm `50%` tốc độ địch và gây sát thương băng theo thời gian (`5s`).
4. **Sét Đánh (`350◆ · V`)**: Tia sét giáng thẳng từ trên trời (`lightning/lightning-strike`) gây `95` sát thương + choáng ngắn.
5. **Bom Nấm (`500◆ · B`)**: Vụ nổ mây nấm thân chữ X dày (`custom/mushroom-x` dựng trên `pixelfx`), gây `130` sát thương diện rộng (tách biệt hoàn toàn với hiệu ứng nổ lửa của Pháp sư).

- **Sự kiện Thính mỗi `30s`**: Hòm gỗ dù thả góc Side-View rơi ở khu Giao tranh chính (`+1000◆` hoặc `+2` phép); khi mang về Tượng sẽ bung hiệu ứng mở rương `pickups/chest-open`. Chỉ các unit **`Kiếm sĩ`, `Giáo khiên`, `Cung thủ`** được nhặt, và hệ thống chỉ chọn **duy nhất 1 lính đủ điều kiện gần thính nhất** chạy ra lấy; toàn bộ quân còn lại tiếp tục chiến đấu và bọc lót.

## Phe Địch độc lập (`v3/enemy/`)

Toàn bộ 6 unit phe Địch (Chaos / Blood-Iron: mũ sừng sắt, khiên bát giác răng nanh, kiếm răng cưa, mũ phù thủy sừng, chùy gai titan) và tượng đá hắc diện thạch đội vương miện đều được dựng mới độc lập trong `animation/test/v3/enemy/`, không dùng lớp phủ hay nhuộm đè lên phe Người chơi.
