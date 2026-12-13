# Test case Sprint 4

**Phạm vi:** nhóm đồ án, mốc tiến độ, task, báo cáo tiến độ, lịch họp, thông báo, Tổng quan.
**Nhánh:** `feature/sprint-4`
**Kết quả chi tiết và ảnh:** [ket-qua-kiem-thu.md](ket-qua-kiem-thu.md) · **Lỗi:** [bao-cao-loi.md](bao-cao-loi.md)

Mật khẩu chung: `Password@123`. Chạy `docker compose down -v` rồi `docker compose up -d --build` trước khi test (lịch họp mẫu tính theo ngày tạo DB).

| Tài khoản | Vai trò | Ghi chú |
|---|---|---|
| `thanh.nt@demo.edu.vn` | GVHD nhóm 1 | |
| `vui.lb@demo.edu.vn` | GVHD nhóm 2 | |
| `lan.nth@demo.edu.vn` | GVHD nhóm 4 | Nhóm chưa có mốc |
| `duc.tv@demo.edu.vn` | CNBM KHMT | |
| `ha.nguyen@demo.edu.vn` | Giáo vụ | |
| `duc.nm224012`, `trang.tt224157` | Sinh viên nhóm 1 | Chưa đặt lịch |
| `manh.nd224810` | Sinh viên nhóm 2 | Có lịch họp còn vài giờ |
| `uyen.mp235218` | Sinh viên nhóm 4 | |
| `quan.lm234906` | Sinh viên | Chưa có nhóm |

**Tổng kết:** 58/58 test case Đạt · 5/5 kịch bản Đạt · 1 lỗi nhỏ ([BUG-S4-01](bao-cao-loi.md), đã sửa và test lại Đạt ngày 13/12/2026).

---

## 1. Nhóm đồ án, quyền xem

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S4-01 | GV xem nhóm | — | Mở Mốc & task | `thanh.nt` | Chỉ thấy nhóm mình hướng dẫn; có Thêm mốc, Giao task | Đạt |
| TC-S4-02 | SV xem nhóm | — | Mở Mốc & task | `duc.nm224012` | Vào thẳng nhóm mình; chỉ đổi được trạng thái task | Đạt |
| TC-S4-03 | SV chưa có nhóm | — | Mở Mốc & task | `quan.lm234906` | Báo "Bạn chưa có nhóm đồ án", có link xem nguyện vọng | Đạt |
| TC-S4-04 | Giáo vụ xem | — | Mở Mốc & task | `ha.nguyen` | Thấy 3 nhóm của đợt; ghi "chỉ xem", không có nút sửa | Đạt |
| TC-S4-05 | CNBM xem | Chọn vai trò CNBM | Mở Mốc & task | `duc.tv` | Chỉ thấy nhóm có đề tài khoa KHMT; chỉ xem | Đạt |
| TC-S4-06 | SV xem nhóm khác | — | Mở `progress.html#p=1`; gọi `GET /api/projects/1` | `manh.nd224810` (nhóm 2) | Không hiện dữ liệu nhóm 1; API trả 403 | Đạt |

## 2. Mốc tiến độ

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S4-07 | Thêm một mốc | `lan.nth` | Thêm mốc → Một mốc → Lưu | `Tuần 1: Tìm hiểu thuật toán mã hoá ảnh`, theo tuần, hạn +7 ngày | Báo "Đã thêm mốc", mốc hiện trong danh sách | Đạt |
| TC-S4-08 | Mốc nhập sai | `lan.nth` | Để trống rồi bấm Lưu; nhập tiêu đề 2 ký tự | Trống; `ab` | Báo "Tiêu đề cần ít nhất 3 ký tự", "Chọn hạn của mốc"; không tạo | Đạt |
| TC-S4-09 | Tạo nhiều mốc | `lan.nth` | Thêm mốc → Nhiều mốc theo tuần | Mỗi tuần, đánh số từ 2, 3 mốc | Xem trước 3 mốc; tạo Tuần 2, 3, 4 cách nhau 1 tuần | Đạt |
| TC-S4-10 | Sửa mốc | `lan.nth` | ⋯ → Sửa mốc | `Tuần 4: Cài đặt mã hoá và giải mã ảnh` | Báo "Đã lưu mốc", tiêu đề đổi | Đạt |
| TC-S4-14 | Xoá mốc có task | Mốc Tuần 3 có 1 task | ⋯ → Xoá mốc → Xoá mốc | — | Hỏi "xoá cùng 1 task"; mốc và task bị xoá | Đạt |
| TC-S4-15 | Xoá mốc có báo cáo | `thanh.nt` | ⋯ ở mốc Tuần 6 → Xoá mốc | — | Báo "Mốc tiến độ đã có báo cáo nộp, không thể xóa"; mốc còn | Đạt |

