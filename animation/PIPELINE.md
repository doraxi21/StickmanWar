# Quy trình sản xuất Animation & VFX cho Stickman War

Tài liệu này quy định quy trình chuẩn hóa việc tạo **Nhân vật (Character Animation)** bằng **Code / Rig** và **Hiệu ứng (VFX)** bằng **`beanfx`** trong thư mục `animation/`.

---

## 1. Quy ước chung (Bắt buộc)

* **Góc nhìn:** **2D Side-View** (nhìn ngang hoàn toàn, song song mặt đất). Tuyệt đối tránh góc nhìn top-down hoặc 3/4.
* **Hướng mặc định:** Nhân vật và hiệu ứng định hướng **quay sang phải** (`facing right`). Game sẽ tự lật ngang (`flipX`) khi quay trái.
* **Định dạng đầu ra:**
  * Nền trong suốt (`transparent PNG`).
  * Sprite sheet kèm metadata (JSON) và bản xem trước (`GIF` / `contact.png`) để kiểm tra nhanh.

---

## 2. Quy trình tạo Nhân vật (Code / Rig)

Áp dụng chung cho mọi unit trong game (ví dụ các nhóm hành động cơ bản: `idle`, `move`, `attack`, `skill`, `hit`, `die`).

1. **Thiết kế & Khung xương (Rig / Anchor):**
   * Giữ phong cách stickman đặc trưng của `Stickman war` (nét vẽ mượt, tỷ lệ đồng nhất giữa các unit).
   * Khóa điểm neo (`anchor`: chân nhân vật chạm đáy giữa khung hình) để chuyển động không bị giật tâm.
2. **Diễn hoạt bằng Code:**
   * Viết hàm diễn hoạt theo chu kỳ thời gian (`sin`/`cos` hoặc keyframe nội suy) cho từng nhóm hành động (`move`, `attack`, `skill`, `die`...).
   * Đảm bảo vòng lặp (`loop`) khép kín mượt mà ở frame đầu và frame cuối.
3. **Đóng gói:**
   * Xuất thành các frame PNG nền trong suốt + sprite sheet + `.gif` xem trước vào `animation/test/<unit>/<action>/`.

---

## 3. Quy trình tạo Hiệu ứng VFX (`beanfx`)

Áp dụng chung cho mọi hiệu ứng chiến đấu (ví dụ: đòn đánh/chém `slash`, va chạm `impact`, đường đạn `projectile`, vùng nổ `explosion`, hiệu ứng kỹ năng `skill-vfx`).

1. **Thiết lập Brief đúng góc nhìn:**
   * Mô tả rõ chuyển động theo **2D side-view**:
     * *Đòn đánh / Chém:* Vệt sáng quét theo mặt phẳng ngang/chéo phù hợp với tầm đánh của nhân vật.
     * *Va chạm / Vụ nổ:* Bùng phát theo góc nhìn ngang (ví dụ `ground-impact`: khói lửa hất tung **lên trên và tỏa sang hai bên**, không tỏa tròn đều kiểu top-down).
2. **Render bằng `beanfx`:**
   * Chạy `beanfx` để sinh hiệu ứng và xuất trọn bộ:
     * Sprite sheet (`.png`)
     * Metadata Aseprite (`.json`)
     * Ảnh động xem trước (`.gif`) và trang preview.
3. **Lưu trữ:**
   * Lưu vào `animation/test/<vfx>/` (hoặc `animation/test/<unit>/<vfx>/` nếu gắn riêng cho một unit cụ thể).

---

## 4. Kiểm tra chất lượng (Checklist trước khi đưa vào game)

* [ ] Đúng góc nhìn **2D side-view**, không bị lệch sang top-down.
* [ ] Nền trong suốt sạch, không còn viền trắng/xanh.
* [ ] Chuyển động mượt, không bị giật tâm (`anchor` ổn định giữa các frame).
* [ ] Có file `.gif` hoặc preview để kiểm tra trực quan trước khi tích hợp vào `src/`.
