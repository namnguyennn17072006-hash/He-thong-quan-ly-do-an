# Kế hoạch kiểm thử (Test Plan) — Hệ thống Quản lý Đồ án Tốt nghiệp

Phiên bản: 1.1 · Cập nhật: 14/12/2026 · Áp dụng cho Sprint 1–5
Khung: Thiện · Hoàn thiện số liệu, lịch: Anousone, Toàn · Review: Hùng

---

## 1. Mục đích và phạm vi

**Mục đích:** xác nhận hệ thống đáp ứng các quy tắc nghiệp vụ đã chốt của 5 sprint, chạy đúng trên môi trường thật (Docker + MySQL 8.4), và không hỏng chức năng cũ khi thêm chức năng mới.

**Trong phạm vi:**

| Sprint | Chức năng |
|---|---|
| S1–S2 | Đăng nhập, khóa tài khoản, phân quyền 6 vai trò (thêm Chủ nhiệm khoa ở Sprint 5); quản lý tài khoản, nhập danh sách; học kỳ, đợt đồ án, mốc thời gian; học kỳ cũ |
| S3 | Đề xuất / duyệt đề tài (có chủ đề); danh sách đề tài; nguyện vọng 1–3; giảng viên xét nguyện vọng; CNBM phân công |
| S4 | Mốc tiến độ, task; báo cáo tiến độ / cuối kỳ (file, phiên bản); lịch họp 1-1; thông báo, trang Tổng quan |
| S5 | Hội đồng bảo vệ (giáo vụ lập, gợi ý, hủy; Chủ nhiệm khoa của khoa hội đồng chốt, mở lại; CNBM chỉ xem; mỗi hội đồng một khoa); lịch bảo vệ; chấm điểm 3 đầu điểm, chủ tịch chốt điểm, Chủ nhiệm khoa mở khóa |

**Ngoài phạm vi:** hiệu năng / tải lớn, kiểm thử bảo mật chuyên sâu, gửi email thật, trình duyệt cũ (IE), giao diện in ấn.

## 2. Căn cứ kiểm thử

Mỗi test case ghi rõ căn cứ (quy tắc hoặc tiêu chí chấp nhận) mà nó kiểm:

| Sprint | Căn cứ |
|---|---|
| S1–S2 | Tiêu chí chấp nhận PB-01…PB-03 trong [`product_backlog.md`](../product_backlog.md) |
| S3 | Quy tắc R1–R13, kịch bản KB1–KB5 trong [`sprint3_luong_hoat_dong_va_kiem_thu.md`](../sprint3_luong_hoat_dong_va_kiem_thu.md) |
| S4 | Mục 5 (quy tắc) và mục 6 (trường hợp phải bị chặn) trong [`sprint4_backlog.md`](../sprint4_backlog.md) |
| S5 | Quy tắc R1–R19, kịch bản KB-S5-01…05, C1–C9 trong [`sprint5_backlog.md`](../sprint5_backlog.md) |

## 3. Các mức kiểm thử

| Mức | Công cụ / cách làm | Ai | Khi nào | Nằm ở đâu |
|---|---|---|---|---|
| **Unit test** (logic máy chủ) | `unittest`, database SQLite trong bộ nhớ, dữ liệu riêng từng test | Người code từng sprint | Trước mỗi lần mở PR | `backend/tests/` (31 test: S2 5, S3 6, S4 7, S5 8, Design Patterns 5) |
| **Integration test** (MySQL thật) | `unittest` gọi API qua HTTP + SQL trực tiếp trên stack Docker: trigger, ràng buộc, khóa dòng khi thao tác đồng thời, API của mọi vai trò | Thiện | Trước khi gộp vào `main` | `backend/integration_tests/` (19 test); danh sách + kết quả: [`integration-test.md`](integration-test.md) |
| **Kiểm thử chức năng trên giao diện** | Bấm thật trên trình duyệt theo test case, chụp ảnh | Hùng (S2–S4), Anousone (S5) | Sau khi tính năng gộp vào nhánh | `docs/test/sprint-x/` |
| **Kiểm thử API** | Swagger / `curl`, ghi mã HTTP và phản hồi | Anousone (S3) | Song song với giao diện | `docs/test/sprint-3/` |
| **Kịch bản đầu cuối (E2E)** | Nối nhiều chức năng, nhiều vai trò trong một kịch bản | Hùng | Sau khi gộp hết vào `main` | `docs/test/kich-ban-e2e.md` |
| **Kiểm thử hồi quy** | Chạy lại unit + integration + các kịch bản chính mỗi sprint trên `main` | Anousone | Sau khi gộp hết, trước khi nộp | `docs/test/hoi-quy.md` |

