# Test case Sprint 5

**Phạm vi:** hội đồng bảo vệ (lập, chốt lịch, mở lại, hủy), lịch bảo vệ, chấm điểm và chốt điểm, chủ đề đề tài, Tổng quan; kiểm tra lại 3 lỗi phân quyền đã sửa.
**Nhánh:** `feature/sprint-5` (lần đầu, `0a72bd1`); test lại trên `main` (`3131af6`, đã có bản sửa `16c794a`)
**Đối chiếu:** câu hỏi Q1–Q20, quy tắc R1–R19 (cả R4b), kịch bản KB-S5-01..05 và trường hợp bị chặn C1–C11 trong [sprint5_backlog.md](../../sprint5_backlog.md).
**Kết quả chi tiết và ảnh:** [ket-qua-kiem-thu.md](ket-qua-kiem-thu.md) · **Lỗi:** [bao-cao-loi.md](bao-cao-loi.md)

Mật khẩu chung: `Password@123`. Chạy `docker compose down -v` rồi `docker compose up -d --build` trước khi test. Mốc bảo vệ của đợt: 05/01 – 09/01/2027.

| Tài khoản | Vai trò | Ghi chú |
|---|---|---|
| `ha.nguyen@demo.edu.vn` | Giáo vụ | Lập, sửa, hủy hội đồng |
| `vinh.lt@demo.edu.vn` | Chủ nhiệm khoa KTMT (kiêm GV) | Chốt lịch AIOT01, mở khóa điểm |
| `phuong.nh@demo.edu.vn` | Chủ nhiệm khoa KHMT (kiêm GV) | Chốt lịch hội đồng Blockchain |
| `duc.tv@demo.edu.vn` | CNBM An ninh mạng, GV | CNBM chỉ xem; GV: GVHD, phản biện, Chủ tịch AIOT01 |
| `ngoc.tn@demo.edu.vn` | CNBM Hệ thống nhúng, GV | Chủ tịch ATKGS01 |
| `lan.nth@demo.edu.vn`, `trung.tt@demo.edu.vn` | GV | Ủy viên, Thư ký ATKGS01; Lan còn thiếu điểm bảo vệ của Châu |
| `hiep.hv@demo.edu.vn` | GV | Thành viên kiêm phản biện ở hội đồng tạo trong test |
| `chau.lm224265@sis.demo.edu.vn` | Sinh viên | ATKGS01, lượt 4 |
| `hang.pt224297@sis.demo.edu.vn` | Sinh viên | AIOT01 (Nháp lúc đầu) |
| `admin@demo.edu.vn` | Quản trị | |

