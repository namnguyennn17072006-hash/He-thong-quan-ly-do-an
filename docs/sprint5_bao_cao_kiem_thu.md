# Báo cáo kết quả kiểm thử Sprint 5

- **Đối tượng kiểm thử:** Hệ thống Quản lý Đồ án Tốt nghiệp — nhánh `feature/sprint-5` (commit `0a72bd1`)
- **Tài liệu tham chiếu:** [`docs/sprint5_backlog.md`](sprint5_backlog.md) (mục 9 & mục 10)
- **Ngày thực hiện:** 13/12/2026
- **Môi trường chạy:** Docker Compose (`mysql:8.4` + `thesis-mgmt-backend`, `http://localhost:8000`) được build mới với volume DB sạch từ `database/db/init/03-seed-demo.sql`; trình duyệt kiểm thử giao diện là Chrome headless qua `playwright-core`.

---

## 1. Tổng hợp kết quả

| Hạng mục | Phạm vi | Kết quả | Ghi chú |
| --- | --- | --- | --- |
| Unit test backend (`backend/tests`) | 25 test (Sprint 2–5) | **25/25 đạt** | Chạy qua `unittest` trong container `thesis_backend` |
| Integration test MySQL (`backend/integration_tests`) | 9 test (theo tài liệu) | **Không chạy được** | Thư mục `backend/integration_tests` không tồn tại trên nhánh `feature/sprint-5` |
| Kịch bản giao diện `KB-S5-01` | 8 bước | **8/8 đạt** | Giáo vụ tạo hội đồng `BLOCKCHAIN01` |
| Kịch bản giao diện `KB-S5-02` | 3 bước | **3/3 đạt** | Chủ nhiệm khoa KTMT chốt lịch `AIOT01`, SV/GV xem lịch |
| Kịch bản giao diện `KB-S5-03` | 7 bước | **6/7 đạt, 1 sai khác nhỏ** | Bước 2 vẫn hiện nút **Chốt điểm** khi còn 1 SV thiếu điểm |
| Kịch bản giao diện `KB-S5-04` | 4 bước (`1, 2, 2b, 3`) | **3/4 đạt, 1 không đạt** | Bước 1 (`vinh.lt` mở khóa điểm `ATKGS01`) không có nút **Mở khóa điểm** do lỗi dữ liệu mẫu |
| Kịch bản giao diện `KB-S5-05` | 4 bước | **4/4 đạt** | Trang Tổng quan của giáo vụ, giảng viên, chủ tịch HĐ, sinh viên |
| Trường hợp bị chặn (`C1`–`C11`) | 10/11 trường hợp đã kiểm | **10/10 bị chặn đúng** | `C6`, `C8` kiểm qua UI; `C1`–`C5`, `C7`, `C10`, `C11` kiểm qua API; `C9` chưa kiểm |

---

## 2. Chi tiết Unit test & Integration test

### 2.1. Unit test backend (`backend/tests`)
Lệnh thực thi:
```bash
docker compose exec -T backend python -m unittest discover -s tests -v
```
Kết quả: **Ran 25 tests in 129.439s — OK**, bao gồm toàn bộ 8 test Sprint 5 trong [`backend/tests/test_sprint5.py`](../backend/tests/test_sprint5.py):
- `test_approve_reopen_cancel_and_visibility` — Đạt
- `test_council_rules_and_schedule` — Đạt
- `test_faculty_head_scope_and_head_of_dept_only_views` — Đạt
- `test_grading_finalize_and_unlock` — Đạt
- `test_grading_list_for_lecturer` — Đạt
- `test_options_and_suggest` — Đạt
- `test_schedule_conflicts` — Đạt
- `test_topic_theme_in_sprint3` — Đạt

### 2.2. Integration test MySQL (`backend/integration_tests`)
Lệnh theo tài liệu:
```bash
docker compose exec -T backend python -m unittest discover -s integration_tests -v
```
Kết quả: `ImportError: Start directory is not importable: 'integration_tests'` do thư mục `backend/integration_tests` chưa có trong mã nguồn nhánh `feature/sprint-5`.

---

## 3. Chi tiết kịch bản kiểm thử giao diện

### 3.1. `KB-S5-01` — Giáo vụ tạo hội đồng (`ha.nguyen@demo.edu.vn`)
| Bước | Kết quả | Quan sát thực tế |
| --- | --- | --- |
| 1 | **Đạt** | Thấy `ATKGS01` (Đã chốt lịch), `AIOT01` (Nháp) và thông tin `14 đồ án đủ điều kiện chưa có lịch`. |
| 2 | **Đạt** | Form tạo hội đồng giới hạn ô ngày `min="2027-01-05"`, `max="2027-01-09"`. |
| 3 | **Đạt** | Chọn chủ đề Blockchain và bấm **Chọn tất cả**, giờ xem trước dời qua nghỉ trưa sang `13:30`, mã tự điền `BLOCKCHAIN01`. |
| 4 | **Đạt** | Danh sách thành viên đánh dấu mờ `GVHD đồ án trong hội đồng` đối với các GVHD liên quan. |
| 5 | **Đạt** | Tìm `ngoc` chọn **Trần Nguyên Ngọc** (Chủ tịch), hiển thị `Rảnh 08:00–17:00`. |
| 6 | **Đạt** | Bấm **Gợi ý thành viên & phản biện** điền đủ thành viên & phản biện, giữ nguyên Chủ tịch Trần Nguyên Ngọc. |
| 7 | **Đạt** | Bấm **Lưu nháp**, hội đồng `BLOCKCHAIN01` xuất hiện trong danh sách. |
| 8 | **Đạt** | Tạo hội đồng khác ngày `06/01/2027`, thành viên `ATKGS01` hiển thị `Bận 08:00–11:40 · ATKGS01`. |