**Lệnh chạy:**

```bash
docker compose down -v && docker compose up -d --build                     # dữ liệu mẫu sạch
docker compose exec backend python -m unittest discover -s tests -v              # unit test
docker compose exec backend python -m unittest discover -s integration_tests -v  # integration test (MySQL)
```

Integration test tự tạo dữ liệu riêng và tự dọn, chạy nhiều lần không làm hỏng dữ liệu demo.

## 4. Môi trường và dữ liệu

| Thành phần | Giá trị |
|---|---|
| Máy chủ | Docker Compose: `thesis_mysql` (MySQL 8.4), `thesis_backend` (FastAPI, cổng 8000) |
| Trình duyệt | Edge / Chrome bản mới, màn hình máy tính; thêm 1 lượt trên điện thoại cho trang chính |
| Dữ liệu | `database/db/init/03-seed-demo.sql`; reset bằng `docker compose down -v && up -d` trước mỗi đợt test tay |
| Tài khoản | Mật khẩu chung `Password@123`; danh sách trong `README.md` và mục 8 của `sprint5_backlog.md` |
| Mốc thời gian | Đợt hiện tại đang mở **đăng ký**. Kịch bản cần mốc khác (phân công sau hạn, nộp báo cáo cuối kỳ…) thì giáo vụ dời mốc ở trang **Học kỳ & đợt đồ án**, ghi rõ trong bước test |

## 5. Ma trận phân quyền (6 vai trò × trang)

Kiểm tra hai chiều: vai trò **được phép** thì vào được và thấy menu; vai trò **không được phép** mở thẳng địa chỉ trang thì thấy "Bạn không có quyền xem trang này", và gọi API tương ứng nhận **403**.

| Trang | Sinh viên | Giảng viên | CNBM | Chủ nhiệm khoa | Giáo vụ | Admin |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Tổng quan, Danh sách đề tài, Học kỳ cũ, Hồ sơ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Đăng ký nguyện vọng | ✓ | – | – | – | – | – |
| Đề tài của tôi, Duyệt đăng ký | – | ✓ | – | – | – | – |
| Duyệt đề tài | – | – | ✓ | – | – | – |
| Phân công đề tài | – | – | ✓ | – | ✓ (chỉ xem) | – |
| Mốc & task, Báo cáo tiến độ | ✓ | ✓ | ✓ (xem) | – | ✓ (xem) | – |
| Lịch họp | ✓ | ✓ | – | – | – | – |
| Hội đồng bảo vệ | – | – | ✓ (xem) | ✓ (chốt, mở lại, mở khóa điểm) | ✓ (lập, sửa, hủy) | ✓ (xem) |
| Lịch bảo vệ | ✓ | ✓ | – | – | – | – |
| Chấm điểm | – | ✓ | – | – | – | – |
| Học kỳ & đợt đồ án | – | – | – | – | ✓ | ✓ |
| Tài khoản, Nhập danh sách | – | – | – | – | – | ✓ |

