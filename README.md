# CSDL MySQL - Hệ thống quản lý đồ án tốt nghiệp (Sprint 1)

Cơ sở dữ liệu cho đặc tả `Dac_ta_Yeu_cau_Sprint1_v2.xlsx` (US1.1 -> US4.3, RBAC Matrix, User Flows),
chạy bằng MySQL 8.4 trong Docker. Gồm **32 bảng, 2 view, 4 trigger**.

## 1. Chạy nhanh

Cần Docker Desktop (hoặc Docker Engine + Compose v2).

```bash
cd thesis-db
cp .env.example .env        # tùy chọn; không có .env vẫn chạy bằng mật khẩu dev mặc định
docker compose up -d
docker compose logs -f mysql   # chờ tới khi thấy "ready for connections" (lần đầu ~30-60 giây)
docker compose ps              # STATUS = healthy là xong
```

Lần đầu khởi tạo, MySQL tự chạy 3 file trong `db/init/` theo thứ tự:

| File | Nội dung | Khi deploy thật |
|---|---|---|
| `01-schema.sql` | 32 bảng, view, trigger | giữ |
| `02-seed-reference.sql` | 5 vai trò + ma trận quyền (sinh từ sheet RBAC Matrix) | giữ |
| `03-seed-demo.sql` | tài khoản, đề tài, hội đồng, điểm... để dev/test | **xóa** |

### Kết nối

| | |
|---|---|
| Host / Port | `localhost` / `3306` |
| Database | `thesis_mgmt` |
| User / Password | `thesis_app` / `thesis_dev_pass` (root: `root_dev_pass`) |

```
JDBC     jdbc:mysql://localhost:3306/thesis_mgmt?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Ho_Chi_Minh
Node     mysql://thesis_app:thesis_dev_pass@localhost:3306/thesis_mgmt
Python   mysql+pymysql://thesis_app:thesis_dev_pass@localhost:3306/thesis_mgmt?charset=utf8mb4
```

Mở shell MySQL: `docker compose exec mysql mysql -uthesis_app -pthesis_dev_pass thesis_mgmt`

Giao diện web: `docker compose --profile tools up -d` rồi mở http://localhost:8081
(System `MySQL`, Server `mysql`, user/password như trên).

### Các lệnh hay dùng

```bash
docker compose down            # tắt, GIỮ dữ liệu
docker compose down -v         # tắt và XÓA dữ liệu -> lần up sau nạp lại schema + seed từ đầu
docker compose exec mysql mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" thesis_mgmt > backup.sql   # sao lưu
```

> Script trong `db/init/` **chỉ chạy khi volume còn trống**. Sửa schema xong muốn áp dụng lại: `docker compose down -v && docker compose up -d`.
> Khi nhóm đã có dữ liệu thật hoặc backend dùng công cụ migration (Flyway/Liquibase/Prisma/Alembic...), hãy chuyển `01-schema.sql` thành migration đầu tiên và sửa schema bằng migration mới.

## 2. Tài khoản demo

Mật khẩu chung: **`Password@123`** (lưu dạng bcrypt).

| Email | Vai trò |
|---|---|
| `admin@demo.edu.vn` | System Admin |
| `an.tran@demo.edu.vn` | Giảng viên + Chủ nhiệm bộ môn |
| `binh.le@demo.edu.vn` | Giảng viên (GVHD của đồ án demo) |
| `cuong.pham@demo.edu.vn`, `dung.vu@demo.edu.vn`, `em.hoang@demo.edu.vn` | Giảng viên |
| `ha.nguyen@demo.edu.vn` | Giáo vụ Khoa |
| `sv01@sis.demo.edu.vn` ... `sv04@sis.demo.edu.vn` | Sinh viên |

Dữ liệu demo gồm: 2 học kỳ, 5 đề tài (đủ các trạng thái), 1 đồ án nhóm 2 SV, mốc tiến độ, task, báo cáo có file + link,
3 slot lịch họp, 1 hội đồng bảo vệ, barem mẫu và 2 phiếu điểm.

## 3. Bảng ứng với từng User Story

