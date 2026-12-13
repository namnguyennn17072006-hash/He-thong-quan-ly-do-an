# Báo cáo kết quả kiểm thử Sprint 5

- **Đối tượng kiểm thử:** Hệ thống Quản lý Đồ án Tốt nghiệp — nhánh `main` (commit `131c935`, đã gộp PR #10 `feature/sprint-5` và PR #11 `test/test-plan-integration`)
- **Tài liệu tham chiếu:** [`docs/sprint5_backlog.md`](sprint5_backlog.md) (mục 9 & mục 10), [`docs/test/test-plan.md`](test/test-plan.md), [`docs/test/integration-test.md`](test/integration-test.md)
- **Ngày cập nhật:** 13/12/2026
- **Môi trường chạy:** Docker Compose (`mysql:8.4` + `thesis-mgmt-backend`, `http://localhost:8000`) dựng mới từ volume sạch (`docker compose down -v && docker compose up -d --build`) nạp schema và dữ liệu mẫu từ [`database/db/init/01-schema.sql`](../database/db/init/01-schema.sql) và [`database/db/init/03-seed-demo.sql`](../database/db/init/03-seed-demo.sql).

---

## 1. Tổng hợp kết quả trên `main` (`131c935`)

| Hạng mục | Phạm vi | Kết quả | Ghi chú |
| --- | --- | --- | --- |
| Unit test backend (`backend/tests`) | 25 test (Sprint 2–5, gồm 8 test Sprint 5) | **25/25 Đạt** | Chạy qua `unittest` trong container `thesis_backend` (`123.990s`) |
| Integration test MySQL (`backend/integration_tests`) | 19 test (IT-01..IT-19, Sprint 2–5) | **19/19 Đạt** | Chạy trên MySQL 8.4 + backend thật (`21.271s`) |
| Kiểm tra API các lỗi đã sửa (`BUG-S5-03`, `BUG-S5-04`) | `GET /api/councils/1/scores` (`vinh.lt@demo.edu.vn`) | **Đạt** | `ATKGS01` thuộc đúng khoa `KTMT`; `can_finalize = False` khi `complete = False` |
| Kịch bản giao diện (`KB-S5-01`..`KB-S5-05`) & trường hợp bị chặn (`C1`–`C11`) | Đã chạy trước đó trên `feature/sprint-5` (`0a72bd1`) | **Tham khảo mục 4–5** | Hai lỗi phát hiện ở lần chạy đó (`BUG-S5-03`, `BUG-S5-04`) đã được sửa ở commit `16c794a` trên `main` |

---

## 2. Chi tiết Unit test (`backend/tests`)

Lệnh thực thi:
```bash
docker compose exec -T backend python -m unittest discover -s tests -v
```
Kết quả: **Ran 25 tests in 123.990s — OK**.

Trong đó, 8 test Sprint 5 tại [`backend/tests/test_sprint5.py`](../backend/tests/test_sprint5.py) đều đạt:
- `test_approve_reopen_cancel_and_visibility` — **Đạt**
- `test_council_rules_and_schedule` — **Đạt**
- `test_faculty_head_scope_and_head_of_dept_only_views` — **Đạt**
- `test_grading_finalize_and_unlock` — **Đạt**
- `test_grading_list_for_lecturer` — **Đạt**
- `test_options_and_suggest` — **Đạt**
- `test_schedule_conflicts` — **Đạt**
- `test_topic_theme_in_sprint3` — **Đạt**

17 unit test hồi quy của Sprint 2–4 (`test_api.py`, `test_sprint3.py`, `test_sprint4.py`) đều đạt (**17/17 Đạt**).

---

## 3. Chi tiết Integration test trên MySQL (`backend/integration_tests`)

Lệnh thực thi:
```bash
docker compose exec -T backend python -m unittest discover -s integration_tests -v
```
Kết quả: **Ran 19 tests in 21.271s — OK** (chi tiết đặc tả từng ca xem tại [`docs/test/integration-test.md`](test/integration-test.md)).

### Các test case thuộc Sprint 5 và hồi quy liên quan:
| Hàm test (`test_mysql.py`) | Mã IT | Nội dung kiểm tra | Kết quả |
| --- | --- | --- | --- |
| `test_council_triggers` | IT-11 | Trigger hội đồng: trùng giờ thành viên, phản biện trùng lượt, phản biện = GVHD, chủ tịch thứ hai | **Đạt** |
| `test_grade_constraints` | IT-12 | Ràng buộc phiếu điểm: barem khác đợt, điểm ngoài khoảng `0..10` (`chk_grades_score`) | **Đạt** |
| `test_two_councils_same_room_at_once` | IT-13 | Hai giáo vụ lưu 2 hội đồng trùng phòng, trùng giờ đồng thời (`BUG-S5-01`) | **Đạt** |
| `test_two_councils_share_lecturer_at_once` | IT-14 | Hai hội đồng khác phòng, cùng giờ, chung giảng viên lưu đồng thời | **Đạt** |
| `test_faculty_head_double_approve_at_once` | IT-15 | Chủ nhiệm khoa bấm chốt lịch 2 lần cùng lúc (1 thành công, 1 trả `409`) | **Đạt** |
| `test_suggest_create_approve_reopen` | IT-16 | Luồng gợi ý → tạo hội đồng → thông báo đúng Chủ nhiệm khoa → chốt lịch → SV thấy lịch → mở lại | **Đạt** |
| `test_main_endpoints_per_role` | IT-17 | Smoke test 31 API `GET` chính của cả 6 vai trò trên MySQL | **Đạt** |
| `test_role_scope_on_mysql` | IT-18 | Phân quyền theo bộ môn/khoa, chặn hội đồng lẫn khoa (`BUG-S2-04`, `BUG-S4-03`, `BUG-S5-02`) | **Đạt** |
| `test_council_one_faculty` | IT-19 | Mỗi hội đồng (kể cả dữ liệu mẫu `ATKGS01`) thuộc đúng 1 khoa; trigger chặn xếp lẫn khoa (`BUG-S5-04`) | **Đạt** |

Các test case Sprint 2–4 còn lại (`IT-01`..`IT-10`: khóa tài khoản đồng thời, nhập danh sách trùng email, trigger/đồng thời đăng ký & phân công đề tài, đặt lịch họp, nộp báo cáo + file thật) đều đạt (**10/10 Đạt**).

---

## 4. Xác minh các lỗi đã phát hiện & khắc phục

Trong đợt kiểm thử giao diện/API trước đó trên nhánh `feature/sprint-5` (`0a72bd1`), đã ghi nhận 2 vấn đề và đều đã được sửa ở commit `16c794a` trên `main`:

1. **`BUG-S5-04` — Hội đồng mẫu `ATKGS01` lẫn khoa (khiến Chủ nhiệm khoa không mở khóa điểm được ở `KB-S5-04.1`):**
   - **Đã sửa:** Cập nhật [`database/db/init/03-seed-demo.sql`](../database/db/init/03-seed-demo.sql) đưa toàn bộ đề tài trong `ATKGS01` về cùng khoa `KTMT` và bổ sung kiểm tra R4b vào trigger `trg_defense_sessions_bi` / `trg_defense_sessions_bu` trong [`database/db/init/01-schema.sql`](../database/db/init/01-schema.sql).
   - **Xác minh trên `main` (`131c935`):** Gọi `GET /api/councils/1/scores` bằng tài khoản `vinh.lt@demo.edu.vn` trả về `council.faculty = {'id': 2, 'code': 'KTMT', 'name': 'Khoa Kỹ thuật Máy tính'}` (không còn `None`); đồng thời `IT-19` (`test_council_one_faculty`) trên MySQL đạt.

2. **`BUG-S5-03` — Nút `Chốt điểm` vẫn hiển thị khi còn sinh viên thiếu điểm (`KB-S5-03.2`):**
   - **Đã sửa:** [`backend/app/api/routes/defense.py`](../backend/app/api/routes/defense.py) chỉ trả `can_finalize = True` khi đủ 3 đầu điểm (`complete == True`).
   - **Xác minh trên `main` (`131c935`):** `GET /api/councils/1/scores` khi `complete = False` trả về `can_finalize = False`; unit test `test_grading_finalize_and_unlock` kiểm cả hai trạng thái thiếu điểm và đủ điểm đều đạt.

---

## 5. Tham chiếu kết quả kiểm thử giao diện & trường hợp bị chặn (đợt chạy trước trên `0a72bd1`)

Các kịch bản giao diện (`KB-S5-01`..`KB-S5-05`) và trường hợp bị chặn (`C1`–`C11`) đã được kiểm tra bằng Chrome headless (`playwright-core`) và API trên nhánh `feature/sprint-5` (`0a72bd1`):

- **`KB-S5-01` (Giáo vụ tạo hội đồng):** 8/8 bước đạt (lọc đồ án đủ điều kiện, giới hạn ngày mốc bảo vệ, dời giờ qua nghỉ trưa `13:30`, đánh dấu GVHD, gợi ý thành viên/phản biện, lưu nháp `BLOCKCHAIN01`, hiển thị bận khi trùng giờ).
- **`KB-S5-02` (Chủ nhiệm khoa chốt lịch, SV/GV xem lịch):** 3/3 bước đạt.
- **`KB-S5-03` (Chấm điểm & chốt điểm):** 6/7 bước đạt; sai khác tại bước 2 (`BUG-S5-03`) đã được sửa ở `16c794a`.
- **`KB-S5-04` (Chủ nhiệm khoa mở lại / mở khóa điểm, giáo vụ hủy, CNBM chỉ xem):** 3/4 bước đạt; bước 1 (`BUG-S5-04`) đã được sửa ở `16c794a`.
- **`KB-S5-05` (Trang Tổng quan các vai trò):** 4/4 bước đạt.
- **Trường hợp bị chặn (`C1`–`C11`):** 10/10 trường hợp đã kiểm (`C1`–`C8`, `C10`, `C11`) đều bị chặn đúng quy tắc (`400`/`403`/`409` hoặc thông báo trên UI); `C9` chưa kiểm do phụ thuộc trạng thái mở mốc đề xuất đề tài.

---

## 6. Kết luận

Trên nhánh `main` (`131c935`), toàn bộ **25/25 unit test** và **19/19 integration test trên MySQL 8.4** đều đạt; 2 lỗi phát hiện từ đợt test giao diện trước (`BUG-S5-03`, `BUG-S5-04`) đã được khắc phục và xác minh lại qua API/MySQL trigger.
