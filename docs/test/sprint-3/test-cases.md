# Test case Sprint 3

**Phạm vi:** danh sách đề tài, đăng ký nguyện vọng, đề xuất và duyệt đề tài, xét nguyện vọng, phân công, Tổng quan.
**Nhánh:** `feature/sprint-3`
**Kết quả chi tiết và ảnh:** [ket-qua-kiem-thu.md](ket-qua-kiem-thu.md)

Mật khẩu chung: `Password@123`.

| Tài khoản | Vai trò | Ghi chú |
|---|---|---|
| `duc.tv@demo.edu.vn` | Giảng viên + CNBM KHMT | |
| `ngoc.tn@demo.edu.vn` | Giảng viên + CNBM KTMT | |
| `thanh.nt`, `oanh.nt`, `trung.tt` | Giảng viên KHMT | |
| `vui.lb`, `lan.nth` | Giảng viên KTMT | |
| `ha.nguyen@demo.edu.vn` | Giáo vụ | |
| `quan.lm234906@sis.demo.edu.vn` | Sinh viên | Chưa đăng ký |
| `tam.lt234297`, `nam.lh224388` | Sinh viên | Có NV1, NV2 đang chờ |
| `uyen.mp235218` | Sinh viên | Đã được nhận |
| `thao.dp225036` | Sinh viên | Chưa có đề tài |

**Tổng kết:** 39/39 test case Đạt · 5/5 kịch bản Đạt.

---

## 1. Danh sách đề tài, nguyện vọng

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S3-01 | Xem danh sách đề tài | — | Mở Danh sách đề tài | `quan.lm234906` | Hiện 20 đề tài, 7 giảng viên | Đạt |
| TC-S3-02 | Tìm đề tài | — | Gõ vào ô tìm | `thực tế ảo` | Thầy Trung lên đầu, chữ khớp tô màu | Đạt |
| TC-S3-03 | Tìm không có kết quả | — | Gõ từ khoá không có | `xyzkhongcodetai` | Báo "Không có đề tài phù hợp" | Đạt |
| TC-S3-04 | Chọn, sắp xếp NV | — | Thêm 2 đề tài, bấm ↑ ở NV2 | — | NV đổi thứ tự, nhãn "Chưa gửi" | Đạt |
| TC-S3-05 | Chọn quá 3 NV | Đã chọn 2 NV | Thêm NV thứ 3 | — | Đề tài khác hiện "Đã đủ 3 nguyện vọng" | Đạt |
| TC-S3-06 | Nhắc NV chưa gửi | Có NV chưa gửi | Mở Tổng quan | — | Dải nhắc "2 nguyện vọng chưa gửi" | Đạt |
| TC-S3-07 | Ghi chú quá dài | — | Gõ ghi chú NV2 | 300 ký tự | Chỉ nhận 250 ký tự | Đạt |
| TC-S3-08 | Gửi nguyện vọng | Có 2 NV nháp | Ghi chú NV1, bấm Gửi | "…QR động" | Báo đã gửi; NV2 "Được xét sau khi NV1 có kết quả" | Đạt |
| TC-S3-09 | GV thấy nguyện vọng | Đã làm TC-08 | Mở Duyệt đăng ký | `vui.lb` | Thấy Lưu Minh Quân kèm ghi chú | Đạt |
| TC-S3-10 | Huỷ nguyện vọng | Đã gửi NV | Huỷ NV2 | — | NV2 thành "Đã huỷ" | Đạt |
| TC-S3-11 | SV đã được nhận | — | Mở Đăng ký nguyện vọng | `uyen.mp235218` | Báo đã được nhận, không gửi thêm được | Đạt |

## 2. Đề xuất và duyệt đề tài

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S3-12 | Đề xuất ngoài mốc | Mốc đề xuất đã đóng | Mở Đề tài của tôi | `thanh.nt` | Nút Đề xuất mờ, báo hết thời gian | Đạt |
| TC-S3-13 | Chặn trang CNBM | — | Mở `topic-review.html`, `assign.html` | `thanh.nt` | Báo "Bạn không có quyền xem trang này" | Đạt |
| TC-S3-14 | Đề tài nhập sai | — | Sửa đề tài, tên và mô tả quá ngắn | `abc`, `ngắn quá` | Báo lỗi ở tên và mô tả | Đạt |
| TC-S3-15 | Sửa và gửi lại | Đề tài Cần chỉnh sửa | Sửa mô tả, Lưu và gửi lại | `oanh.nt` | Đề tài thành Chờ duyệt | Đạt |
| TC-S3-16 | CNBM thấy đề tài gửi lại | — | Mở Duyệt đề tài | `duc.tv` | Nhãn "Gửi lại sau chỉnh sửa" | Đạt |
| TC-S3-17 | Từ chối thiếu lý do | — | Từ chối, để trống lý do | — | Báo "Nhập lý do…" | Đạt |
| TC-S3-18 | Duyệt đề tài | — | Duyệt đề tài sốt rét | — | Báo "Đã duyệt đề tài" | Đạt |
| TC-S3-19 | SV thấy đề tài mới | Đã làm TC-18 | Mở Danh sách đề tài | `quan.lm234906` | 21 đề tài, không có đề tài chưa duyệt | Đạt |
| TC-S3-20 | GV thấy yêu cầu sửa | CNBM yêu cầu sửa | Mở Đề tài của tôi | `trung.tt` | "Cần chỉnh sửa" kèm lý do | Đạt |
| TC-S3-21 | Thông báo được duyệt | Đã làm TC-18 | Mở Tổng quan | `oanh.nt` | Có "Đề tài được duyệt" | Đạt |
| TC-S3-22 | CNBM chỉ thấy khoa mình | — | Mở Duyệt đề tài | `ngoc.tn` | Chỉ có đề tài khoa KTMT | Đạt |

