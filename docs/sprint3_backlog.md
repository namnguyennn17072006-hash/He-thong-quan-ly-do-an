# Sprint 3 — Sprint Backlog: Quản lý danh sách đề tài theo học kỳ

**Sprint 3** (S3.1, S3.2, S3.3 + PB-09). Kế hoạch: 24/11 – 07/12/2026.
Nhánh: `feature/sprint-3` → gộp vào `main` qua **PR #3** (10/12/2026).

Chi tiết (không lặp lại ở đây):
- Công việc đã làm, quyết định Q1–Q12, API, giới hạn: [`sprint3_bao_cao_cong_viec.md`](sprint3_bao_cao_cong_viec.md)
- Luồng hoạt động, quy tắc R1–R13, kịch bản KB1–KB5, C1–C9, unit test: [`sprint3_luong_hoat_dong_va_kiem_thu.md`](sprint3_luong_hoat_dong_va_kiem_thu.md)

---

## 1. Mục tiêu sprint

1. Giảng viên **đề xuất đề tài** theo đợt; Chủ nhiệm bộ môn **duyệt / yêu cầu sửa / từ chối**.
2. Sinh viên **xem danh sách đề tài**, chọn và gửi **nguyện vọng 1–2–3**.
3. Giảng viên **xét nguyện vọng** (NV trên xét trước); nhận đủ chỗ thì nguyện vọng còn lại tự xử lý.
4. Sau hạn đăng ký, Chủ nhiệm bộ môn **phân công** sinh viên chưa có đề tài (PB-09).

## 2. Sprint backlog

Người làm ghi theo **thực tế** (kế hoạch ban đầu chưa gán người cho Sprint 3).

| Task | Nội dung | Người làm | Review | Trạng thái | Bằng chứng |
|---|---|---|---|:-:|---|
| S3.1 | API + giao diện đề xuất / sửa / xóa đề tài; CNBM duyệt (`my-topics.html`, `topic-review.html`) | Thiện | ……… | Xong | `92264ab` (PR #3) |
| S3.2 | Danh sách đề tài (tìm kiếm xếp hạng, lọc), giỏ nguyện vọng, gửi 1–3 NV kèm ghi chú (`topics.html`, `registration.html`) | Thiện | ……… | Xong | `92264ab` (PR #3) |
| S3.3 | Giảng viên xét nguyện vọng, NV trên xét trước, tự hủy / tự từ chối (`review-registrations.html`) | Thiện | ……… | Xong | `92264ab` (PR #3) |
| PB-09 | CNBM phân công sinh viên chưa có đề tài sau hạn đăng ký; giáo vụ chỉ xem (`assign.html`) | Thiện | ……… | Xong | `92264ab` (PR #3) |
| UI | Chỉnh giao diện trang đăng nhập, danh sách đề tài | Quốc Đạt, Thiện | Thiện | Xong | `2b48df0`, `a777471` (PR #3) |
| DATA | Dữ liệu mẫu: 7 giảng viên, 20 sinh viên, 26 đề tài, nguyện vọng đủ trạng thái | Thiện | ……… | Xong | `92264ab` |
| T1 | Unit test `test_sprint3.py` (6 test) | Thiện | ……… | Xong | `92264ab` |
| T2 | Kiểm thử giao diện + kịch bản E2E Sprint 3 (39 test case, 5 kịch bản, ảnh) | Hùng | Anousone | Xong (chờ gộp) | nhánh `test/sprint-3` (`aa8df10`) |
| T3 | Kiểm thử API Sprint 3 (đặc tả mở rộng 66 test case) | Anousone | Hùng | Đang làm | nhánh `anousone/kiem-thu-sprint-3` (`c951510`) |
| DOC | Báo cáo công việc + luồng hoạt động & kiểm thử | Thiện | ……… | Xong | `92264ab` |
| MERGE | Gộp `main` (Sprint 2 + sửa BUG-S2-01) vào Sprint 3, xử lý xung đột | Thiện | ……… | Xong | `6bb8eca` |

*Cột Review: điền tên người đã review PR #3 trên GitHub.*

## 3. Thay đổi sau Sprint 3 (làm ở Sprint 5)

- Đơn vị của CNBM ghi đúng là **bộ môn** (trước ghi "khoa"); thêm Bộ môn Khoa học dữ liệu.
- Đề tài có **chủ đề** (bắt buộc khi đề xuất); Danh sách đề tài lọc theo chủ đề.
- Kiểm thử hồi quy Sprint 3 sau các thay đổi trên: 6 unit test + 51 kiểm tra giao diện đều đạt (13/12/2026).

## 4. Định nghĩa hoàn thành (Definition of Done)

- [x] Chức năng S3.1–S3.3, PB-09 chạy trên Docker (MySQL 8.4 + trigger)
- [x] Unit test đạt
- [x] Tài liệu luồng hoạt động, quy tắc, kịch bản kiểm thử
- [x] Gộp vào `main` qua Pull Request có review
- [ ] Gộp kết quả kiểm thử của Hùng và Anousone vào `main`
