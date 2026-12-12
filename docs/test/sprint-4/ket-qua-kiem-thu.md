# Kết quả kiểm thử Sprint 4

**Nhánh:** `feature/sprint-4` (commit `af9a74d`, đã gộp backend Sprint 4)  
**Ngày test:** 12/12/2026  
**Test case:** [test-cases.md](test-cases.md) · **Lỗi:** [bao-cao-loi.md](bao-cao-loi.md) · **Ảnh:** [anh-chup/](../anh-chup/)

## Tổng hợp

| | Tổng | Đạt | Không đạt |
|---|---:|---:|---:|
| Test case | 58 | 58 | 0 |
| Kịch bản đầu cuối | 5 | 5 | 0 |
| Unit test backend | 16 | 16 | 0 |

**Lỗi phát hiện:** 1 lỗi nhỏ, [BUG-S4-01](bao-cao-loi.md): Tổng quan và trang Mốc & task hiện số ngày còn lại của cùng một task lệch nhau 1 ngày. Dương đã sửa (commit `e003cad`); test lại ngày 13/12/2026 trên `main` (`88f805f`): Đạt, hồi quy 58/58 Đạt, unit test 16/16.

**Ghi chú:** sửa slot họp (TC-S4-54) và chuyển "Đủ điều kiện bảo vệ" (TC-S4-57, 58) mới có API, giao diện chưa có nút nên test bằng API. TC-S4-56, 57 chỉ gọi API nên không có ảnh.

## Kết quả từng test case

### Nhóm đồ án, quyền xem

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S4-01 | GV xem nhóm | Đạt | [1](../anh-chup/TC-S4-01.jpg) |
| TC-S4-02 | SV xem nhóm | Đạt | [1](../anh-chup/TC-S4-02.jpg) |
| TC-S4-03 | SV chưa có nhóm | Đạt | [1](../anh-chup/TC-S4-03.jpg) |
| TC-S4-04 | Giáo vụ xem | Đạt | [1](../anh-chup/TC-S4-04.jpg) |
| TC-S4-05 | CNBM xem | Đạt | [1](../anh-chup/TC-S4-05.jpg) |
| TC-S4-06 | SV xem nhóm khác | Đạt | [1](../anh-chup/TC-S4-06.jpg) |

### Mốc tiến độ

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S4-07 | Thêm một mốc | Đạt | [1](../anh-chup/TC-S4-07.jpg) |
| TC-S4-08 | Mốc nhập sai | Đạt | [1](../anh-chup/TC-S4-08.jpg) |
| TC-S4-09 | Tạo nhiều mốc | Đạt | [1](../anh-chup/TC-S4-09a.jpg), [2](../anh-chup/TC-S4-09b.jpg) |
| TC-S4-10 | Sửa mốc | Đạt | [1](../anh-chup/TC-S4-10.jpg) |
| TC-S4-14 | Xoá mốc có task | Đạt | [1](../anh-chup/TC-S4-14a.jpg), [2](../anh-chup/TC-S4-14b.jpg) |
| TC-S4-15 | Xoá mốc có báo cáo | Đạt | [1](../anh-chup/TC-S4-15.jpg) |