## 3. Xét nguyện vọng

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S3-23 | NV2 chờ NV1 | — | Mở Duyệt đăng ký | `thanh.nt` | Nút Nhận của Tâm (NV2) mờ | Đạt |
| TC-S3-24 | Từ chối thiếu lý do | — | Từ chối, để trống lý do | — | Báo "Nhập lý do để sinh viên biết" | Đạt |
| TC-S3-25 | SV thấy NV2 đang chờ | — | Mở Đăng ký nguyện vọng | `tam.lt234297` | "Được xét sau khi NV1 có kết quả" | Đạt |
| TC-S3-26 | NV1 bị từ chối, NV2 được xét | — | GV NV1 từ chối; GV NV2 Nhận | `oanh.nt`, `thanh.nt` | Nhận được Tâm | Đạt |
| TC-S3-27 | SV thấy kết quả | Đã làm TC-26 | Mở Đăng ký nguyện vọng | `tam.lt234297` | Đã được nhận, thấy lý do từ chối NV1 | Đạt |
| TC-S3-28 | Nhận vào đề tài 1 chỗ | — | Nhận 1 SV vào đề tài MODIS | `ngoc.tn` (Giảng viên) | NV còn lại tự bị từ chối "đã đủ" | Đạt |
| TC-S3-29 | SV bị từ chối vì đủ | Đã làm TC-28 | Mở Đăng ký nguyện vọng | `nam.lh224388` | NV2 Bị từ chối, NV1 vẫn chờ | Đạt |

## 4. Phân công đề tài

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S3-30 | Phân công khi đang đăng ký | Mốc đăng ký đang mở | Mở Phân công đề tài | `ngoc.tn` | Nút Phân công mờ | Đạt |
| TC-S3-31 | Lọc chương trình | — | Bộ lọc → Chương trình | IT-EP | Chỉ còn SV lớp IT-EP | Đạt |
| TC-S3-32 | Giáo vụ chỉ xem | — | Mở Phân công đề tài | `ha.nguyen` | Không có nút Phân công | Đạt |
| TC-S3-33 | Hết mốc đăng ký | — | Giáo vụ dời mốc đăng ký về quá khứ | 06/12 00:00–00:30 | SV không gửi / huỷ NV được nữa | Đạt |
| TC-S3-34 | Cảnh báo NV đang chờ | Hết mốc đăng ký | Phân công SV còn NV chờ | — | Cảnh báo NV sẽ tự huỷ | Đạt |
| TC-S3-35 | Phân công thiếu đề tài | — | Bấm Phân công, không chọn đề tài | — | Báo "Chọn đề tài"; chỉ có đề tài KTMT | Đạt |
| TC-S3-36 | Phân công thành công | — | Chọn đề tài, Phân công | Thảo → Giấu tin | SV biến khỏi danh sách | Đạt |
| TC-S3-37 | Hai CNBM chọn trùng | Trang mở từ trước | Phân công lại SV vừa được phân công | `duc.tv` | Bị chặn, báo người đã phân công | Đạt |
| TC-S3-38 | Kết quả phân công | Đã làm TC-36 | Mở Đăng ký nguyện vọng; Tổng quan | `thao.dp225036`, `lan.nth` | SV thấy đề tài; GV có thông báo | Đạt |

## 5. Tổng quan

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S3-39 | Tổng quan dữ liệu thật | — | Mở Tổng quan | `duc.tv`, `thanh.nt`, `tam.lt234297` | Đúng số liệu theo vai trò | Đạt |

---

## 6. Kịch bản đầu cuối

| Mã | Kịch bản | Các bước | Kết quả |
|---|---|---|---|
| KB-S3-01 | Gửi nguyện vọng | SV tìm, chọn 2 NV → sắp xếp → ghi chú, gửi → GV thấy | Đạt |
| KB-S3-02 | Đề tài 1 chỗ | GV nhận 1 SV → NV còn lại tự bị từ chối → SV thấy kết quả | Đạt |
| KB-S3-03 | Sửa đề tài | GV sửa, gửi lại → CNBM duyệt → SV thấy đề tài → GV nhận thông báo | Đạt |
| KB-S3-04 | NV2 chờ NV1 | GV NV1 từ chối → GV NV2 nhận được → SV thấy kết quả | Đạt |
| KB-S3-05 | Phân công | Hết mốc đăng ký → CNBM phân công → CNBM khác chọn trùng bị chặn → SV, GV thấy kết quả | Đạt |
