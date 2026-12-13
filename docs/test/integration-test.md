# Integration test trên MySQL thật (Checklist mục 8 — Integration test case)

Code: [`backend/integration_tests/test_mysql.py`](../../backend/integration_tests/test_mysql.py) · Kế hoạch chung: [`test-plan.md`](test-plan.md)
Người viết: Thiện · Số test case: **19** (Sprint 2–5) · Kết quả: **19/19 Đạt** (chạy trên bản đã gộp `feature/sprint-5`, xem mục 5)

---

## 1. Vì sao cần

Unit test (`backend/tests/`, 25 test) chạy trên **SQLite trong bộ nhớ** cho nhanh, nhưng SQLite **không có** những thứ hệ thống thật đang dùng:

- **Trigger** của MySQL (lớp chặn cuối trong `01-schema.sql`): đề tài đủ người, trùng lịch hội đồng, phản biện trùng GVHD, barem khác đợt…
- **Khóa dòng** `SELECT … FOR UPDATE` và cách MySQL đọc dữ liệu trong giao dịch, quyết định đúng / sai khi **hai người thao tác cùng lúc**.
- Cú pháp SQL riêng của MySQL (ví dụ từ khóa `dec` từng gây lỗi 500 ở Sprint 3 mà unit test không thấy).

Bộ integration test gọi **API thật qua HTTP** và chạy **SQL trực tiếp** trên stack Docker (MySQL 8.4 + backend). Các test "cùng lúc" bắn nhiều yêu cầu song song (mỗi yêu cầu một luồng, xuất phát cùng thời điểm).

## 2. Cách chạy

```bash
docker compose up -d --build        # cần stack đang chạy với dữ liệu mẫu
docker compose exec backend python -m unittest discover -s integration_tests -v
```

Mỗi test **tự tạo dữ liệu riêng và tự dọn** (hoặc chạy trong giao dịch rồi `ROLLBACK`); mốc thời gian bị đổi tạm sẽ được trả lại. Chạy nhiều lần không làm hỏng dữ liệu demo.

## 3. Danh sách test case