Người nhiều vai trò (`duc.tv`, `ngoc.tn`, `dung.ct`: Giảng viên + CNBM) đổi vai trò ở nút **Vai trò**; kiểm tra menu đổi theo vai trò đang chọn. Chủ nhiệm khoa là **giảng viên kiêm**, mỗi khoa một người: `phuong.nh` (KHMT), `vinh.lt` (KTMT); cũng đổi vai trò ở nút **Vai trò**. Khoa gắn với **chủ đề đề tài**: Chủ nhiệm khoa chỉ thao tác trên hội đồng có chủ đề thuộc khoa mình.

Ngoài trang, kiểm thêm phạm vi dữ liệu theo bộ môn (IT-18): giảng viên chỉ thấy đề tài **chưa duyệt** của mình; CNBM chỉ xem đề tài, nhóm đồ án, lịch họp của bộ môn mình; CNBM, giáo vụ và Chủ nhiệm khoa khác khoa gọi API chốt / mở lại / mở khóa điểm → 403; hội đồng lẫn đồ án 2 khoa bị chặn.

## 6. Tiêu chí

**Bắt đầu kiểm thử một sprint:** tính năng đã gộp vào nhánh, unit test đạt, có tài liệu quy tắc / kịch bản làm căn cứ.

**Đạt (kết thúc):**
- 100% unit test và integration test đạt.
- Mỗi quy tắc nghiệp vụ ở mục 2 có ít nhất 1 test case đã chạy.
- Không còn lỗi mức **Cao** chưa sửa; lỗi Trung bình / Thấp còn lại có ghi trong báo cáo lỗi.
- Kiểm thử hồi quy trên `main` đạt trước khi nộp.

## 7. Quy ước

| Loại | Mẫu mã | Ví dụ |
|---|---|---|
| Test case giao diện | `TC-Sx-nn` | `TC-S3-22` |
| Test case API | `TC-Sx-API-nnn` | `TC-S3-API-012` |
| Kịch bản | `KB-Sx-nn`, E2E: `E2E-nn` | `KB-S5-03`, `E2E-01` |
| Lỗi | `BUG-Sx-nn` | `BUG-S4-01` |
| Ảnh bằng chứng | `<mã test>[a/b…].jpg`, test lại thêm `-rt` | `TC-S3-22-rt.jpg` |

**Mẫu bảng test case:** Mã · Chức năng · Căn cứ · Điều kiện trước · Các bước · Dữ liệu · Kết quả mong đợi · Kết quả thực tế · Đạt/Không đạt · Người test · Ngày.

**Cấu trúc thư mục:**

```
docs/test/
  test-plan.md                 (file này)
  bao-cao-ket-qua.md           tổng hợp kết quả toàn dự án
  bao-cao-loi.md               bảng lỗi chung mọi sprint
  hoi-quy.md                   danh sách kiểm thử hồi quy
  kich-ban-e2e.md              kịch bản đầu cuối
  sprint-2/ sprint-3/ sprint-4/ sprint-5/   test case + kết quả từng sprint
  anh-chup/                    ảnh bằng chứng
```

## 8. Quản lý lỗi

| Mức độ | Nghĩa | Ví dụ |
|---|---|---|
| **Cao** | Sai nghiệp vụ, mất dữ liệu, chặn luồng chính, lộ dữ liệu sai quyền | Hai hội đồng trùng phòng cùng được lưu |
| **Trung bình** | Sai một trường hợp, có cách làm khác | Thông báo lỗi khó hiểu |
| **Thấp** | Hiển thị, chính tả, lệch nhỏ | Số ngày còn lại lệch 1 ngày giữa hai trang |

Quy trình: người test ghi lỗi (bước tái hiện, mong đợi, thực tế, ảnh) → **người viết phần đó sửa**, ghi commit → **người báo lỗi test lại** và đổi trạng thái *Đã sửa*.

## 9. Phân công và lịch

