# Kết quả kiểm thử Sprint 2

**Nhánh:** `feature/backend` (commit `ad7fff3`) · **Người test:** Hùng · **Ngày:** 09/12/2026
**Test lại:** 10/12/2026 trên commit `4140ba6` (sửa BUG-S2-01)
**Môi trường:** Docker (MySQL 8.4 + backend), trình duyệt Edge, dữ liệu mẫu ban đầu.
**Test case:** [test-cases.md](test-cases.md) · **Lỗi:** [bao-cao-loi.md](../bao-cao-loi.md) · **Ảnh:** [anh-chup/](../anh-chup/)

## Tổng hợp

| | Tổng | Đạt | Không đạt |
|---|---:|---:|---:|
| Test case | 43 | 43 | 0 |
| Kịch bản đầu cuối | 5 | 5 | 0 |
| Unit test backend | 5 | 5 | 0 |

**Lỗi phát hiện:** [BUG-S2-01](../bao-cao-loi.md#bug-s2-01) — nhập danh sách tạo được tài khoản nhưng không hiện mật khẩu, nên người dùng không đăng nhập được (TC-S2-32, KB-S2-05). **Đã sửa**, test lại 10/12: Đạt.

## Kết quả từng test case

### Đăng nhập

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S2-01 | Đăng nhập đúng | Đạt | [1](../anh-chup/TC-S2-01.jpg) |
| TC-S2-02 | Menu Admin | Đạt | [1](../anh-chup/TC-S2-02.jpg) |
| TC-S2-03 | Sai mật khẩu | Đạt | [1](../anh-chup/TC-S2-03.jpg) |
| TC-S2-04 | Email không tồn tại | Đạt | [1](../anh-chup/TC-S2-04.jpg) |
| TC-S2-05 | Bỏ trống, sai định dạng | Đạt | [1](../anh-chup/TC-S2-05a.jpg), [2](../anh-chup/TC-S2-05b.jpg) |
| TC-S2-06 | Khoá sau 3 lần sai | Đạt | [1](../anh-chup/TC-S2-06a.jpg), [2](../anh-chup/TC-S2-06b.jpg), [3](../anh-chup/TC-S2-06c.jpg), [4](../anh-chup/TC-S2-06d.jpg) |
| TC-S2-07 | Tài khoản đang bị khoá | Đạt | [1](../anh-chup/TC-S2-07.jpg) |
| TC-S2-08 | Tài khoản bị vô hiệu hoá | Đạt | [1](../anh-chup/TC-S2-08.jpg) |
| TC-S2-09 | Đổi mật khẩu lần đầu | Đạt | [1](../anh-chup/TC-S2-09.jpg) |
| TC-S2-10 | Đăng xuất | Đạt | [1](../anh-chup/TC-S2-10a.jpg), [2](../anh-chup/TC-S2-10b.jpg) |
| TC-S2-11 | Phiên không hợp lệ | Đạt | [1](../anh-chup/TC-S2-11.jpg) |

### Phân quyền

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S2-12 | Chặn trang | Đạt | [1](../anh-chup/TC-S2-12a.jpg), [2](../anh-chup/TC-S2-12b.jpg) |
| TC-S2-13 | Chặn API | Đạt | [1](../anh-chup/TC-S2-13.jpg) |
| TC-S2-14 | Đổi vai trò | Đạt | [1](../anh-chup/TC-S2-14a.jpg), [2](../anh-chup/TC-S2-14b.jpg), [3](../anh-chup/TC-S2-14c.jpg) |

### Hồ sơ, đổi mật khẩu

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S2-15 | Xem hồ sơ | Đạt | [1](../anh-chup/TC-S2-15.jpg) |
| TC-S2-16 | Đổi mật khẩu | Đạt | [1](../anh-chup/TC-S2-16a.jpg), [2](../anh-chup/TC-S2-16b.jpg), [3](../anh-chup/TC-S2-16c.jpg) |
| TC-S2-17 | Sai mật khẩu cũ | Đạt | [1](../anh-chup/TC-S2-17.jpg) |
| TC-S2-18 | Mật khẩu mới không hợp lệ | Đạt | [1](../anh-chup/TC-S2-18a.jpg), [2](../anh-chup/TC-S2-18b.jpg), [3](../anh-chup/TC-S2-18c.jpg), [4](../anh-chup/TC-S2-18d.jpg) |

### Quản lý tài khoản

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S2-19 | Tạo tài khoản | Đạt | [1](../anh-chup/TC-S2-19a.jpg), [2](../anh-chup/TC-S2-19b.jpg) |
| TC-S2-20 | Trùng email | Đạt | [1](../anh-chup/TC-S2-20.jpg) |
| TC-S2-21 | Trùng mã số | Đạt | [1](../anh-chup/TC-S2-21.jpg) |
| TC-S2-22 | Nhập sai | Đạt | [1](../anh-chup/TC-S2-22.jpg) |
| TC-S2-23 | Sửa, đặt lại mật khẩu | Đạt | [1](../anh-chup/TC-S2-23a.jpg), [2](../anh-chup/TC-S2-23b.jpg), [3](../anh-chup/TC-S2-23c.jpg) |
| TC-S2-24 | Vô hiệu hoá, kích hoạt | Đạt | [1](../anh-chup/TC-S2-24a.jpg), [2](../anh-chup/TC-S2-24b.jpg), [3](../anh-chup/TC-S2-24c.jpg), [4](../anh-chup/TC-S2-24d.jpg) |
| TC-S2-25 | Mở khoá | Đạt | [1](../anh-chup/TC-S2-25a.jpg), [2](../anh-chup/TC-S2-25b.jpg), [3](../anh-chup/TC-S2-25c.jpg) |
| TC-S2-26 | Tự vô hiệu hoá | Đạt | [1](../anh-chup/TC-S2-26a.jpg), [2](../anh-chup/TC-S2-26b.jpg) |
| TC-S2-27 | Tìm, lọc | Đạt | [1](../anh-chup/TC-S2-27a.jpg), [2](../anh-chup/TC-S2-27b.jpg) |

### Nhập danh sách

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S2-28 | File hợp lệ | Đạt | [1](../anh-chup/TC-S2-28a.jpg), [2](../anh-chup/TC-S2-28b.jpg) |
| TC-S2-29 | File có dòng lỗi | Đạt | [1](../anh-chup/TC-S2-29a.jpg), [2](../anh-chup/TC-S2-29b.jpg), [3](../anh-chup/TC-S2-29-loi_nhap_danh_sach.csv) |
| TC-S2-30 | Sai định dạng | Đạt | [1](../anh-chup/TC-S2-30a.jpg), [2](../anh-chup/TC-S2-30b.jpg) |
| TC-S2-31 | File Excel | Đạt | [1](../anh-chup/TC-S2-31a.jpg), [2](../anh-chup/TC-S2-31b.jpg) |
| TC-S2-32 | Đăng nhập tài khoản vừa nhập | Đạt (test lại 10/12, [BUG-S2-01](../bao-cao-loi.md#bug-s2-01) đã sửa) | [3](../anh-chup/RT-S2-32a.jpg), [4](../anh-chup/RT-S2-32b.jpg) |

### Học kỳ và đợt đồ án

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S2-33 | Tạo học kỳ | Đạt | [1](../anh-chup/TC-S2-33a.jpg), [2](../anh-chup/TC-S2-33b.jpg) |
| TC-S2-34 | Trùng mã, ngày ngược | Đạt | [1](../anh-chup/TC-S2-34a.jpg), [2](../anh-chup/TC-S2-34b.jpg) |
| TC-S2-35 | Một học kỳ hiện tại | Đạt | [1](../anh-chup/TC-S2-35.jpg) |
| TC-S2-36 | Tạo đợt 4 mốc | Đạt | [1](../anh-chup/TC-S2-36a.jpg), [2](../anh-chup/TC-S2-36b.jpg) |
| TC-S2-37 | Thiếu mốc | Đạt | [1](../anh-chup/TC-S2-37.jpg) |
| TC-S2-38 | Mốc chồng nhau | Đạt | [1](../anh-chup/TC-S2-38a.jpg), [2](../anh-chup/TC-S2-38b.jpg) |
| TC-S2-39 | Mốc ngoài học kỳ | Đạt | [1](../anh-chup/TC-S2-39a.jpg), [2](../anh-chup/TC-S2-39b.jpg) |
| TC-S2-40 | Sai vai trò | Đạt | [1](../anh-chup/TC-S2-40a.jpg), [2](../anh-chup/TC-S2-40b.jpg) |

### Học kỳ cũ, thông báo

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S2-41 | Xem học kỳ cũ | Đạt | [1](../anh-chup/TC-S2-41.jpg) |
| TC-S2-42 | Ẩn điểm với SV | Đạt | [1](../anh-chup/TC-S2-42.jpg) |
| TC-S2-43 | Thông báo | Đạt | [1](../anh-chup/TC-S2-43.jpg) |

## Kịch bản đầu cuối

| Mã | Kịch bản | Kết quả | Ảnh |
|---|---|---|---|
| KB-S2-01 | Tài khoản mới | Đạt | [1](../anh-chup/KB-S2-01a.jpg), [2](../anh-chup/KB-S2-01b.jpg), [3](../anh-chup/KB-S2-01c.jpg), [4](../anh-chup/KB-S2-01d.jpg) |
| KB-S2-02 | Khoá và mở khoá | Đạt | [1](../anh-chup/KB-S2-02a.jpg), [2](../anh-chup/KB-S2-02b.jpg), [3](../anh-chup/KB-S2-02c.jpg) |
| KB-S2-03 | Vô hiệu hoá | Đạt | [1](../anh-chup/KB-S2-03a.jpg), [2](../anh-chup/KB-S2-03b.jpg), [3](../anh-chup/KB-S2-03c.jpg), [4](../anh-chup/KB-S2-03d.jpg) |
| KB-S2-04 | Mở học kỳ mới | Đạt | [1](../anh-chup/KB-S2-04a.jpg), [2](../anh-chup/KB-S2-04b.jpg), [3](../anh-chup/KB-S2-04c.jpg) |
| KB-S2-05 | Nhập danh sách | Đạt (test lại 10/12, [BUG-S2-01](../bao-cao-loi.md#bug-s2-01) đã sửa) | [1](../anh-chup/RT-S2-32a.jpg), [2](../anh-chup/RT-S2-32b.jpg) |