### Task

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S4-11 | Giao task cho 1 SV | Đạt | [1](../anh-chup/TC-S4-11.jpg) |
| TC-S4-12 | Giao task cả nhóm | Đạt | [1](../anh-chup/TC-S4-12.jpg) |
| TC-S4-13 | Task nhập sai | Đạt | [1](../anh-chup/TC-S4-13.jpg) |
| TC-S4-16 | Task quá hạn | Đạt | [1](../anh-chup/TC-S4-16.jpg) |
| TC-S4-17 | Lọc không có kết quả | Đạt | [1](../anh-chup/TC-S4-17.jpg) |
| TC-S4-18 | SV đổi trạng thái | Đạt | [1](../anh-chup/TC-S4-18a.jpg), [2](../anh-chup/TC-S4-18b.jpg) |
| TC-S4-19 | SV sửa task | Đạt | [1](../anh-chup/TC-S4-19.jpg) |
| TC-S4-20 | GV mở lại task | Đạt | [1](../anh-chup/TC-S4-20.jpg) |
| TC-S4-46 | SV đổi task của bạn cùng nhóm | Đạt | [1](../anh-chup/TC-S4-46.jpg) |
| TC-S4-47 | SV lùi trạng thái | Đạt | [1](../anh-chup/TC-S4-47.jpg) |
| TC-S4-48 | GV sửa task | Đạt | [1](../anh-chup/TC-S4-48.jpg) |
| TC-S4-49 | GV xoá task | Đạt | [1](../anh-chup/TC-S4-49.jpg) |

### Báo cáo tiến độ

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S4-21 | Báo cáo nhập sai | Đạt | [1](../anh-chup/TC-S4-21.jpg) |
| TC-S4-22 | File sai loại / quá lớn | Đạt | [1](../anh-chup/TC-S4-22.jpg) |
| TC-S4-23 | Nộp báo cáo | Đạt | [1](../anh-chup/TC-S4-23a.jpg), [2](../anh-chup/TC-S4-23b.jpg) |
| TC-S4-24 | Nộp thêm khi chờ duyệt | Đạt | [1](../anh-chup/TC-S4-24.jpg) |
| TC-S4-25 | Nộp lại báo cáo đã duyệt | Đạt | [1](../anh-chup/TC-S4-25.jpg) |
| TC-S4-26 | Báo cáo cuối kỳ chưa mở | Đạt | [1](../anh-chup/TC-S4-26.jpg) |
| TC-S4-27 | GV yêu cầu sửa | Đạt | [1](../anh-chup/TC-S4-27a.jpg), [2](../anh-chup/TC-S4-27b.jpg) |
| TC-S4-28 | SV nộp lại | Đạt | [1](../anh-chup/TC-S4-28.jpg) |
| TC-S4-29 | GV duyệt, xem lịch sử | Đạt | [1](../anh-chup/TC-S4-29.jpg) |
| TC-S4-30 | Tải file đính kèm | Đạt | [1](../anh-chup/TC-S4-30.jpg) |
| TC-S4-31 | GV thấy báo cáo mới | Đạt | [1](../anh-chup/TC-S4-31.jpg) |
| TC-S4-55 | Nhiều đính kèm, file DOCX | Đạt | [1](../anh-chup/TC-S4-55a.jpg), [2](../anh-chup/TC-S4-55b.jpg) |

### Lịch họp

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S4-32 | GV mở khung giờ | Đạt | [1](../anh-chup/TC-S4-32a.jpg) |
| TC-S4-33 | Khung giờ nhập sai | Đạt | [1](../anh-chup/TC-S4-33.jpg) |
| TC-S4-34 | Mở trùng giờ | Đạt | [1](../anh-chup/TC-S4-34.jpg) |
| TC-S4-35 | Hai SV cùng đặt 1 slot | Đạt | [1](../anh-chup/TC-S4-35a.jpg), [2](../anh-chup/TC-S4-35b.jpg), [3](../anh-chup/TC-S4-35c.jpg) |
| TC-S4-36 | Đặt khi nhóm đã có lịch | Đạt | [1](../anh-chup/TC-S4-36.jpg) |
| TC-S4-37 | SV xem lịch | Đạt | [1](../anh-chup/TC-S4-37.jpg) |
| TC-S4-38 | GV xem lịch | Đạt | [1](../anh-chup/TC-S4-38.jpg) |
| TC-S4-39 | SV huỷ lịch (> 24 giờ) | Đạt | [1](../anh-chup/TC-S4-39.jpg) |
| TC-S4-40 | SV huỷ lịch (< 24 giờ) | Đạt | [1](../anh-chup/TC-S4-40.jpg) |
| TC-S4-41 | Nhóm 2 đặt thêm lịch | Đạt | [1](../anh-chup/TC-S4-41.jpg) |
| TC-S4-42 | GV huỷ, xoá slot | Đạt | [1](../anh-chup/TC-S4-42.jpg) |
| TC-S4-52 | Mở khung giờ trực tiếp | Đạt | [1](../anh-chup/TC-S4-52a.jpg), [2](../anh-chup/TC-S4-52b.jpg) |
| TC-S4-53 | Mở slot giờ đã qua | Đạt | [1](../anh-chup/TC-S4-53.jpg) |
| TC-S4-54 | GV sửa slot đã có nhóm đặt | Đạt | [1](../anh-chup/TC-S4-54.jpg) |