| Việc | Người | Bắt đầu | Xong | Trạng thái |
|---|---|---|---|---|
| Unit test S2 / S3 / S4 / S5 + Design Patterns | Hữu Đạt / Thiện / Hữu Đạt, Dương / Thiện / Nam | 07/12 | 13/12 | Đạt (31/31) |
| Integration test MySQL | Thiện | 13/12 | 13/12 | Đạt (19/19 trên `main`) |
| Giao diện S2, S3, S4 | Hùng | 09/12 | 13/12 | Đạt (S2: 43/43 + 5 KB; S3: 39/39 + 5 KB; S4: 58/58 + 5 KB) |
| API S3 | Anousone | 11/12 | 12/12 | Đạt (kiểm thử API S3 trên MySQL thật & tích hợp trong bộ S3) |
| Giao diện + API S5 | Anousone, Hùng | 13/12 | 13/12 | Đạt (62/62 + 5 KB trên `main`) |
| Kịch bản E2E | Toàn | 13/12 | 13/12 | Đạt (4/4 kịch bản liên phân hệ `E2E-01`…`E2E-04`) |
| Hồi quy trên `main` | Toàn, Hùng | 13/12 | 13/12 | Đạt (S2: 48/48, S3: 39/39, S4: 58/58, S5: 62/62; 4/4 E2E) |

## 10. Rủi ro và cách xử lý

| Rủi ro | Xử lý |
|---|---|
| Unit test chạy SQLite không có trigger, khóa dòng của MySQL nên có thể bỏ sót lỗi | Bộ integration test trên MySQL thật. Ngày 13/12 bộ này đã phát hiện **4 lỗi khi thao tác đồng thời** (đều đã sửa): hai hội đồng trùng phòng cùng được lưu; nhiều lần sai mật khẩu gửi cùng lúc không khóa được tài khoản; hai lượt nhập danh sách cùng email gây lỗi 500; hai bạn cùng nhóm đặt được hai lịch họp. Rà lại nghiệp vụ vai trò CNBM tìm thêm **3 lỗi phân quyền** (BUG-S2-04, BUG-S4-03, BUG-S5-02, đã sửa trên `feature/sprint-5`), IT-18 kiểm lại trên MySQL |
| Các mốc thời gian nối tiếp nhau, mỗi lúc chỉ một giai đoạn mở | Giáo vụ dời mốc qua giao diện, ghi rõ trong bước test |
| Dữ liệu mẫu thay đổi giữa các sprint (thêm giảng viên, sinh viên) | Ghi ngày chạy; test lại phần bị ảnh hưởng, ảnh mới thêm `-rt` |
| Sát hạn nộp | Ưu tiên quy tắc mức Cao và kịch bản chính trước |

## 11. Kết quả tổng hợp

Tổng hợp từ kết quả chạy thực tế trên nhánh `main` (chi tiết từng sprint tại `sprint-2/`…`sprint-5/ket-qua-kiem-thu.md`, [`integration-test.md`](integration-test.md), [`kich-ban-e2e.md`](kich-ban-e2e.md) và [`hoi-quy.md`](hoi-quy.md)):

| Mức | Tổng | Đạt | Không đạt | Chưa chạy |
|---|---:|---:|---:|---:|
| Unit test (`backend/tests/`) | 31 | 31 | 0 | 0 |
| Integration test trên MySQL (`backend/integration_tests/`) | 19 | 19 | 0 | 0 |
| Giao diện S2 / S3 / S4 / S5 *(43 + 39 + 58 + 62 test case)* | 202 | 202 | 0 | 0 |
| Kịch bản từng sprint (`KB-S2`…`KB-S5`, 5 + 5 + 5 + 5) | 20 | 20 | 0 | 0 |
| API S3 *(14 endpoint kiểm trên MySQL thật & bộ S3)* | 14 | 14 | 0 | 0 |
| Kịch bản E2E liên phân hệ (`E2E-01`…`E2E-04`) | 4 | 4 | 0 | 0 |
| Hồi quy giao diện S2–S5 (`run_s2`: 48, `run_s3`: 39, `run_s4/s4b`: 58, `run_s5`: 62) | 207 | 207 | 0 | 0 |
