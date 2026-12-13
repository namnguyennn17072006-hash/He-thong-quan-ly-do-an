# Báo cáo lỗi kiểm thử

| Mã | Lỗi | Mức độ | Test case | Người sửa | Trạng thái |
|---|---|---|---|---|---|
| [BUG-S2-01](#bug-s2-01) | Tài khoản tạo bằng Nhập danh sách không đăng nhập được | Cao | TC-S2-32, KB-S2-05 | Hữu Đạt, Dương | Đã sửa |

---

<a id="bug-s2-01"></a>
## BUG-S2-01: Tài khoản tạo bằng  tính năng Nhập danh sách không hiện mật khẩu hiện tại

**Lỗi:** Admin nhập file thì hệ thống tạo được tài khoản và có tạo mật khẩu ngẫu nhiên, nhưng không hiện mật khẩu

**Các bước:**
1. Đăng nhập `admin@demo.edu.vn`, vào **Nhập danh sách**.
2. Nhập file [nhap_hop_le.csv](sprint-2/du-lieu-test/nhap_hop_le.csv).
3. Đăng nhập bằng một tài khoản vừa tạo.

**Ảnh:** nhập xong báo "Đã tạo 5 tài khoản" nhưng không hiện mật khẩu, không có nút tải mật khẩu.

![BUG-S2-01](anh-chup/BUG-S2-01.jpg)

**Đã sửa:** commit `4140ba6` (Hữu Đạt). Test lại 10/12/2026: **Đạt**. Màn hình kết quả hiện bảng mật khẩu ban đầu và nút tải danh sách mật khẩu; tài khoản vừa nhập đăng nhập được và bị yêu cầu đổi mật khẩu.

![Test lại BUG-S2-01](anh-chup/RT-S2-32a.jpg)