| Mã | Sprint | Kiểm tra | Căn cứ | Cách kiểm | Kết quả mong đợi | Kết quả | Lỗi tìm được |
|---|:-:|---|---|---|---|:-:|---|
| IT-01 | S2 | Khóa tài khoản sau 3 lần sai mật khẩu | PB-01 | Đăng nhập sai 3 lần liên tiếp, rồi đăng nhập đúng | 401, 401, 423; đăng nhập đúng vẫn 423 | Đạt | — |
| IT-02 | S2 | Sai mật khẩu **gửi cùng lúc** (dò song song) | PB-01 | Bắn 6 lần sai đồng thời | Số lần sai ≥ 3, tài khoản bị khóa | Đạt | **BUG-S2-02** |
| IT-03 | S2 | Nhập danh sách có email trùng | PB-02 | 1 file: email mới, email đó lặp lại, email đã có | 1 dòng nhập, 2 dòng `DUPLICATE_EMAIL` | Đạt | — |
| IT-04 | S2 | Hai lượt nhập **cùng lúc** chung một email mới | PB-02 | 2 lượt nhập đồng thời | Cả hai trả 200; chỉ 1 tài khoản được tạo, lượt kia báo trùng | Đạt | **BUG-S2-03** |
| IT-05 | S3 | Trigger đăng ký đề tài | R5, R6 | Chèn nguyện vọng vào đề tài đã đủ / đang chờ duyệt | MySQL chặn: "Đề tài đã đủ…", "…chưa được duyệt" | Đạt | — |
| IT-06 | S3 | Hai lượt **Nhận** cùng lúc vào đề tài 1 chỗ | R9 | GV bấm Nhận 2 sinh viên đồng thời | Một 200, một 400/409; đề tài chỉ có 1 sinh viên | Đạt | — |
| IT-07 | S3 | Hai CNBM **cùng lúc** phân công một sinh viên | R12, R13 | Đóng mốc đăng ký; 2 CNBM phân công đồng thời vào đề tài bộ môn mình | Một 200, một 409; sinh viên thuộc đúng 1 đồ án | Đạt | — |
| IT-08 | S4 | Hai nhóm **cùng đặt** một slot họp | S4.3 | 2 nhóm cùng GVHD đặt 1 slot đồng thời | Một 200, một 409 | Đạt | — |
| IT-09 | S4 | Một nhóm đặt **hai slot khác nhau cùng lúc** | Q14 / R12 | 2 bạn cùng nhóm đặt 2 slot đồng thời | Một 200, một 409; nhóm chỉ có 1 lịch sắp diễn ra | Đạt | **BUG-S4-02** |
| IT-10 | S4 | Nộp báo cáo **cùng lúc** + tệp thật | R7, R8 | 2 thành viên nộp cùng mốc đồng thời (kèm PDF); tải lại tệp | Một 201, một 409, chỉ 1 phiên bản; tệp tải về đúng từng byte | Đạt | — |
| IT-11 | S5 | Trigger hội đồng | R3, R5, R8 | Chèn thành viên trùng giờ, phản biện trùng lượt, phản biện = GVHD, chủ tịch thứ hai | MySQL chặn cả 4 trường hợp | Đạt | — |
| IT-12 | S5 | Ràng buộc phiếu điểm | R14 | Chèn phiếu dùng barem đợt khác; điểm 11 | MySQL chặn: barem sai đợt, `chk_grades_score` | Đạt | — |
| IT-13 | S5 | Hai hội đồng **trùng phòng** lưu cùng lúc | R8 | 2 giáo vụ lưu 2 hội đồng cùng phòng, cùng giờ đồng thời | Một 201, một 409 "Phòng … đã được hội đồng … dùng" | Đạt | **BUG-S5-01** |
| IT-14 | S5 | Hai hội đồng **chung giảng viên** lưu cùng lúc | R8 | 2 hội đồng khác phòng, cùng giờ, chung 1 thành viên | Một 201, một 409 | Đạt | — |
| IT-15 | S5 | Chủ nhiệm khoa bấm **Chốt lịch hai lần cùng lúc** | R9, R11 | Chủ nhiệm khoa của khoa hội đồng (tìm theo chủ đề đồ án) gửi 2 yêu cầu chốt đồng thời (2 tab / bấm đúp) | Một 200, một 409; thông báo chỉ gửi 1 lần | Đạt | — |
| IT-16 | S5 | Luồng hội đồng trên MySQL | R1, R6, R7, R9–R12 | Gợi ý → tạo hội đồng Dữ liệu lớn (KHMT) → phuong.nh nhận thông báo → CNBM và Chủ nhiệm khoa KTMT thử chốt → phuong.nh chốt → SV thấy lịch → mở lại | Gợi ý không có GVHD; lượt 13:30 / 14:10 / 14:50; `COUNCIL_PENDING` gửi đúng Chủ nhiệm khoa KHMT; CNBM và vinh.lt nhận 403; các bước đúng trạng thái | Đạt | — |
| IT-17 | S2–S5 | API chính của cả 6 vai trò chạy được trên MySQL | Ma trận phân quyền (test plan mục 5) | Gọi 31 API GET bằng tài khoản từng vai trò (Chủ nhiệm khoa: vinh.lt, phuong.nh) | Tất cả 200 | Đạt | — |
| IT-18 | S2, S4, S5 | Phân quyền theo vai trò (không đổi dữ liệu) | Test plan mục 5; sprint5_backlog R1, R4b | GV thường xem đề tài chưa duyệt; CNBM xem lịch họp GV cùng / khác bộ môn; CNBM, giáo vụ, Chủ nhiệm khoa khác khoa gọi chốt / mở lại / mở khóa điểm; giáo vụ lưu hội đồng lẫn đồ án KHMT + KTMT | GV chỉ thấy đề tài chưa duyệt của mình; lịch họp bộ môn khác 403; các lệnh thao tác 403; `can_approve` chỉ đúng với Chủ nhiệm khoa của khoa hội đồng; hội đồng lẫn khoa bị chặn 400 | Đạt | **BUG-S2-04**, **BUG-S4-03**, **BUG-S5-02** |
| IT-19 | S5 | Mỗi hội đồng thuộc **đúng một khoa** (kể cả dữ liệu mẫu) | R4b; BUG-S5-04 | Đếm khoa của đồ án trong từng hội đồng có sẵn; chèn đồ án KHMT vào AIOT01 (KTMT); Chủ nhiệm khoa KTMT xem ATKGS01 | Mọi hội đồng đúng 1 khoa; trigger chặn "Một hội đồng chỉ gồm đồ án của một khoa"; ATKGS01 thuộc KTMT | Đạt | **BUG-S5-04** (Hùng) |

