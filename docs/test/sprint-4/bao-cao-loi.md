# Báo cáo lỗi Sprint 4

| Mã | Lỗi | Mức độ | Test case | Người sửa | Trạng thái |
|---|---|---|---|---|---|
| [BUG-S4-01](#bug-s4-01) | Số ngày còn lại của task ở Tổng quan lệch 1 ngày so với trang Mốc & task | Thấp | TC-S4-44 | | Chưa sửa |

---

<a id="bug-s4-01"></a>
## BUG-S4-01: Số ngày còn lại của task ở Tổng quan lệch 1 ngày so với trang Mốc & task

**Lỗi:** cùng một task, trang **Mốc & task** ghi "còn 5 ngày" nhưng khối **Task sắp đến hạn** ở **Tổng quan** ghi "Còn 6 ngày".

**Các bước:**
1. Đăng nhập `duc.nm224012@sis.demo.edu.vn`.
2. Mở **Mốc & task**, xem task "Chuẩn bị slide bảo vệ" (hạn 17/12/2026 23:59, test ngày 12/12/2026).
3. Mở **Tổng quan**, xem cùng task trong khối **Task sắp đến hạn**.

**Ảnh:**

![BUG-S4-01](../anh-chup/BUG-S4-01.jpg)

**Nguyên nhân:** `progress.js` đếm theo ngày lịch (17/12 − 12/12 = 5), còn `dashboard.js` (dòng 387) làm tròn lên số giờ còn lại (`Math.ceil`) nên ra 6. Nên dùng chung một cách tính.