### 3.2. `KB-S5-02` — Chủ nhiệm khoa chốt lịch, SV & GV thấy lịch
| Bước | Tài khoản | Kết quả | Quan sát thực tế |
| --- | --- | --- | --- |
| 1 | `vinh.lt@demo.edu.vn` (Chủ nhiệm khoa) | **Đạt** | Tổng quan có `AIOT01` chờ chốt; vào tab **Nháp** → chốt lịch `AIOT01` thành công. |
| 2 | `hang.pt224297@sis.demo.edu.vn` | **Đạt** | Trang **Lịch bảo vệ** hiển thị `AIOT01`, phòng `D9-301`, GV phản biện `Nguyễn Thị Hoàng Lan`. |
| 3 | `duc.tv@demo.edu.vn` (Giảng viên) | **Đạt** | Trang **Lịch bảo vệ** hiển thị `ATKGS01` và `AIOT01` với vai trò `Chủ tịch`. |

### 3.3. `KB-S5-03` — Chấm điểm và chủ tịch chốt điểm
| Bước | Tài khoản | Kết quả | Quan sát thực tế |
| --- | --- | --- | --- |
| 1 | `chau.lm224265@sis.demo.edu.vn` | **Đạt** | Trang **Lịch bảo vệ** thấy `ATKGS01` và thông báo điểm hiển thị sau khi Chủ tịch chốt điểm. |
| 2 | `ngoc.tn@demo.edu.vn` (Giảng viên) | **Sai khác nhỏ** | Bảng điểm `ATKGS01` hiển thị đúng thông báo còn 1 SV chưa đủ 3 đầu điểm, **nhưng vẫn hiển thị nút `Chốt điểm`** trong hộp thoại (trái với mô tả "không có nút Chốt điểm"). |
| 3 | `lan.nth@demo.edu.vn` | **Đạt** | Tab **Điểm bảo vệ** → chấm `7.6` cho Lê Minh Châu và gửi điểm thành công. |
| 4 | `duc.tv@demo.edu.vn` (Giảng viên) | **Đạt** | Tab **Điểm phản biện** → gửi điểm cho Lê Minh Châu, trạng thái đổi sang `Đã gửi`. |
| 5 | `ngoc.tn@demo.edu.vn` (Giảng viên) | **Đạt** | Bảng điểm `ATKGS01` → **Chốt điểm** thành công, hiển thị điểm tổng kết (ví dụ `7.9`, `7.3`). |
| 6 | `chau.lm224265@sis.demo.edu.vn` | **Đạt** | Trang **Lịch bảo vệ** hiển thị `Điểm đồ án` là `7.3`. |
| 7 | `lan.nth@demo.edu.vn` | **Đạt** | Tab **Điểm bảo vệ** hiển thị trạng thái `Đã chốt`. |

### 3.4. `KB-S5-04` — Chủ nhiệm khoa mở lại / mở khóa, giáo vụ hủy; CNBM chỉ xem
| Bước | Tài khoản | Kết quả | Quan sát thực tế |
| --- | --- | --- | --- |
| 1 | `vinh.lt@demo.edu.vn` (Chủ nhiệm khoa) | **Không đạt** | Mở bảng điểm `ATKGS01` ở tab **Đã chốt điểm** chỉ thấy nút `Đóng`, **không có nút `Mở khóa điểm`** (`can_unlock: False`, `faculty: None` từ API `/api/councils/1/scores`). |
| 2 | `phuong.nh@demo.edu.vn` (Chủ nhiệm khoa) | **Đạt** | Chốt lịch rồi mở lại `BLOCKCHAIN01` về Nháp thành công. |
| 2b | `duc.tv@demo.edu.vn` (Chủ nhiệm bộ môn) | **Đạt** | Xem được hội đồng nhưng không có nút `Chốt lịch`, `Mở lại`, `Mở khóa điểm`. |
| 3 | `ha.nguyen@demo.edu.vn` | **Đạt** | Hủy `BLOCKCHAIN01` thành công, số đồ án đủ điều kiện chưa có lịch trở lại `14`. |