### Thông báo, Tổng quan

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S4-43 | Chuông thông báo | Đạt | [1](../anh-chup/TC-S4-43a.jpg), [2](../anh-chup/TC-S4-43b.jpg) |
| TC-S4-50 | Thông báo cho GV | Đạt | [1](../anh-chup/TC-S4-50.jpg), [2](../anh-chup/TC-S4-50b.jpg) |
| TC-S4-51 | Thông báo cho nhóm | Đạt | [1](../anh-chup/TC-S4-51.jpg), [2](../anh-chup/TC-S4-51b.jpg) |
| TC-S4-44 | Tổng quan SV | Đạt | [1](../anh-chup/TC-S4-44.jpg) |
| TC-S4-45 | Tổng quan GV | Đạt | [1](../anh-chup/TC-S4-45a.jpg), [2](../anh-chup/TC-S4-45b.jpg) |

### Trạng thái đồ án

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S4-56 | Đồ án đã bảo vệ | Đạt | API |
| TC-S4-57 | Chưa đủ điều kiện bảo vệ | Đạt | API |
| TC-S4-58 | Nộp cuối kỳ, đủ điều kiện bảo vệ | Đạt | [1](../anh-chup/TC-S4-58a.jpg), [2](../anh-chup/TC-S4-58b.jpg) |

## Kịch bản đầu cuối

| Mã | Kịch bản | Kết quả | Ảnh |
|---|---|---|---|
| KB-S4-01 | Lập kế hoạch | Đạt | [1](../anh-chup/TC-S4-07.jpg), [2](../anh-chup/TC-S4-09a.jpg), [3](../anh-chup/TC-S4-09b.jpg), [4](../anh-chup/TC-S4-11.jpg), [5](../anh-chup/TC-S4-12.jpg), [6](../anh-chup/TC-S4-43a.jpg) |
| KB-S4-02 | Làm task | Đạt | [1](../anh-chup/TC-S4-18a.jpg), [2](../anh-chup/TC-S4-18b.jpg), [3](../anh-chup/TC-S4-20.jpg) |
| KB-S4-03 | Nộp và duyệt báo cáo | Đạt | [1](../anh-chup/TC-S4-27a.jpg), [2](../anh-chup/TC-S4-27b.jpg), [3](../anh-chup/TC-S4-28.jpg), [4](../anh-chup/TC-S4-29.jpg) |
| KB-S4-04 | Đặt lịch họp | Đạt | [1](../anh-chup/TC-S4-32a.jpg), [2](../anh-chup/TC-S4-35b.jpg), [3](../anh-chup/TC-S4-35c.jpg), [4](../anh-chup/TC-S4-38.jpg), [5](../anh-chup/TC-S4-39.jpg), [6](../anh-chup/TC-S4-42.jpg) |
| KB-S4-05 | Quyền xem | Đạt | [1](../anh-chup/TC-S4-06.jpg), [2](../anh-chup/TC-S4-04.jpg), [3](../anh-chup/TC-S4-05.jpg), [4](../anh-chup/TC-S4-03.jpg) |