Ánh xạ sang tên hàm trong code: IT-01 `test_lock_after_three_wrong_passwords` · IT-02 `test_wrong_passwords_at_once_still_lock` · IT-03 `test_import_duplicates` · IT-04 `test_import_same_email_at_once` · IT-05 `test_registration_triggers` · IT-06 `test_two_accepts_on_one_slot_topic` · IT-07 `test_two_heads_assign_same_student_at_once` · IT-08 `test_two_groups_book_same_slot_at_once` · IT-09 `test_same_group_books_two_slots_at_once` · IT-10 `test_report_submit_at_once_and_file_roundtrip` · IT-11 `test_council_triggers` · IT-12 `test_grade_constraints` · IT-13 `test_two_councils_same_room_at_once` · IT-14 `test_two_councils_share_lecturer_at_once` · IT-15 `test_faculty_head_double_approve_at_once` · IT-16 `test_suggest_create_approve_reopen` · IT-17 `test_main_endpoints_per_role` · IT-18 `test_role_scope_on_mysql` · IT-19 `test_council_one_faculty`.

## 4. Lỗi tìm được (đều đã sửa ngày 13/12/2026)

Cả 4 lỗi **chỉ xảy ra khi thao tác đồng thời trên MySQL**, unit test SQLite không phát hiện được.

| Mã | Mức độ | Lỗi | Nguyên nhân | Sửa | Commit |
|---|---|---|---|---|---|
| BUG-S5-01 | Cao | Hai hội đồng trùng phòng, trùng giờ cùng được lưu | MySQL đọc dữ liệu theo "ảnh chụp" đầu giao dịch nên lượt thứ hai kiểm tra trùng trên dữ liệu cũ; trigger chỉ chặn trùng giảng viên | Khóa dòng phòng + giảng viên ngay đầu một giao dịch mới rồi mới kiểm tra (`defense.py`, `_lock_resources`) | `a609845` |
| BUG-S2-02 | Cao | Nhiều lần sai mật khẩu gửi cùng lúc chỉ đếm 1 lần, **không khóa tài khoản** (né được luật khóa 15 phút) | Đọc số lần sai → cộng 1 → ghi lại, các lượt song song ghi đè nhau | Cộng ngay trong câu `UPDATE` (`auth.py`) | `610580d` |
| BUG-S2-03 | Trung bình | Hai lượt nhập danh sách cùng email mới đồng thời → lỗi 500 | Lỗi trùng khóa của database không được bắt | Bắt lỗi trùng, báo `DUPLICATE_EMAIL` (`users.py`) | `610580d` |
| BUG-S4-02 | Trung bình | Hai bạn cùng nhóm đặt 2 slot khác nhau cùng lúc đều được (vi phạm Q14/R12) | Kiểm tra "đã có lịch sắp diễn ra" bằng câu đọc thường trên dữ liệu cũ | Khóa dòng đồ án + đọc có khóa trước khi kiểm tra (`meetings.py`) | `610580d` |

**Lỗi phân quyền tìm được khi rà nghiệp vụ vai trò CNBM (13/12/2026)** — sửa trên nhánh `feature/sprint-5`; IT-18 kiểm tra lại trên MySQL:

| Mã | Mức độ | Lỗi | Nguyên nhân | Sửa | Commit |
|---|---|---|---|---|---|
| BUG-S2-04 | Trung bình | Giảng viên, CNBM xem được đề tài **chưa duyệt** của mọi bộ môn (`GET /api/semesters/{id}/topics?include_unapproved=true`) | Chỉ kiểm tra vai trò, không lọc theo người đề xuất / bộ môn | GV chỉ thấy đề tài của mình, CNBM của bộ môn mình, giáo vụ / admin thấy tất cả (`semesters.py`) | `2c5a02b` |
| BUG-S4-03 | Thấp | CNBM xem được lịch họp của giảng viên **bộ môn khác** khi truyền `lecturer_id` | Nhánh có `lecturer_id` bỏ qua kiểm tra bộ môn | `lecturer_id` khác bộ môn → 403 (`meetings.py`) | `2c5a02b` |
| BUG-S5-02 | Cao (nghiệp vụ) | CNBM bất kỳ chốt / mở lại / mở khóa điểm được **mọi hội đồng**, kể cả hội đồng toàn đồ án bộ môn khác | Hội đồng gom theo chủ đề, gồm đồ án nhiều bộ môn (việc cấp khoa) nhưng giao cho vai trò cấp bộ môn | Thêm **2 khoa (KHMT, KTMT)** gắn với chủ đề đề tài; mỗi hội đồng một khoa; **Chủ nhiệm khoa** (giảng viên kiêm, mỗi khoa một người) chỉ chốt / mở lại / mở khóa điểm hội đồng khoa mình; CNBM chỉ xem | `7d416d7`, `6a5d4aa` |

