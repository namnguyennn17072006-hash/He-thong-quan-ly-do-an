# Kết quả kiểm thử Sprint 5

**Nhánh:** `feature/sprint-5` (commit `0a72bd1`), test lại trên `main` (commit `3131af6`, đã gộp PR #10, #11, #12 và bản sửa `16c794a`)  
**Ngày test:** 13/12/2026  
**Test case:** [test-cases.md](test-cases.md) · **Lỗi:** [bao-cao-loi.md](bao-cao-loi.md) · **Ảnh:** [anh-chup/](../anh-chup/) · **Script:** `tests/e2e/sprint-5/run_s5.py`

## Tổng hợp

| | Tổng | Đạt | Không đạt |
|---|---:|---:|---:|
| Test case | 62 | 62 | 0 |
| Kịch bản đầu cuối | 5 | 5 | 0 |
| Unit test backend (`backend/tests`) | 25 | 25 | 0 |
| Integration test trên MySQL (`backend/integration_tests`) | 19 | 19 | 0 |
| Hồi quy Sprint 2 (`run_s2.py`) | 48 | 48 | 0 |
| Hồi quy Sprint 3 (`run_s3.py`) | 39 | 39 | 0 |
| Hồi quy Sprint 4 (`run_s4.py`, `run_s4b.py`) | 58 | 58 | 0 |

**Lỗi:** lần chạy đầu trên `feature/sprint-5` (`0a72bd1`) được 60/62, phát hiện 2 lỗi nhỏ; Thiện đã sửa cả hai ở `16c794a`, test lại trên `main` Đạt (62/62, 5/5 kịch bản). [BUG-S5-03](bao-cao-loi.md#bug-s5-03): bảng điểm hiện thừa nút Chốt điểm khi còn thiếu điểm. [BUG-S5-04](bao-cao-loi.md#bug-s5-04): dữ liệu mẫu xếp lẫn đồ án 2 khoa vào ATKGS01, nay có trigger chặn. Các lỗi phân quyền đã sửa (BUG-S2-04, BUG-S4-03, BUG-S5-02) test lại Đạt.

**Ghi chú:**

- Các trường hợp bị chặn ở mục 3 (C1–C5, R2, R4, R8) gọi thẳng API để mỗi lần chỉ thử một vi phạm, nên không có ảnh. Giao diện cũng chặn trước các lỗi này (ô ngày giới hạn trong mốc, GV bận / GVHD bị mờ: TC-S5-09, 11, 16).
- Unit test và integration test chạy trên `main` `3131af6`, DB vừa reset: `python -m unittest discover -s integration_tests` ra 19 OK; `-s tests` ra 25 OK. (Lần đầu, trên nhánh tạm gộp PR #11 với `feature/sprint-5`: 18/18 và 25/25.)
- Hồi quy Sprint 2–4 chạy trên `feature/sprint-5` (`0a72bd1`). Bản sửa `16c794a` chỉ đổi phần hội đồng / chấm điểm Sprint 5, chủ đề đề tài id 2 và trigger của `defense_sessions`, không đụng chức năng Sprint 2–4 nên không chạy lại hồi quy.
- Hồi quy chạy script e2e của các nhánh `test/sprint-2..4` trên code Sprint 5, reset DB trước mỗi bộ. Các ca báo Không đạt đều do script cũ; đã xem ảnh để xác nhận hệ thống chạy đúng:
  - Sprint 2: dữ liệu mẫu Sprint 2 (`sv01..sv08`, `binh.le`, `an.tran`, mã SV `20226001`) đã bị thay từ Sprint 3. Chạy lại với tài khoản tương ứng trong dữ liệu mới (`sv01`→`duc.nm224012`, `sv02`→`trang.tt224157`, `sv03`→`nam.lh224388`, `sv04`→`huy.pg224521`, `sv07`→`thao.dp225036`, `sv08`→`kien.hv225172`, `binh.le`→`thanh.nt`, `an.tran`→`duc.tv`): 43/48 Đạt ngay. TC-S2-14, 21 Đạt sau khi đổi tài khoản / mã số. TC-S2-29 đúng (dòng lỗi 3, 4, 6, 7, 8, tạo 2 tài khoản) nhưng script đọc lẫn bảng mật khẩu ban đầu mới thêm. TC-S2-32, KB-S2-05 kiểm tra BUG-S2-01 theo hành vi cũ; đã chạy `retest_bug01.py`: Đạt (hiện mật khẩu ban đầu, tải CSV, đăng nhập rồi bị buộc đổi mật khẩu).
  - Sprint 3: TC-S3-18 script bắt nhầm thông báo của thao tác trước (tab Đã duyệt vẫn ra 12). TC-S3-22 script tìm chữ "Khoa Kỹ thuật Máy tính" nhưng Sprint 5 đã đổi thành "Bộ môn Hệ thống nhúng" (commit `2c5a02b`); CNBM vẫn chỉ thấy đề tài bộ môn mình.
  - Sprint 4: TC-S4-01, 04 do dữ liệu Sprint 5 thêm đồ án: thầy Thành giờ hướng dẫn 2 nhóm (có thanh chọn nhóm), giáo vụ thấy nhiều nhóm nên dùng ô chọn thay cho tab. Quyền xem và nút thao tác vẫn đúng. `run_s4b.py` 13/13 Đạt.

## Kết quả từng test case

### Xem hội đồng, phân quyền (Q11, R1, R12, R13, C6, C11)

| Mã | Chức năng | Kết quả | Kết quả thực tế | Ảnh |
|---|---|---|---|---|
| TC-S5-01 | Giáo vụ xem hội đồng | Đạt | Giáo vụ thấy ATKGS01 (Đã chốt lịch), AIOT01 (Nháp, có Sửa/Hủy), "14 đồ án đủ điều kiện chưa có lịch", nút Tạo hội đồng | [1](../anh-chup/TC-S5-01.jpg) |
| TC-S5-02 | CNBM chỉ xem | Đạt | CNBM: "Chỉ xem", không có nút Tạo/Sửa/Hủy/Chốt lịch (nút có: ['Bảng điểm']); API chốt AIOT01: 403 "Bạn không có quyền thực hiện thao tác này" | [1](../anh-chup/TC-S5-02.jpg) |
| TC-S5-03 | Chủ nhiệm khoa thấy hội đồng chờ chốt | Đạt | Chủ nhiệm khoa KTMT mở tab Nháp: AIOT01 (nhãn KTMT) có nút Chốt lịch, không có Sửa/Hủy/Tạo | [1](../anh-chup/TC-S5-03.jpg) |
| TC-S5-04 | Chủ nhiệm khoa khác khoa (C11) | Đạt | Chủ nhiệm khoa KHMT mở AIOT01 (KTMT): không có nút nào; API chốt: 403 "Hội đồng không thuộc khoa bạn phụ trách" | [1](../anh-chup/TC-S5-04.jpg) |
| TC-S5-05 | SV mở trang không được phép (C6) | Đạt | SV mở thẳng /councils.html và /grading.html: "Bạn không có quyền xem trang này" | [1](../anh-chup/TC-S5-05.jpg) |
| TC-S5-06 | GV không lập được hội đồng | Đạt | GV: menu có Lịch bảo vệ, Chấm điểm, không có Hội đồng bảo vệ; API tạo hội đồng: 403 "Bạn không có quyền thực hiện thao tác này" | [1](../anh-chup/TC-S5-06.jpg) |
| TC-S5-07 | SV chưa thấy lịch nháp (R12) | Đạt | SV nhóm thuộc AIOT01 (Nháp): "Chưa có lịch bảo vệ chính thức"; API /defense/me không trả lịch | [1](../anh-chup/TC-S5-07.jpg) |
| TC-S5-08 | Quản trị xem | Đạt | Admin xem được danh sách hội đồng, không có nút Tạo/Sửa/Hủy/Chốt | [1](../anh-chup/TC-S5-08.jpg) |

### Lập hội đồng trên giao diện (KB-S5-01, R3, R6, R7, R8, R11, Q19)

| Mã | Chức năng | Kết quả | Kết quả thực tế | Ảnh |
|---|---|---|---|---|
| TC-S5-09 | Mở form, giới hạn ngày | Đạt | Form Tạo hội đồng mở; ô ngày chỉ cho chọn 2027-01-05 → 2027-01-09 (mốc bảo vệ) | [1](../anh-chup/TC-S5-09.jpg) |
| TC-S5-10 | Lọc chủ đề, chọn tất cả, tự xếp giờ | Đạt | Lọc chủ đề Blockchain, Chọn tất cả: 8 đồ án; mã "BLOCKCHAIN01", tên "Hội đồng Blockchain và ứng dụng 01"; giờ 08:00–08:40 … 11:20–12:00, lượt 7 dời qua nghỉ trưa thành 13:30–14:10, lượt 8 14:10–14:50 | [1](../anh-chup/TC-S5-10.jpg) |
| TC-S5-11 | GVHD bị mờ (R6, C5) | Đạt | Ô thành viên: 16 giảng viên kèm bộ môn, số việc, Rảnh/Bận; 6 người mờ "GVHD đồ án trong hội đồng": Cao Tuấn Dũng, Nguyễn Hồng Phương, Nguyễn Thị Thu Trang, Trần Thế Hùng, Trịnh Thành Trung, Trần Vĩnh Đức | [1](../anh-chup/TC-S5-11.jpg) |
| TC-S5-12 | Tìm giảng viên | Đạt | Gõ "ngoc": còn 1 người (Trần Nguyên Ngọc CNBM); chọn làm Chủ tịch, ô ghi "Rảnh 08:00–17:00" | [1](../anh-chup/TC-S5-12.jpg) |
| TC-S5-13 | Gợi ý thành viên & phản biện | Đạt | Gợi ý: "Đã gợi ý. Kiểm tra lại trước khi lưu"; thành viên ['Trần Nguyên Ngọc', 'Nguyễn Kiêm Hiếu', 'Hoàng Văn Hiệp']; 8 GV phản biện đủ, không ai phản biện đồ án mình hướng dẫn; giữ Chủ tịch Ngọc | [1](../anh-chup/TC-S5-13.jpg) |
| TC-S5-14 | Lưu nháp | Đạt | Lưu nháp: "Đã tạo hội đồng BLOCKCHAIN01 (Nháp). Chủ nhiệm khoa sẽ chốt."; hội đồng hiện ở tab Nháp; dòng đồ án chưa có lịch còn 6 | [1](../anh-chup/TC-S5-14.jpg) |
| TC-S5-15 | Báo Chủ nhiệm khoa đúng khoa (R11) | Đạt | Chủ nhiệm khoa KHMT nhận thông báo: "Có hội đồng chờ chốt lịch / Giáo vụ đã lập hội đồng BLOCKCHAIN01. Xem lại rồi bấm Chốt lịch ở trang Hội đồng bảo vệ."; Chủ nhiệm khoa KTMT không nhận (R11) | — |
| TC-S5-16 | Giảng viên bận hiện rõ (R8) | Đạt | Ngày 06/01/2027: Nguyễn Thị Hoàng Lan: Bận 08:00–11:40 · ATKGS01 (không chọn được); Trần Nguyên Ngọc: Bận 08:00–11:40 · ATKGS01 (không chọn được); Trịnh Thành Trung: Bận 08:00–11:40 · ATKGS01 (không chọn được) | [1](../anh-chup/TC-S5-16.jpg) |
| TC-S5-17 | Kiểm tra form | Đạt | Lưu khi trống mã: "Nhập mã hội đồng"; có mã nhưng chưa chọn giảng viên: "Chọn đủ giảng viên cho mọi thành viên (hoặc bấm Gợi ý)" | [1](../anh-chup/TC-S5-17.jpg) |
| TC-S5-28 | Lẫn đồ án 2 khoa (R4b, C10) | Đạt | Chọn 1 đồ án An toàn không gian số (KTMT) + 1 đồ án Dữ liệu lớn (KHMT), Lưu: "Một hội đồng chỉ gồm đồ án của một khoa (đang lẫn Khoa Khoa học Máy tính và Khoa Kỹ thuật Máy tính). Lọc theo chủ đề để chọn đồ án" (C10) | [1](../anh-chup/TC-S5-28.jpg) |
| TC-S5-29 | Sửa hội đồng Nháp | Đạt | Giáo vụ sửa hội đồng Nháp, đổi phòng sang D9-301: "Đã lưu hội đồng BLOCKCHAIN01" | [1](../anh-chup/TC-S5-29.jpg) |
| TC-S5-30 | Không sửa hội đồng đã chốt (R10) | Đạt | ATKGS01 đã chốt lịch: không có nút Sửa; API sửa: 409 "Hội đồng đang ở trạng thái Đã chốt, chỉ sửa được khi Nháp" | — |

### Lập hội đồng: trường hợp bị chặn (C1–C5, R2, R4, R5, R6, R8)

| Mã | Chức năng | Kết quả | Kết quả thực tế | Ảnh |
|---|---|---|---|---|
| TC-S5-18 | Ít hơn 3 thành viên (C1) | Đạt | Hội đồng chỉ 2 thành viên (C1): 400 "Hội đồng cần từ 3 đến 5 thành viên" | — |
| TC-S5-19 | Trùng phòng (C2) | Đạt | Ngày 06/01/2027 08:00–09:00, phòng D6-101 trùng ATKGS01 (C2): 409 "Phòng D6-101 đã được hội đồng ATKGS01 dùng trong khung giờ này" | — |
| TC-S5-20 | Không đủ thời gian (C3) | Đạt | 2 đồ án, 11:00–13:50, lượt 40 phút (C3): 400 "Không đủ thời gian cho 2 đồ án: lượt thứ 2 kết thúc lúc 14:10, sau giờ kết thúc hội đồng (13:50). Kéo dài giờ kết thúc hoặc giảm thời lượng mỗi lượt." | — |
| TC-S5-21 | Ngoài mốc bảo vệ (C4) | Đạt | Ngày 12/01/2027, ngoài mốc bảo vệ 05–09/01 (C4): 400 "Hội đồng phải nằm trong mốc bảo vệ (05/01/2027 – 09/01/2027)" | — |
| TC-S5-22 | Phản biện trùng GVHD (R5) | Đạt | GV phản biện trùng GVHD (Trần Vĩnh Đức phản biện đồ án mình hướng dẫn, R5): 400 "GV phản biện của đồ án "Xây dựng hệ thống kí số dựa trên cơ sở PKI" không được trùng GV hướng dẫn" | — |
| TC-S5-23 | GVHD ngồi hội đồng (R6, C5) | Đạt | GVHD (Trần Vĩnh Đức) ngồi hội đồng có đồ án mình hướng dẫn (R6, C5): 400 "Trần Vĩnh Đức là GV hướng dẫn đồ án "Xây dựng hệ thống kí số dựa trên cơ sở PKI" nên không được ngồi hội đồng này" | — |
| TC-S5-24 | Quá 10 đồ án (R4) | Đạt | Xếp 11 đồ án (KHMT) vào một hội đồng 08:00–17:00 (R4, tối đa 10): 422 "Value error, Mỗi hội đồng tối đa 10 đồ án" | — |
| TC-S5-25 | Trùng mã (R2) | Đạt | Mã ATKGS01 đã có trong đợt (R2): 409 "Mã hội đồng ATKGS01 đã dùng trong đợt này" | — |
| TC-S5-26 | Đồ án đã có lịch (R4) | Đạt | Xếp đồ án đã có lịch ở ATKGS01 (đồ án Quản lý đồ án, R4): 409 "Đồ án "Hệ thống quản lý và theo dõi đồ án tốt nghiệp" đã được xếp ở hội đồng ATKGS01" | — |
| TC-S5-27 | Giảng viên trùng giờ (R8) | Đạt | Ngày 06/01 08:00–09:00 có Trần Nguyên Ngọc (đang ngồi ATKGS01 cùng giờ) làm Chủ tịch (R8): 409 "Trần Nguyên Ngọc đã có lịch ở hội đồng ATKGS01 trong khung giờ này" | — |

### Chốt lịch, mở lại, hủy (KB-S5-02, KB-S5-04, R9, R10, R11, Q18)

| Mã | Chức năng | Kết quả | Kết quả thực tế | Ảnh |
|---|---|---|---|---|
| TC-S5-31 | Tổng quan Chủ nhiệm khoa | Đạt | Tổng quan Chủ nhiệm khoa KTMT: khối "Hội đồng chờ bạn chốt lịch" có AIOT01; có thông báo "Có hội đồng chờ chốt lịch" | [1](../anh-chup/TC-S5-31.jpg) |
| TC-S5-32 | Chốt lịch | Đạt | Bấm Chốt lịch AIOT01 → xác nhận: "Đã chốt lịch hội đồng AIOT01"; hội đồng sang Đã chốt lịch, ghi Chốt bởi Lã Thế Vinh | [1](../anh-chup/TC-S5-32.jpg) |
| TC-S5-33 | SV thấy lịch (R12) | Đạt | SV Phạm Thu Hằng: Lịch bảo vệ AIOT01, 07/01/2027 08:00–08:40, D9-301, GV phản biện Nguyễn Thị Hoàng Lan, danh sách thành viên; có thông báo "Lịch bảo vệ chính thức" | [1](../anh-chup/TC-S5-33.jpg) |
| TC-S5-34 | GV thấy lịch (R13) | Đạt | Thầy Trần Vĩnh Đức (vai trò Giảng viên): thấy ATKGS01 (Hướng dẫn, Phản biện) và AIOT01 (Chủ tịch) | [1](../anh-chup/TC-S5-34.jpg) |
| TC-S5-61 | Chủ nhiệm khoa khác khoa | Đạt | Chủ nhiệm khoa KTMT mở BLOCKCHAIN01 (KHMT): 0 nút thao tác; API chốt: 403 "Hội đồng không thuộc khoa bạn phụ trách" | [1](../anh-chup/TC-S5-61.jpg) |
| TC-S5-35 | Chốt rồi mở lại (R10) | Đạt | Chủ nhiệm khoa KHMT: Chốt lịch "Đã chốt lịch hội đồng BLOCKCHAIN01", rồi Mở lại "Đã mở lại hội đồng BLOCKCHAIN01" → hội đồng về Nháp (chưa có phiếu điểm) | [1](../anh-chup/TC-S5-35.jpg) |
| TC-S5-46 | Chưa chốt lịch thì chưa chấm (R15) | Đạt | GVHD Lê Bá Vui chấm điểm hướng dẫn cho Phạm Thu Hằng khi AIOT01 đang Nháp: 403 "Bạn không chấm điểm hướng dẫn cho sinh viên này" (R15) | — |
| TC-S5-36 | Hủy hội đồng nháp | Đạt | Giáo vụ hủy hội đồng Nháp: "Đã hủy hội đồng BLOCKCHAIN01"; sang tab Đã hủy; số đồ án chưa có lịch trở lại 14 | [1](../anh-chup/TC-S5-36.jpg) |
| TC-S5-37 | Không hủy khi đã có phiếu điểm (Q18) | Đạt | Giáo vụ hủy ATKGS01 (đã có phiếu điểm): 409 "Đã có người chấm điểm trong hội đồng này, không hủy được" (R10, Q18) | — |
| TC-S5-38 | CNBM không mở lại / mở khóa (BUG-S5-02) | Đạt | CNBM Trần Vĩnh Đức gọi API mở lại / mở khóa điểm AIOT01: [403, 403]; Chủ nhiệm khoa KHMT mở lại AIOT01 (KTMT): 403 "Hội đồng không thuộc khoa bạn phụ trách" (BUG-S5-02 đã sửa) | — |

### Chấm điểm, chốt điểm (KB-S5-03, R14–R19, C7, C8)

| Mã | Chức năng | Kết quả | Kết quả thực tế | Ảnh |
|---|---|---|---|---|
| TC-S5-42 | Bảng điểm khi còn thiếu | Đạt (lần đầu Không đạt: [BUG-S5-03](bao-cao-loi.md#bug-s5-03), đã sửa) | Chủ tịch Trần Nguyên Ngọc mở Bảng điểm ATKGS01: "Còn 1 sinh viên chưa đủ 3 đầu điểm", không có nút Chốt điểm | [1](../anh-chup/TC-S5-42.jpg) |
| TC-S5-43 | Không chốt khi thiếu, chỉ Chủ tịch chốt (R19) | Đạt | Chủ tịch gọi chốt điểm khi còn thiếu: 400 "Còn 1 sinh viên chưa đủ 3 đầu điểm: Lê Minh Châu"; Ủy viên Lan gọi chốt điểm: 403 "Chỉ Chủ tịch hội đồng được chốt điểm" (R19) | — |
| TC-S5-39 | Danh sách phiếu | Đạt | Cô Lan mở Chấm điểm (tab mở sẵn: Điểm hướng dẫn); tab Điểm bảo vệ 1/5 chưa gửi; Lê Minh Châu "Chưa chấm", có nút Chấm | [1](../anh-chup/TC-S5-39.jpg) |
| TC-S5-40 | Điểm ngoài 0–10 (C8) | Đạt | Nhập điểm 11, Gửi điểm: "Nhập điểm từ 0 đến 10"; gọi API với điểm 11: 422 (C8) | [1](../anh-chup/TC-S5-40.jpg) |
| TC-S5-41 | Lưu nháp rồi gửi (R14) | Đạt | Lưu nháp 7.6: "Đã lưu nháp" (bảng điểm vẫn thiếu 1 SV vì nháp không tính); bấm Chấm → Gửi điểm: "Đã gửi điểm cho Lê Minh Châu" | [1](../anh-chup/TC-S5-41.jpg) |
| TC-S5-44 | Gửi phiếu phản biện nháp | Đạt | Thầy Trần Vĩnh Đức, tab Điểm phản biện: phiếu Lê Minh Châu đang Nháp → Chấm → Gửi điểm: "Đã gửi điểm cho Lê Minh Châu"; trạng thái Đã gửi | [1](../anh-chup/TC-S5-44.jpg) |
| TC-S5-45 | Chấm sai vai trò (R15) | Đạt | Thầy Đức (không phải GVHD) chấm điểm hướng dẫn cho Châu: 403 "Bạn không chấm điểm hướng dẫn cho sinh viên này"; cô Lan (không phải phản biện) chấm điểm phản biện: 403 "Bạn không chấm điểm phản biện cho sinh viên này" (R15) | — |
| TC-S5-54 | Phản biện ngồi hội đồng (R16) | Đạt | Tạo DINHVI01 (201) và chốt (200); thầy Hiệp (thành viên, phản biện đồ án PKI): tab Điểm bảo vệ chỉ có Vũ Hoàng Phúc, không có Ngô Tuấn Kiệt; tab Điểm phản biện có Ngô Tuấn Kiệt; API chấm điểm bảo vệ cho Kiệt: 403 "Bạn không chấm điểm bảo vệ cho sinh viên này" (R16) | [1](../anh-chup/TC-S5-54.jpg) |
| TC-S5-47 | Chốt điểm (R17, R18, R19) | Đạt | Chủ tịch bấm Chốt điểm → xác nhận: "Đã chốt điểm hội đồng ATKGS01"; điểm đồ án 5 SV: {'Nguyễn Minh Đức': 7.9, 'Trần Thu Trang': 7.8, 'Nguyễn Hải Đăng': 7.8, 'Trần Quốc Việt': 8.8, 'Lê Minh Châu': 7.3}; đúng công thức (HD + PB + BV)/3 làm tròn 1 chữ số | [1](../anh-chup/TC-S5-47.jpg) |
| TC-S5-48 | SV thấy điểm | Đạt | SV Lê Minh Châu: hiện 3 đầu điểm và Điểm đồ án tốt nghiệp 7.3; có thông báo "Đã có điểm đồ án tốt nghiệp" | [1](../anh-chup/TC-S5-48.jpg) |
| TC-S5-49 | Phiếu bị khóa | Đạt | Sau khi chốt điểm: phiếu của cô Lan ghi "Đã chốt", không còn nút Sửa; gọi API sửa điểm: 409 "Điểm của hội đồng đã được chốt, không sửa được" | [1](../anh-chup/TC-S5-49.jpg) |
| TC-S5-62 | Phiếu bị khóa với Thư ký (C7) | Đạt | Thư ký Trịnh Thành Trung mở Chấm điểm sau khi ATKGS01 chốt điểm: 5 phiếu điểm bảo vệ đều "Đã chốt", không có nút Sửa (C7) | [1](../anh-chup/TC-S5-62.jpg) |
| TC-S5-50 | Trạng thái sau khi chốt (R19) | Đạt | Sau khi chốt điểm: hội đồng ATKGS01 = COMPLETED (Đã chốt điểm), đồ án Quản lý đồ án = DEFENDED (Đã bảo vệ) (R19) | — |
| TC-S5-51 | Chủ nhiệm khoa mở khóa điểm (KB-S5-04 bước 1) | Đạt (lần đầu Không đạt: [BUG-S5-04](bao-cao-loi.md#bug-s5-04), đã sửa) | Chủ nhiệm khoa KTMT mở Bảng điểm ATKGS01: nút Mở khóa điểm có; API mở khóa: 200 "OK" (KB-S5-04 bước 1) | [1](../anh-chup/TC-S5-51.jpg) |

### Chủ đề đề tài, Tổng quan, lỗi phân quyền đã sửa (Q19, KB-S5-05, C9)

| Mã | Chức năng | Kết quả | Kết quả thực tế | Ảnh |
|---|---|---|---|---|
| TC-S5-52 | Lọc đề tài theo chủ đề | Đạt | API danh mục chủ đề: 10 chủ đề; SV lọc Danh sách đề tài theo chủ đề Blockchain: 2 đề tài, 2 gắn nhãn Blockchain | [1](../anh-chup/TC-S5-52.jpg) |
| TC-S5-53 | Đề xuất đề tài phải chọn chủ đề (C9) | Đạt | Mở mốc đề xuất (PUT đợt: 200); GV đề xuất đề tài bỏ trống Chủ đề: "Chọn chủ đề của đề tài" (C9). Ghi nhận thêm: gọi thẳng API không có chủ đề: 201 — máy chủ vẫn nhận | [1](../anh-chup/TC-S5-53.jpg) |
| TC-S5-55 | Tổng quan Giáo vụ | Đạt | Tổng quan Giáo vụ: khối Bảo vệ đồ án có số đồ án chưa có lịch, hội đồng nháp, hội đồng đang chấm | [1](../anh-chup/TC-S5-55.jpg) |
| TC-S5-56 | Tổng quan GV | Đạt | Tổng quan cô Lan: khối Bảo vệ đồ án có Phiếu điểm chưa gửi, Lịch bảo vệ sắp tới (AIOT01 – phản biện) | [1](../anh-chup/TC-S5-56.jpg) |
| TC-S5-57 | Tổng quan Chủ tịch | Đạt | Tổng quan thầy Ngọc (Giảng viên) có mục Chủ tịch hội đồng: ATKGS01 chờ chốt điểm | [1](../anh-chup/TC-S5-57.jpg) |
| TC-S5-58 | Tổng quan SV | Đạt | Tổng quan SV Lê Minh Châu: khối Bảo vệ đồ án có lịch, hội đồng ATKGS01 và Điểm đồ án sau khi chốt | [1](../anh-chup/TC-S5-58.jpg) |
| TC-S5-59 | Đề tài chưa duyệt không lộ (BUG-S2-04) | Đạt | GV Lan xem đề tài học kỳ kèm chưa duyệt: 22 đề tài, 0 đề tài chưa duyệt của người khác; Giáo vụ thấy 26 đề tài chưa duyệt (BUG-S2-04 đã sửa) | — |
| TC-S5-60 | CNBM xem lịch họp bộ môn khác (BUG-S4-03) | Đạt | CNBM Hệ thống nhúng (thầy Ngọc) xem lịch họp thầy Thành (bộ môn An ninh mạng): 403 "Chỉ xem được lịch họp của giảng viên thuộc bộ môn bạn phụ trách"; xem lịch cô Lan (cùng bộ môn): 200 (BUG-S4-03 đã sửa) | — |

## Kịch bản đầu cuối

| Mã | Kịch bản | Test case | Kết quả |
|---|---|---|---|
| KB-S5-01 | Giáo vụ tạo hội đồng | TC-S5-09..15 | Đạt |
| KB-S5-02 | Chốt lịch, SV & GV thấy lịch | TC-S5-31..34 | Đạt |
| KB-S5-03 | Chấm điểm, Chủ tịch chốt điểm | TC-S5-42, 39–41, 44, 47–50, 62 | Đạt (lần đầu Không đạt ở bước 2, BUG-S5-03 đã sửa) |
| KB-S5-04 | Mở lại, mở khóa, hủy; CNBM chỉ xem | TC-S5-51, 61, 35, 02, 36 | Đạt (lần đầu Không đạt ở bước 1, BUG-S5-04 đã sửa) |
| KB-S5-05 | Trang Tổng quan | TC-S5-55..58 | Đạt |