### 3.5. `KB-S5-05` — Trang Tổng quan
| Bước | Tài khoản | Kết quả | Quan sát thực tế |
| --- | --- | --- | --- |
| 1 | `ha.nguyen@demo.edu.vn` | **Đạt** | Hiển thị khối `Bảo vệ đồ án`. |
| 2 | `lan.nth@demo.edu.vn` | **Đạt** | Hiển thị phiếu điểm chưa gửi và `Lịch bảo vệ`. |
| 3 | `ngoc.tn@demo.edu.vn` (Giảng viên) | **Đạt** | Hiển thị khối Chủ tịch hội đồng `ATKGS01`. |
| 4 | `chau.lm224265@sis.demo.edu.vn` | **Đạt** | Hiển thị lịch bảo vệ và điểm đồ án `7.3` sau khi chốt điểm. |

---

## 4. Kiểm tra các trường hợp bị chặn (`C1`–`C11`)

| Mã | Kênh kiểm | Kết quả | Phản hồi thực tế |
| --- | --- | --- | --- |
| `C1` | API `POST /api/councils` | **Đạt (400)** | `Hội đồng cần từ 3 đến 5 thành viên` |
| `C2` | API `POST /api/councils` | **Đạt (409)** | `Phòng D6-101 đã được hội đồng ATKGS01 dùng trong khung giờ này` |
| `C3` | API `POST /api/councils` | **Đạt (400)** | `Không đủ thời gian cho 2 đồ án: lượt thứ 2 kết thúc lúc 14:10, sau giờ kết thúc hội đồng (13:50)...` |
| `C4` | API `POST /api/councils` | **Đạt (400)** | `Hội đồng phải nằm trong mốc bảo vệ (05/01/2027 – 09/01/2027)` |
| `C5` | API `POST /api/councils` | **Đạt (400)** | `Trần Vĩnh Đức là GV hướng dẫn đồ án "Xây dựng hệ thống kí số dựa trên cơ sở PKI" nên không được ngồi hội đồng này` |
| `C6` | Giao diện (`/councils.html`, `/grading.html`) | **Đạt** | Tài khoản sinh viên thấy thông báo không có quyền xem trang. |
| `C7` | API `PUT /api/grading` | **Đạt (409)** | `Điểm của hội đồng đã được chốt, không sửa được` |
| `C8` | Giao diện (`/grading.html`) | **Đạt** | Nhập điểm `11` hiển thị lỗi `0 đến 10`. |
| `C9` | — | **Chưa kiểm** | Phụ thuộc trạng thái mở mốc đề xuất đề tài. |
| `C10` | API `POST /api/councils` | **Đạt (400)** | `Một hội đồng chỉ gồm đồ án của một khoa (đang lẫn Khoa Khoa học Máy tính và Khoa Kỹ thuật Máy tính)...` |
| `C11` | Giao diện + API `POST /api/councils/{id}/reopen` | **Đạt (403)** | `phuong.nh` không thấy nút thao tác trên `AIOT01`; gọi API trả về `403: Hội đồng không thuộc khoa bạn phụ trách`. |

---

## 5. Vấn đề phát hiện & nguyên nhân

1. **Lỗi dữ liệu mẫu hội đồng `ATKGS01` khiến Chủ nhiệm khoa không mở khóa điểm được (`KB-S5-04.1`):**
   - **Nguyên nhân:** Trong [`database/db/init/03-seed-demo.sql`](../database/db/init/03-seed-demo.sql), hội đồng `ATKGS01` có 4 đồ án: 1 đề tài thuộc khoa `KHMT` (`Hệ thống quản lý và theo dõi đồ án tốt nghiệp`) và 3 đề tài thuộc khoa `KTMT`. Khi `_council_faculty` trong [`backend/app/api/routes/defense.py`](../backend/app/api/routes/defense.py#L193-L199) kiểm tra `len(found) != 1`, hàm trả về `None`, làm `can_unlock = False` với mọi Chủ nhiệm khoa.
   - **Khắc phục đề xuất:** Gán lại `theme_id` của đề tài trong `ATKGS01` (hoặc thay đồ án KHMT khỏi `ATKGS01`) trong `03-seed-demo.sql` để toàn bộ đồ án của `ATKGS01` thuộc khoa `KTMT`.

2. **Nút `Chốt điểm` vẫn hiển thị khi còn sinh viên thiếu điểm (`KB-S5-03.2`):**
   - **Nguyên nhân:** Trong [`backend/app/api/routes/defense.py`](../backend/app/api/routes/defense.py#L241), `can_finalize` chỉ kiểm tra trạng thái `APPROVED` và vai trò Chủ tịch (`chair["lecturer_id"] == user["id"]`), chưa kiểm tra điều kiện đủ 3 đầu điểm (`missing == 0`).
   - **Khắc phục đề xuất:** Nếu muốn khớp hoàn toàn với kịch bản `KB-S5-03.2` ("không có nút Chốt điểm"), chỉ bật `can_finalize` (hoặc ẩn nút ở [`frontend/js/defense-ui.js`](../frontend/js/defense-ui.js#L95)) khi `complete == True`.