## 5. Nhật ký chạy (bằng chứng)

Lần chạy: 13/12/2026 · nhánh này **gộp tạm với `feature/sprint-5` (`16c794a`)**, MySQL 8.4 + backend dựng mới từ dữ liệu mẫu · lệnh ở mục 2.
Unit test trên cùng bản gộp: 25/25 đạt.

> **Lưu ý thứ tự gộp PR:** IT-15, IT-16, IT-18, IT-19 cần bảng khoa, vai trò Chủ nhiệm khoa và trigger R4b (có ở `feature/sprint-5`). Chạy trên riêng nhánh này (chưa có code đó) thì 3 test này không đạt. Gộp `feature/sprint-5` vào `main` trước, rồi mới gộp nhánh này.

```
Sprint 3: thầy Ngọc bấm Nhận hai sinh viên cùng lúc vào đề tài 1 chỗ -> chỉ một người được nhận. ... ok
Sprint 5 (R8): hai giáo vụ cùng lưu hai hội đồng trùng phòng trùng giờ -> chỉ một hội đồng được lưu. ... ok
Sprint 5 (R8): hai hội đồng khác phòng, cùng giờ, chung một giảng viên, lưu cùng lúc -> chỉ một được lưu. ... ok
Sprint 5 (R9): Chủ nhiệm khoa bấm Chốt lịch hai lần cùng lúc (2 tab / bấm đúp) -> một lượt chốt, lượt kia 409. ... ok
test_suggest_create_approve_reopen (test_mysql.DefenseFlowTests.test_suggest_create_approve_reopen) ... ok
test_main_endpoints_per_role (test_mysql.EndpointSmokeTests.test_main_endpoints_per_role) ... ok
Phân quyền theo vai trò trên MySQL (commit 2c5a02b, 7d416d7): ... ok
PB-02: nhập danh sách — email trùng trong file và trùng tài khoản đã có bị báo lỗi, dòng hợp lệ vẫn nhập. ... ok
Hai quản trị nhập CÙNG LÚC hai file có chung một email mới -> chỉ tạo 1 tài khoản, file kia báo trùng (không lỗi 500). ... ok
PB-01: sai mật khẩu lần thứ 3 -> khóa 15 phút (423), kể cả nhập đúng sau đó. ... ok
Gửi 6 lần sai mật khẩu CÙNG LÚC (dò mật khẩu song song) -> tài khoản vẫn phải bị khóa. ... ok
PB-09: hai CNBM cùng lúc phân công một sinh viên vào đề tài bộ môn mình -> chỉ một người được. ... ok
S4.2: hai thành viên nộp báo cáo cùng mốc CÙNG LÚC -> chỉ 1 bản (không trùng số phiên bản); ... ok
S4.3 (Q14/R12): hai bạn CÙNG nhóm đặt hai slot khác nhau cùng lúc -> nhóm chỉ giữ tối đa 1 lịch sắp diễn ra. ... ok
S4.3: hai nhóm (đồ án 1 và 6, cùng GVHD) đặt CÙNG một slot cùng lúc -> chỉ một nhóm được. ... ok
R4b (BUG-S5-04): mọi hội đồng trong database (kể cả dữ liệu mẫu) thuộc đúng một khoa; trigger chặn xếp lẫn khoa. ... ok
test_council_triggers (test_mysql.TriggerTests.test_council_triggers) ... ok
test_grade_constraints (test_mysql.TriggerTests.test_grade_constraints) ... ok
test_registration_triggers (test_mysql.TriggerTests.test_registration_triggers) ... ok
----------------------------------------------------------------------
Ran 19 tests in 10.518s

OK
```

*Lần chạy sau (vd kiểm thử hồi quy trước khi nộp): chạy lại lệnh ở mục 2, dán kết quả vào `hoi-quy.md`.*