| Story | Bảng chính | Ràng buộc DB đã cài |
|---|---|---|
| US1.1 Đăng nhập | `users`, `roles`, `user_roles`, `role_permissions` | `failed_login_count`, `locked_until` (khóa 15 phút sau 3 lần sai - logic ở backend) |
| US1.2 Import user | `user_import_batches`, `user_import_errors`, `student_profiles`, `lecturer_profiles` | email, mã SV, mã GV unique; `must_change_password` |
| US2.1 Tạo đề tài | `topics` | mặc định `PENDING_APPROVAL`, `max_students >= 1` |
| US2.2 Duyệt đề tài | `topic_reviews` | từ chối/yêu cầu sửa **bắt buộc có lý do** |
| US2.3 Đăng ký đồ án | `topic_registrations`, `v_topic_availability` | 1 SV tối đa 1 yêu cầu `PENDING`; trigger chặn khi đề tài chưa duyệt hoặc đã đủ SV |
| US3.1 Giao task | `project_milestones`, `tasks`, `notifications` | task chỉ giao cho SV thuộc nhóm; milestone có loại `WEEKLY/MONTHLY/CUSTOM` |
| US3.2 Báo cáo tiến độ | `progress_reports`, `report_attachments` | file PDF/DOCX <= 20MB hoặc link http(s); hỗ trợ nộp lại theo `version_no` |
| US3.3 Lịch họp | `meeting_slots`, `rooms` | slot `BOOKED` bắt buộc có nhóm + người đặt; slot OFFLINE phải có phòng; chỉ nhóm của GV đó mới đặt được |
| US4.1 Tổ chức hội đồng | `defense_councils`, `council_members`, `defense_sessions` | 1 Chủ tịch + 1 Thư ký / hội đồng; trigger chặn GV trùng giờ, phản biện trùng GVHD |
| US4.2 Xem lịch bảo vệ | các bảng trên + `rooms.layout_image_url` | |
| US4.3 Chấm điểm | `grade_rubrics`, `rubric_criteria`, `grades`, `grade_details`, `v_student_final_scores` | điểm 0-10; mỗi người chấm 1 phiếu / SV / vai trò |

Quan hệ tổng thể xem `docs/erd.png` hoặc `docs/ERD.md`.

Không thuộc DB (làm ở backend): gửi email mật khẩu mặc định, phát JWT, tạo link Google Meet/Teams, thông báo realtime,
đồng hồ đếm ngược trước buổi bảo vệ.

## 4. Những điểm nhóm cần chốt

1. **Đăng ký đề tài: 1 yêu cầu chờ duyệt hay nguyện vọng 1-2-3?** Đặc tả US2.3 ghi "tối đa 1 đề tài chờ duyệt cùng lúc", còn góp ý của cô là sinh viên đăng ký theo nguyện vọng 1-2-3.
   Schema đang làm đúng đặc tả. Nếu theo cô: `ALTER TABLE topic_registrations DROP INDEX uq_reg_one_pending_per_student;` rồi dùng cột `preference_rank` (1-3, đã có sẵn).
2. **Công thức điểm tổng kết.** Barem và trọng số trong seed là dữ liệu mẫu. View `v_student_final_scores` đang lấy trung bình
   điểm từng vai trò (hướng dẫn, phản biện, hội đồng) rồi gộp theo `grade_rubrics.weight` (mặc định 1:1:1). Sửa `weight` và barem theo quy chế của khoa.
3. **Trigger chỉ là lớp chặn cuối.** Backend vẫn nên kiểm tra trước để trả lỗi thân thiện và đặt thao tác trong transaction
   (trigger kiểm tra lúc INSERT/duyệt; nếu sửa giờ hội đồng sau khi đã xếp người thì backend phải kiểm tra lại).
4. **Email `.edu`:** DB chỉ bắt unique; kiểm tra định dạng đuôi email ở backend.
5. **Token:** JWT stateless nên chưa có bảng refresh token; thêm khi backend cần thu hồi token.

## 5. Quy ước

- Bảng `snake_case` số nhiều; khóa chính `id BIGINT UNSIGNED`; trạng thái là `ENUM` IN HOA tiếng Anh.
- Giờ lưu `DATETIME` theo múi giờ Việt Nam (+07:00, cấu hình sẵn trong compose).
- Khóa ngoại ghép (vd `(project_id, period_id)`) để DB tự chặn dữ liệu lệch đợt / lệch nhóm.
- Chưa xóa mềm; xóa cứng chỉ cascade ở các bảng con thuần túy (tệp đính kèm, chi tiết điểm, thành viên hội đồng...).