## 3. Task

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S4-11 | Giao task cho 1 SV | `lan.nth` | Giao task | `Cài đặt mã hoá AES cho ảnh xám`, mốc Tuần 1, Mai Phương Uyên, ưu tiên cao | Báo "Đã giao task"; task hiện trong mốc | Đạt |
| TC-S4-12 | Giao task cả nhóm | `lan.nth` | Giao task, không chọn người nhận | `Viết báo cáo tuần 1` | Task ghi "Cả nhóm" | Đạt |
| TC-S4-13 | Task nhập sai | `lan.nth` | Để trống tiêu đề, hạn; gọi API giao cho SV ngoài nhóm | `thanh.nt` giao cho `manh.nd224810` | Báo "Tiêu đề cần ít nhất 3 ký tự", "Chọn hạn hoàn thành"; API trả 400 "không thuộc nhóm" | Đạt |
| TC-S4-16 | Task quá hạn | `vui.lb` | Tích "Chỉ task quá hạn" | — | Còn task "Tiền xử lý gói tin PCAP", nhãn Quá hạn | Đạt |
| TC-S4-17 | Lọc không có kết quả | `vui.lb` | Lọc trạng thái Xong; bấm Bỏ lọc | — | Báo "Không có task nào khớp bộ lọc"; bỏ lọc hiện lại 2 task | Đạt |
| TC-S4-18 | SV đổi trạng thái | `duc.nm224012` | Đổi task "Viết chương 4": Đang làm → Xong | — | Hỏi xác nhận; task ghi "Xong lúc …", không đổi lại được | Đạt |
| TC-S4-19 | SV sửa task | `duc.nm224012` | Tìm nút sửa; gọi `PUT /api/tasks/{id}` | Tiêu đề mới | Không có nút sửa/xoá; API trả 403 | Đạt |
| TC-S4-20 | GV mở lại task | `thanh.nt` | Đổi task đã xong về Đang làm | — | Task về Đang làm | Đạt |
| TC-S4-46 | SV đổi task của bạn cùng nhóm | GV giao task cho Trang | Đức xem task; gọi `PATCH /api/tasks/{id}/status` | `duc.nm224012` | Không có ô đổi trạng thái; API trả 403 "được giao cho thành viên khác" | Đạt |
| TC-S4-47 | SV lùi trạng thái | `duc.nm224012` | Đổi task Đang làm → Chưa làm | — | Task về Chưa làm | Đạt |
| TC-S4-48 | GV sửa task | `thanh.nt` | Bấm sửa task "Chuẩn bị slide bảo vệ" | Tiêu đề mới, ưu tiên cao, hạn mới | Báo "Đã lưu task"; task đổi đủ 3 thông tin | Đạt |
| TC-S4-49 | GV xoá task | `thanh.nt` | Bấm xoá task → Xoá task | — | Hỏi xác nhận; báo "Đã xoá task"; task biến mất | Đạt |

