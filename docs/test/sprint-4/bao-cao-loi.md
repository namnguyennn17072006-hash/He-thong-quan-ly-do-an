# Báo cáo lỗi Sprint 4

| Mã | Lỗi | Mức độ | Test case | Người sửa | Trạng thái |
|---|---|---|---|---|---|
| [BUG-S4-01](#bug-s4-01) | Số ngày còn lại của task ở Tổng quan lệch 1 ngày so với trang Mốc & task | Thấp | TC-S4-44 | Dương | Đã sửa, test lại Đạt |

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

**Cách sửa** (commit `e003cad`, nhánh `feature/sprint-4`, đã gộp vào `main`): thêm hàm dùng chung `GPM.daysUntil` trong `ui.js`, đếm theo ngày lịch. `dashboard.js` (hàm `dueBadge`) và `progress.js` cùng gọi hàm này.

**Test lại** (13/12/2026, trên `main` commit `88f805f`, DB vừa reset):

| Kiểm tra | Kết quả |
|---|---|
| So từng task trong khối Task sắp đến hạn với trang Mốc & task | Đạt: "Viết chương 4" 3/3 ngày, "Tích hợp luồng chấm điểm hội đồng" 5/5, "Chuẩn bị slide bảo vệ" 5/5 |
| Giả lập đồng hồ ngày 12/12 lúc 00:05, 12:00, 16:30, 23:55, hạn 17/12 23:59 | Đạt: luôn ra 5 ngày (công thức cũ ra 6) |
| Biên: hạn 13/12 08:00, 12/12 23:59, 11/12 23:59, ngày "2026-12-17" | Đạt: 1 ("Ngày mai"), 0 ("Hôm nay"), −1 (quá hạn), 5 |
| Hồi quy 58 test case + unit test backend | Đạt: 58/58, 16/16 |

![BUG-S4-01 sau khi sửa](../anh-chup/BUG-S4-01-retest.jpg)