**Tổng kết** (trên `main` `3131af6`): 62/62 test case Đạt · 5/5 kịch bản Đạt. Lần chạy đầu trên `feature/sprint-5` (`0a72bd1`): 60/62, 2 lỗi nhỏ [BUG-S5-03](bao-cao-loi.md#bug-s5-03), [BUG-S5-04](bao-cao-loi.md#bug-s5-04); Thiện đã sửa ở `16c794a`, test lại Đạt.

---

## 1. Xem hội đồng, phân quyền (Q11, R1, R12, R13, C6, C11)

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S5-01 | Giáo vụ xem hội đồng | — | Mở Hội đồng bảo vệ | `ha.nguyen` | Thấy ATKGS01 (Đã chốt lịch), AIOT01 (Nháp, có Sửa/Hủy), "14 đồ án đủ điều kiện chưa có lịch", nút Tạo hội đồng | Đạt |
| TC-S5-02 | CNBM chỉ xem | Vai trò CNBM | Mở Hội đồng bảo vệ; gọi `POST /api/councils/{AIOT01}/approve` | `duc.tv` | Ghi "Chỉ xem", không có Tạo/Sửa/Hủy/Chốt lịch; API 403 | Đạt |
| TC-S5-03 | Chủ nhiệm khoa thấy hội đồng chờ chốt | — | Mở Hội đồng bảo vệ | `vinh.lt` | AIOT01 có nhãn KTMT và nút Chốt lịch; không có Sửa/Hủy/Tạo | Đạt |
| TC-S5-04 | Chủ nhiệm khoa khác khoa (C11) | — | Mở AIOT01; gọi API chốt | `phuong.nh` | Không có nút; API 403 "Hội đồng không thuộc khoa bạn phụ trách" | Đạt |
| TC-S5-05 | SV mở trang không được phép (C6) | — | Mở thẳng `/councils.html`, `/grading.html` | `chau.lm224265` | "Bạn không có quyền xem trang này" | Đạt |
| TC-S5-06 | GV không lập được hội đồng | — | Xem menu; gọi `POST /api/councils` | `lan.nth` | Menu có Lịch bảo vệ, Chấm điểm, không có Hội đồng bảo vệ; API 403 | Đạt |
| TC-S5-07 | SV chưa thấy lịch nháp (R12) | AIOT01 đang Nháp | Mở Lịch bảo vệ | `hang.pt224297` | "Chưa có lịch bảo vệ chính thức" | Đạt |
| TC-S5-08 | Quản trị xem | — | Mở Hội đồng bảo vệ | `admin` | Xem được, không có nút thao tác | Đạt |

## 2. Lập hội đồng trên giao diện (KB-S5-01, R3, R6, R7, R8, R11, Q19)

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S5-09 | Mở form, giới hạn ngày | — | Bấm Tạo hội đồng | `ha.nguyen` | Ô ngày chỉ chọn được 05/01 – 09/01/2027 | Đạt |
| TC-S5-10 | Lọc chủ đề, chọn tất cả, tự xếp giờ | Form đang mở | Ngày 08/01, kết thúc 17:00; lọc Blockchain; Chọn tất cả | Chủ đề Blockchain và ứng dụng | 8 đồ án; tự điền mã BLOCKCHAIN01, tên; lượt 1 08:00–08:40, lượt 7 dời qua nghỉ trưa 13:30–14:10 | Đạt |
| TC-S5-11 | GVHD bị mờ (R6, C5) | 8 đồ án đã chọn | Bấm ô thành viên đầu tiên | — | 16 GV kèm bộ môn, số việc, Rảnh/Bận; 6 GVHD bị mờ "GVHD đồ án trong hội đồng" | Đạt |
| TC-S5-12 | Tìm giảng viên | Danh sách đang mở | Gõ "ngoc", chọn | `ngoc` | Còn 1 người: Trần Nguyên Ngọc; ô ghi "Rảnh 08:00–17:00" | Đạt |
| TC-S5-13 | Gợi ý thành viên & phản biện | Đã chọn Chủ tịch | Bấm Gợi ý | — | Điền đủ thành viên và 8 GV phản biện; không ai phản biện đồ án mình hướng dẫn; giữ Chủ tịch đã chọn | Đạt |
| TC-S5-14 | Lưu nháp | — | Bấm Lưu nháp | — | "Đã tạo hội đồng BLOCKCHAIN01 (Nháp)…"; đồ án chưa có lịch còn 6 | Đạt |
| TC-S5-15 | Báo Chủ nhiệm khoa đúng khoa (R11) | — | Xem thông báo | `phuong.nh`, `vinh.lt` | Chủ nhiệm khoa KHMT nhận thông báo về BLOCKCHAIN01, KTMT không nhận | Đạt |
| TC-S5-16 | Giảng viên bận hiện rõ (R8) | — | Tạo hội đồng ngày 06/01, mở ô thành viên | — | Ngọc, Trung, Lan: "Bận 08:00–11:40 · ATKGS01", không chọn được | Đạt |
| TC-S5-17 | Kiểm tra form | — | Lưu khi trống mã; rồi khi chưa chọn GV | — | "Nhập mã hội đồng"; "Chọn đủ giảng viên cho mọi thành viên…" | Đạt |
| TC-S5-28 | Lẫn đồ án 2 khoa (R4b, C10) | — | Chọn 1 đồ án An toàn không gian số (KTMT) + 1 đồ án Dữ liệu lớn (KHMT), Gợi ý, Lưu | — | "Một hội đồng chỉ gồm đồ án của một khoa (đang lẫn …)" | Đạt |
| TC-S5-29 | Sửa hội đồng Nháp | BLOCKCHAIN01 Nháp | Sửa → đổi phòng → Lưu thay đổi | Phòng D9-301 | "Đã lưu hội đồng BLOCKCHAIN01", thẻ ghi D9-301 | Đạt |
| TC-S5-30 | Không sửa hội đồng đã chốt (R10) | ATKGS01 đã chốt | Xem thẻ; gọi `PUT /api/councils/{id}` | — | Không có nút Sửa; API 409 | Đạt |

## 3. Lập hội đồng: trường hợp bị chặn (C1–C5, R2, R4, R5, R6, R8)

Gọi `POST /api/councils` bằng tài khoản giáo vụ để thử đúng một vi phạm mỗi lần.

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S5-18 | Ít hơn 3 thành viên (C1) | — | Tạo hội đồng | 2 thành viên | "Hội đồng cần từ 3 đến 5 thành viên" | Đạt |
| TC-S5-19 | Trùng phòng (C2) | ATKGS01 dùng D6-101 ngày 06/01 | Tạo hội đồng | 06/01/2027 08:00–09:00, D6-101 | "Phòng D6-101 đã được hội đồng ATKGS01 dùng trong khung giờ này" | Đạt |
| TC-S5-20 | Không đủ thời gian (C3) | — | Tạo hội đồng | 2 đồ án, 11:00–13:50, 40 phút | "Không đủ thời gian…" (lượt 2 kết thúc 14:10) | Đạt |
| TC-S5-21 | Ngoài mốc bảo vệ (C4) | — | Tạo hội đồng | Ngày 12/01/2027 | "Hội đồng phải nằm trong mốc bảo vệ…" | Đạt |
| TC-S5-22 | Phản biện trùng GVHD (R5) | — | Tạo hội đồng | Đồ án PKI, phản biện Trần Vĩnh Đức (GVHD) | Báo "GV phản biện … không được trùng GV hướng dẫn" | Đạt |
| TC-S5-23 | GVHD ngồi hội đồng (R6, C5) | — | Tạo hội đồng | Trần Vĩnh Đức làm Chủ tịch, có đồ án PKI | Báo "… là GV hướng dẫn … nên không được ngồi hội đồng này" | Đạt |
| TC-S5-24 | Quá 10 đồ án (R4) | — | Tạo hội đồng | 11 đồ án KHMT, 08:00–17:00 | "Mỗi hội đồng tối đa 10 đồ án" | Đạt |
| TC-S5-25 | Trùng mã (R2) | — | Tạo hội đồng | Mã ATKGS01 | "Mã hội đồng ATKGS01 đã dùng trong đợt này" | Đạt |
| TC-S5-26 | Đồ án đã có lịch (R4) | — | Tạo hội đồng | Đồ án "Hệ thống quản lý và theo dõi đồ án tốt nghiệp" | "Đồ án … đã được xếp ở hội đồng ATKGS01" | Đạt |
| TC-S5-27 | Giảng viên trùng giờ (R8) | Ngọc ngồi ATKGS01 06/01 08:00–11:40 | Tạo hội đồng | 06/01 08:00–09:00, Chủ tịch Trần Nguyên Ngọc | "Trần Nguyên Ngọc đã có lịch ở hội đồng ATKGS01 trong khung giờ này" | Đạt |

## 4. Chốt lịch, mở lại, hủy (KB-S5-02, KB-S5-04, R9, R10, R11, Q18)

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S5-31 | Tổng quan Chủ nhiệm khoa | AIOT01 Nháp | Mở Tổng quan | `vinh.lt` | Khối "Hội đồng chờ bạn chốt lịch" có AIOT01; thông báo "Có hội đồng chờ chốt lịch" | Đạt |
| TC-S5-32 | Chốt lịch | — | AIOT01 → Chốt lịch → xác nhận | `vinh.lt` | "Đã chốt lịch hội đồng AIOT01"; ghi Chốt bởi Lã Thế Vinh | Đạt |
| TC-S5-33 | SV thấy lịch (R12) | AIOT01 đã chốt | Mở Lịch bảo vệ | `hang.pt224297` | AIOT01, 07/01/2027 08:00–08:40, D9-301, GV phản biện, thành viên; có thông báo "Lịch bảo vệ chính thức" | Đạt |
| TC-S5-34 | GV thấy lịch (R13) | — | Mở Lịch bảo vệ, vai trò GV | `duc.tv` | ATKGS01 (vai trò Hướng dẫn, Phản biện) và AIOT01 (Chủ tịch) | Đạt |
| TC-S5-61 | Chủ nhiệm khoa khác khoa | BLOCKCHAIN01 Nháp | Mở BLOCKCHAIN01; gọi API chốt | `vinh.lt` | Không có nút; API 403 | Đạt |
| TC-S5-35 | Chốt rồi mở lại (R10) | BLOCKCHAIN01 Nháp, chưa có phiếu điểm | Chốt lịch, rồi Mở lại | `phuong.nh` | "Đã chốt lịch…", "Đã mở lại…"; hội đồng về Nháp | Đạt |
| TC-S5-46 | Chưa chốt lịch thì chưa chấm (R15) | AIOT01 Nháp | GVHD gọi `PUT /api/grading` | `vui.lb`, điểm 8 | Bị chặn (403) | Đạt |
| TC-S5-36 | Hủy hội đồng nháp | BLOCKCHAIN01 Nháp | Hủy → xác nhận | `ha.nguyen` | "Đã hủy hội đồng BLOCKCHAIN01"; tab Đã hủy; đồ án chưa có lịch trở lại 14 | Đạt |
| TC-S5-37 | Không hủy khi đã có phiếu điểm (Q18) | ATKGS01 có phiếu | Gọi API hủy | `ha.nguyen` | 409 "Đã có người chấm điểm trong hội đồng này, không hủy được" | Đạt |
| TC-S5-38 | CNBM không mở lại / mở khóa (BUG-S5-02) | — | Gọi API mở lại, mở khóa AIOT01; Chủ nhiệm khoa KHMT mở lại AIOT01 | `duc.tv`, `phuong.nh` | Đều 403 | Đạt |

## 5. Chấm điểm, chốt điểm (KB-S5-03, R14–R19, C7, C8)

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S5-42 | Bảng điểm khi còn thiếu | Châu thiếu điểm bảo vệ của Lan | Chấm điểm → Bảng điểm ATKGS01 | `ngoc.tn` (GV) | "Còn 1 sinh viên chưa đủ 3 đầu điểm"; **không có nút Chốt điểm** | Đạt (lần đầu Không đạt: [BUG-S5-03](bao-cao-loi.md#bug-s5-03), đã sửa) |
| TC-S5-43 | Không chốt khi thiếu, chỉ Chủ tịch chốt (R19) | — | Chủ tịch gọi API chốt; Ủy viên gọi API chốt | `ngoc.tn`, `lan.nth` | 400 "Còn 1 sinh viên chưa đủ…"; 403 "Chỉ Chủ tịch hội đồng được chốt điểm" | Đạt |
| TC-S5-39 | Danh sách phiếu | — | Mở Chấm điểm → tab Điểm bảo vệ | `lan.nth` | Tab ghi 1/5 chưa gửi; Lê Minh Châu "Chưa chấm" | Đạt |
| TC-S5-40 | Điểm ngoài 0–10 (C8) | — | Chấm Châu, nhập 11, Gửi; gọi API với 11 | `11` | "Nhập điểm từ 0 đến 10"; API 422 | Đạt |
| TC-S5-41 | Lưu nháp rồi gửi (R14) | — | Nhập 7.6, Lưu nháp; mở lại, Gửi điểm | `7.6`, "Trình bày rõ, demo ổn" | "Đã lưu nháp" (nháp chưa tính vào bảng điểm); "Đã gửi điểm cho Lê Minh Châu" | Đạt |
| TC-S5-44 | Gửi phiếu phản biện nháp | Phiếu phản biện của Châu đang nháp | Tab Điểm phản biện → Chấm → Gửi điểm | `duc.tv` (GV) | Trạng thái chuyển Đã gửi | Đạt |
| TC-S5-45 | Chấm sai vai trò (R15) | — | Đức chấm điểm hướng dẫn cho Châu; Lan chấm điểm phản biện | API | Đều 403 | Đạt |
| TC-S5-54 | Phản biện ngồi hội đồng (R16) | Tạo, chốt DINHVI01: Hiệp vừa là thành viên vừa phản biện đồ án PKI | Mở Chấm điểm; gọi API chấm điểm bảo vệ đồ án PKI | `hiep.hv` | Tab Điểm bảo vệ không có SV đồ án PKI; tab Điểm phản biện có; API bị chặn | Đạt |
| TC-S5-47 | Chốt điểm (R17, R18, R19) | Đủ 3 đầu điểm | Bảng điểm → Chốt điểm → xác nhận | `ngoc.tn` | "Đã chốt điểm hội đồng ATKGS01"; đủ điểm 5 SV, Châu 7.3, Đức 7.9; đúng (HD + PB + BV)/3 | Đạt |
| TC-S5-48 | SV thấy điểm | Đã chốt điểm | Mở Lịch bảo vệ | `chau.lm224265` | 3 đầu điểm và Điểm đồ án tốt nghiệp 7.3; có thông báo | Đạt |
| TC-S5-49 | Phiếu bị khóa | Đã chốt điểm | Mở Chấm điểm; gọi API sửa | `lan.nth` | Ghi "Đã chốt", không có nút Sửa; API 409 | Đạt |
| TC-S5-62 | Phiếu bị khóa với Thư ký (C7) | Đã chốt điểm | Mở Chấm điểm → tab Điểm bảo vệ | `trung.tt` | 5 phiếu đều "Đã chốt", không sửa được | Đạt |
| TC-S5-50 | Trạng thái sau khi chốt (R19) | — | Xem hội đồng, đồ án | API | Hội đồng COMPLETED (Đã chốt điểm), đồ án DEFENDED (Đã bảo vệ) | Đạt |
| TC-S5-51 | Chủ nhiệm khoa mở khóa điểm (KB-S5-04 bước 1) | ATKGS01 đã chốt điểm | Tab Đã chốt điểm → Bảng điểm → Mở khóa điểm | `vinh.lt` | Có nút Mở khóa điểm; hội đồng về "Đã chốt lịch" | Đạt (lần đầu Không đạt: [BUG-S5-04](bao-cao-loi.md#bug-s5-04), đã sửa) |

## 6. Chủ đề đề tài, Tổng quan, lỗi phân quyền đã sửa (Q19, KB-S5-05, C9)

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S5-52 | Lọc đề tài theo chủ đề | — | Danh sách đề tài → Bộ lọc → Chủ đề | `duc.nm224012`, Blockchain | API có 10 chủ đề; chỉ còn đề tài gắn nhãn Blockchain | Đạt |
| TC-S5-53 | Đề xuất đề tài phải chọn chủ đề (C9) | Mở mốc đề xuất từ hôm nay | Đề tài của tôi → Đề xuất đề tài, bỏ trống Chủ đề → Gửi | `lan.nth` | "Chọn chủ đề của đề tài" | Đạt |
| TC-S5-55 | Tổng quan Giáo vụ | — | Mở Tổng quan | `ha.nguyen` | Khối Bảo vệ đồ án: đồ án chưa có lịch, hội đồng nháp, hội đồng đang chấm | Đạt |
| TC-S5-56 | Tổng quan GV | — | Mở Tổng quan | `lan.nth` | Phiếu điểm chưa gửi, Lịch bảo vệ sắp tới | Đạt |
| TC-S5-57 | Tổng quan Chủ tịch | Chưa chốt điểm | Mở Tổng quan, vai trò GV | `ngoc.tn` | Mục Chủ tịch hội đồng: ATKGS01 chờ chốt điểm | Đạt |
| TC-S5-58 | Tổng quan SV | Đã chốt điểm | Mở Tổng quan | `chau.lm224265` | Lịch bảo vệ, hội đồng ATKGS01, Điểm đồ án | Đạt |
| TC-S5-59 | Đề tài chưa duyệt không lộ (BUG-S2-04) | — | `GET /api/semesters/{id}/topics?include_unapproved=true` | `lan.nth`, `ha.nguyen` | GV chỉ thấy đề tài chưa duyệt của mình; giáo vụ thấy hết | Đạt |
| TC-S5-60 | CNBM xem lịch họp bộ môn khác (BUG-S4-03) | — | `GET /api/meeting-slots?lecturer_id=` | `ngoc.tn` xem thầy Thành / cô Lan | Bộ môn khác 403; cùng bộ môn 200 | Đạt |

## 7. Kịch bản đầu cuối

| Mã | Kịch bản | Các bước | Test case | Kết quả |
|---|---|---|---|---|
| KB-S5-01 | Giáo vụ tạo hội đồng | Lọc chủ đề Blockchain → Chọn tất cả (giờ tự xếp, bỏ nghỉ trưa) → GVHD bị mờ → tìm, chọn Chủ tịch → Gợi ý → Lưu nháp → Chủ nhiệm khoa KHMT nhận thông báo | TC-S5-09..15 | Đạt |
| KB-S5-02 | Chốt lịch, SV & GV thấy lịch | Chủ nhiệm khoa thấy việc ở Tổng quan → Chốt lịch AIOT01 → SV thấy lịch, có thông báo → GV thấy vai trò của mình | TC-S5-31..34 | Đạt |
| KB-S5-03 | Chấm điểm, Chủ tịch chốt điểm | Chủ tịch xem bảng điểm thiếu → Ủy viên chấm (11 bị chặn, lưu nháp, gửi) → phản biện gửi phiếu nháp → Chủ tịch chốt → SV thấy 7.3 → phiếu khóa | TC-S5-42, 39–41, 44, 47–50, 62 | Đạt (lần đầu Không đạt ở bước 2, BUG-S5-03 đã sửa) |
| KB-S5-04 | Mở lại, mở khóa, hủy; CNBM chỉ xem | Chủ nhiệm khoa KTMT mở khóa điểm ATKGS01 → Chủ nhiệm khoa KHMT chốt rồi mở lại BLOCKCHAIN01, KTMT không có nút → CNBM chỉ xem → giáo vụ hủy | TC-S5-51, 61, 35, 02, 36 | Đạt (lần đầu Không đạt ở bước 1, BUG-S5-04 đã sửa) |
| KB-S5-05 | Trang Tổng quan | Giáo vụ, GV, Chủ tịch, SV mỗi người thấy khối Bảo vệ đồ án của mình | TC-S5-55..58 | Đạt |