## 4. Báo cáo tiến độ

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S4-21 | Báo cáo nhập sai | `duc.nm224012` | Nộp báo cáo mốc tháng 12, không tiêu đề, không đính kèm | — | Báo "Tiêu đề cần ít nhất 3 ký tự", "Cần ít nhất 1 file hoặc link" | Đạt |
| TC-S4-22 | File sai loại / quá lớn | `duc.nm224012` | Chọn file; gọi API với file đuôi .pdf nhưng nội dung PNG | `anh_chup.png`; PDF 25 MB | Báo "không phải PDF hoặc DOCX", "lớn hơn 20 MB"; API trả 422 | Đạt |
| TC-S4-23 | Nộp báo cáo | `duc.nm224012` | Nộp báo cáo mốc tháng 12 | Tiêu đề, nội dung, file PDF, link GitHub | Báo đã nộp; Lần 1 "Chờ duyệt" có file và link | Đạt |
| TC-S4-24 | Nộp thêm khi chờ duyệt | Vừa nộp TC-23 | Xem nút Nộp lại | — | Nút mờ "Đang chờ giảng viên duyệt…" | Đạt |
| TC-S4-25 | Nộp lại báo cáo đã duyệt | — | Xem mục Báo cáo cuối kỳ | `duc.nm224012` | Nút mờ "Báo cáo đã được duyệt" | Đạt |
| TC-S4-26 | Báo cáo cuối kỳ chưa mở | — | Xem mục Báo cáo cuối kỳ | `manh.nd224810` | Nút mờ "Mở nộp từ 28/12/2026 00:00" | Đạt |
| TC-S4-27 | GV yêu cầu sửa | `vui.lb` | Duyệt báo cáo → Yêu cầu sửa, để trống; rồi nhập nhận xét | `Bổ sung bảng thống kê số mẫu…` | Báo "Nhập nhận xét để nhóm biết cần sửa gì"; sau đó báo cáo "Cần sửa" | Đạt |
| TC-S4-28 | SV nộp lại | `manh.nd224810` | Xem nhận xét, Nộp lại | Tiêu đề v2, link mới | Hiện Lần 2, "2 phiên bản", nhãn Nộp muộn | Đạt |
| TC-S4-29 | GV duyệt, xem lịch sử | `vui.lb` | Duyệt Lần 2; mở "Xem 1 phiên bản trước" | `Đạt yêu cầu` | "Đã duyệt"; thấy Lần 1 Cần sửa kèm nhận xét | Đạt |
| TC-S4-30 | Tải file đính kèm | `thanh.nt` | Bấm file; SV nhóm khác gọi API tải | `bao_cao_tuan6.pdf` | GVHD tải được file 803 B; SV nhóm khác bị 403 | Đạt |
| TC-S4-31 | GV thấy báo cáo mới | Sau TC-23 | Mở Báo cáo tiến độ | `thanh.nt` | Có báo cáo tháng 12 và nút Duyệt báo cáo | Đạt |
| TC-S4-55 | Nhiều đính kèm, file DOCX | `manh.nd224810` | Nộp mốc Tuần 11: chọn DOCX + PDF + link, bỏ file PDF rồi nộp | `bao_cao_tuan11.docx` | Báo đã nộp; báo cáo có file DOCX và link, không có PDF đã bỏ | Đạt |

## 5. Lịch họp

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S4-32 | GV mở khung giờ | `thanh.nt` | Mở khung giờ online | +4 ngày, 09:00–10:15, link Meet | Chia 2 slot 30 phút, bỏ 15 phút lẻ; báo "Đã mở 2 slot" | Đạt |
| TC-S4-33 | Khung giờ nhập sai | `thanh.nt` | Online bỏ trống link; Trực tiếp không chọn phòng | — | Báo "Nhập link bắt đầu bằng http(s)://", "Chọn phòng họp" | Đạt |
| TC-S4-34 | Mở trùng giờ | Đã có slot 09:00 | Mở lại 09:00–09:30 cùng ngày | — | Báo "Không có slot nào tạo được: … đã có slot"; không tạo trùng | Đạt |
| TC-S4-35 | Hai SV cùng đặt 1 slot | Nhóm 1 chưa có lịch | Đức và Trang cùng bấm Đặt slot 14:30 | `duc.nm224012`, `trang.tt224157` | Một người đặt được; người kia báo "Slot vừa có nhóm khác đặt…" | Đạt |
| TC-S4-36 | Đặt khi nhóm đã có lịch | Sau TC-35 | Trang chọn slot khác | — | Không có nút Đặt; "Nhóm đã có lịch họp sắp diễn ra" | Đạt |
| TC-S4-37 | SV xem lịch | Sau TC-35 | Mở Lịch họp | `duc.nm224012` | Chỉ thấy slot của GVHD; lịch đặt hiện ở "Lịch họp sắp tới của nhóm" | Đạt |
| TC-S4-38 | GV xem lịch | Sau TC-35 | Mở Lịch họp tuần sau | `thanh.nt` | Slot đã đặt ghi tên đề tài của nhóm | Đạt |
| TC-S4-39 | SV huỷ lịch (> 24 giờ) | Sau TC-35 | Huỷ lịch → Huỷ lịch | `duc.nm224012` | Báo "Đã huỷ lịch họp"; slot trở lại Trống | Đạt |
| TC-S4-40 | SV huỷ lịch (< 24 giờ) | Lịch còn vài giờ | Xem nút Huỷ lịch; gọi API huỷ | `manh.nd224810` | Nút mờ "Còn dưới 24 giờ…"; API trả 409 | Đạt |
| TC-S4-41 | Nhóm 2 đặt thêm lịch | Đã có 1 lịch sắp tới | Chọn slot trống khác | `manh.nd224810` | Không có nút Đặt; "Nhóm đã có lịch họp sắp diễn ra" | Đạt |
| TC-S4-42 | GV huỷ, xoá slot | Nhóm 1 đặt slot 15:00 | GV huỷ slot đã đặt; xoá slot trống 09:30 | `thanh.nt` | Slot đã đặt thành "Đã huỷ"; slot trống bị xoá | Đạt |
| TC-S4-52 | Mở khung giờ trực tiếp | `thanh.nt` | Mở khung giờ, chọn Trực tiếp | +5 ngày, 14:00–15:00, phòng D9-301 | Tạo 2 slot ghi D9-301 | Đạt |
| TC-S4-53 | Mở slot giờ đã qua | `thanh.nt` | Chọn giờ đã qua hôm nay; gọi API mở slot hôm qua | 07:00–08:00 hôm nay | Ô ngày không cho chọn ngày cũ; xem trước ghi "đã qua", 0 slot; API trả 400 | Đạt |
| TC-S4-54 | GV sửa slot đã có nhóm đặt | Nhóm 2 đã đặt | Gọi `PUT /api/meeting-slots/{id}` đổi link (giao diện chưa có nút sửa) | `vui.lb` | API trả 200; SV nhóm 2 có thông báo "Lịch họp hướng dẫn đã thay đổi" | Đạt |

## 6. Thông báo, Tổng quan

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S4-43 | Chuông thông báo | Sau TC-11, 12 | Bấm chuông → bấm thông báo task → Đánh dấu tất cả đã đọc | `uyen.mp235218` | Có số chưa đọc; mở đúng trang Mốc & task; số chưa đọc biến mất | Đạt |
| TC-S4-50 | Thông báo cho GV | `duc.nm224012` nộp báo cáo, đặt lịch | Mở chuông của `thanh.nt`, `trang.tt224157` | — | GV có thông báo nộp báo cáo, đặt lịch; bạn cùng nhóm có "Nhóm đã đặt lịch" | Đạt |
| TC-S4-51 | Thông báo cho nhóm | GV yêu cầu sửa báo cáo, huỷ lịch | Mở chuông của Đức, Trang | — | Cả 2 có "Báo cáo cần chỉnh sửa", "Giảng viên đã hủy lịch họp" | Đạt |
| TC-S4-44 | Tổng quan SV | — | Mở Tổng quan | `duc.nm224012` | Có Task sắp đến hạn, Lịch họp sắp tới, Báo cáo cần sửa | Đạt |
| TC-S4-45 | Tổng quan GV | Sau TC-23 | Mở Tổng quan | `vui.lb`, `thanh.nt` | Nhóm có task quá hạn, lịch họp sắp tới; báo cáo chờ duyệt | Đạt |

## 7. Trạng thái đồ án

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S4-56 | Đồ án đã bảo vệ | Đồ án kỳ cũ `DEFENDED` | Gọi API thêm mốc, thêm task | `thanh.nt` | API trả 400 "Đồ án đã kết thúc hoặc đã hủy, không thể chỉnh sửa" | Đạt |
| TC-S4-57 | Chưa đủ điều kiện bảo vệ | Nhóm 2 chưa có báo cáo cuối kỳ được duyệt | Gọi `PATCH /api/projects/2/status` | `vui.lb`; `thanh.nt` | GVHD bị 400 "cần có báo cáo cuối kỳ được duyệt"; GV khác bị 403 | Đạt |
| TC-S4-58 | Nộp cuối kỳ, đủ điều kiện bảo vệ | Giáo vụ dời mốc "Nộp báo cáo cuối kỳ" về hôm nay | SV nộp cuối kỳ → GV duyệt → chuyển Đủ điều kiện bảo vệ | `manh.nd224810`, `vui.lb` | Nộp được; nhóm 2 thành "Đủ điều kiện bảo vệ" | Đạt |

---

## 8. Kịch bản đầu cuối

| Mã | Kịch bản | Các bước | Kết quả |
|---|---|---|---|
| KB-S4-01 | Lập kế hoạch | GV tạo mốc, tạo nhiều mốc → giao task → SV nhận thông báo, mở đúng trang | Đạt |
| KB-S4-02 | Làm task | SV chuyển task Đang làm → Xong → GV mở lại | Đạt |
| KB-S4-03 | Nộp và duyệt báo cáo | SV nộp → GV yêu cầu sửa → SV nộp lại (Lần 2, nộp muộn) → GV duyệt | Đạt |
| KB-S4-04 | Đặt lịch họp | GV mở khung giờ → 2 SV cùng đặt, 1 người được → GV thấy nhóm → SV huỷ → GV huỷ slot đã đặt | Đạt |
| KB-S4-05 | Quyền xem | SV nhóm khác bị chặn → Giáo vụ, CNBM chỉ xem → SV chưa có nhóm thấy hướng dẫn | Đạt |
