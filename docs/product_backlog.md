# Product Backlog — Hệ thống Quản lý Đồ án Tốt nghiệp

> **Đầu mục quản lý dự án (2):** Danh sách toàn bộ hạng mục công việc (*Product Backlog Items — PBI*) của **Hệ thống Quản lý Đồ án Tốt nghiệp** qua 6 Epic và 5 Sprint, được đồng bộ với [`product_vision.md`](product_vision.md), [`user_stories.md`](user_stories.md), [`Dac_ta_Yeu_cau_Sprint1_v2.xlsx`](Dac_ta_Yeu_cau_Sprint1_v2.xlsx), mã nguồn thực tế (`backend/`, `frontend/`, `database/`) và các quyết định nghiệp vụ đã chốt ở Sprint 3 & Sprint 4.

---

## 1. Phạm vi & Tổng quan các Epic

| Mã Epic | Tên Epic | Mục tiêu Vision | Sprint triển khai | Trạng thái |
|---|---|---|---|:-:|
| **EP1** | Xác thực, Tài khoản & Phân quyền (RBAC) | VIS-01 | Sprint 2 | Hoàn thành |
| **EP2** | Quản lý Học kỳ, Đợt đồ án & Lưu trữ | VIS-02 | Sprint 2 | Hoàn thành |
| **EP3** | Đề xuất, Duyệt, Đăng ký Nguyện vọng 1–3 & Phân công Đề tài | VIS-03, VIS-04 | Sprint 3 | Hoàn thành |
| **EP4** | Trang Tổng quan (Dashboard) & Thông báo Hệ thống | VIS-05 | Sprint 2–4 | Hoàn thành |
| **EP5** | Quản lý Tiến độ Đồ án, Báo cáo & Lịch họp Hướng dẫn | VIS-06, VIS-07 | Sprint 4 | Hoàn thành |
| **EP6** | Tổ chức Hội đồng Bảo vệ & Chấm điểm Tổng kết | VIS-08 | Sprint 5 | Hoàn thành |

### Ma trận Vai trò & Quyền hạn (RBAC Summary)

| Vai trò (`roles.code`) | Tên hiển thị | Phạm vi chức năng chính toàn hệ thống |
|---|---|---|
| `STUDENT` | Sinh viên | Xem đề tài đã duyệt, đăng ký 1–3 nguyện vọng, theo dõi kết quả, cập nhật trạng thái task, nộp/nộp lại báo cáo tiến độ & cuối kỳ, đặt/hủy lịch họp 1-1, xem lịch bảo vệ, xem điểm và tra cứu học kỳ cũ (ẩn điểm). |
| `LECTURER` | Giảng viên | Đề xuất/sửa/xóa đề tài, xét duyệt nguyện vọng sinh viên, lập mốc tiến độ & giao task, duyệt/yêu cầu sửa báo cáo, mở khung giờ họp 30 phút, tham gia hướng dẫn/phản biện/hội đồng và chấm điểm. |
| `HEAD_OF_DEPT` | Chủ nhiệm bộ môn | Làm việc trong **bộ môn mình** (bộ môn của giảng viên ra đề): duyệt/yêu cầu sửa/từ chối đề tài, phân công sinh viên toàn trường chưa có đề tài vào chỗ trống của bộ môn sau mốc đăng ký, xem tiến độ/báo cáo của bộ môn. Hội đồng bảo vệ: chỉ xem. |
| `HEAD_OF_FACULTY` | Chủ nhiệm khoa *(Sprint 5)* | Giảng viên kiêm, mỗi khoa (KHMT, KTMT) một người. **Khoa gắn với chủ đề đề tài**; chốt lịch / mở lại hội đồng bảo vệ và mở khóa điểm đã chốt của khoa mình. |
| `ACADEMIC_STAFF` | Giáo vụ Khoa | Một người chung cho 2 khoa. Quản lý học kỳ, đợt đồ án và 4 mốc thời gian; theo dõi sinh viên chưa có đề tài và tiến độ toàn đợt (chỉ xem); lập / sửa / hủy hội đồng bảo vệ, xếp đồ án đủ điều kiện và chọn GV phản biện. |
| `ADMIN` | Quản trị hệ thống | Quản lý tài khoản (thêm, sửa, mở khóa, vô hiệu hóa/kích hoạt), gán đa vai trò RBAC, nhập hàng loạt từ Excel/CSV và cấu hình học kỳ khi cần. |

---

## 2. Danh sách Product Backlog toàn hệ thống (`PB-01` – `PB-20`)

> **Quy ước mã:** Giữ nguyên 10 mã gốc `PB-01`..`PB-10` đã lập từ Sprint 1 (tương thích toàn bộ sơ đồ UML và báo cáo Sprint 3), đồng thời bổ sung `PB-11`..`PB-20` bao phủ đầy đủ 6 Epic (EP1–EP6). Story Points ước lượng theo dãy Fibonacci (`2, 3, 5, 8, 13`).

| ID | Epic | Mã US liên kết | Hạng mục công việc (PBI) | Vai trò chính | Ưu tiên | Điểm (SP) | Sprint | Trạng thái |
|---|---|---|---|---|:-:|:-:|:-:|:-:|
| **PB-01** | EP1 | US-1.1, US-1.2, US-1.3 *(US1.1)* | Đăng nhập email `.edu`, khóa tạm 15 phút sau 3 lần sai, đổi mật khẩu bắt buộc lần đầu, chuyển đổi đa vai trò & đăng xuất | Mọi vai trò | Cao | 5 | Sprint 2 | **Done** |
| **PB-02** | EP1 | US-1.4 *(US1.2)* | Quản lý tài khoản người dùng (tìm, lọc, phân trang, tạo, sửa, đặt lại mật khẩu, mở khóa, vô hiệu hóa) & gán vai trò, bộ môn, khoa phụ trách và xác nhận chuyển giao chức vụ | `ADMIN` | Cao | 5 | Sprint 2 | **Done** |
| **PB-11** | EP1 | US-1.5 *(US1.2)* | Nhập danh sách tài khoản SV/GV theo mã bộ môn từ Excel/CSV (3 bước, báo lỗi từng dòng, lưu lịch sử đợt nhập, xuất file lỗi) | `ADMIN` | Cao | 5 | Sprint 2 | **Done** |
| **PB-03** | EP2 | US-2.1, US-2.2 | Quản lý học kỳ (duy nhất 01 học kỳ hiện tại), đợt đồ án & thiết lập 4 mốc thời gian không chồng chéo | `ACADEMIC_STAFF`, `ADMIN` | Cao | 5 | Sprint 2 | **Done** |
| **PB-12** | EP2 | US-2.3 | Kho lưu trữ tra cứu học kỳ cũ ở chế độ chỉ đọc (timeline, đề tài, đồ án; ẩn `final_score` với tài khoản chỉ là Sinh viên) | Mọi vai trò | Trung bình | 3 | Sprint 2 | **Done** |
| **PB-04** | EP3 | US-3.1 *(US2.1)* | Giảng viên chọn chủ đề đang hoạt động có khoa phụ trách khi đề xuất đề tài trong mốc đề xuất (1–5 SV, trạng thái `PENDING_APPROVAL`, thông báo CNBM) | `LECTURER` | Cao | 5 | Sprint 3 | **Done** |
| **PB-05** | EP3 | US-3.1 *(US2.1)* | Cập nhật, gửi lại đề tài `REVISION_REQUESTED` với chủ đề hợp lệ (tới hết mốc đăng ký) và xóa đề tài chưa duyệt, chưa có SV đăng ký | `LECTURER` | Trung bình | 3 | Sprint 3 | **Done** |
| **PB-06** | EP3 | US-3.2 *(US2.2)* | CNBM kiểm tra lại chủ đề khi phê duyệt đề tài thuộc bộ môn mình (`APPROVED` / `REVISION_REQUESTED` / `REJECTED`, hai quyết định sau bắt buộc lý do) kèm lịch sử duyệt | `HEAD_OF_DEPT` | Cao | 5 | Sprint 3 | **Done** |
| **PB-07** | EP3 | US-3.3 *(US2.3)* | Xem danh mục đề tài đã duyệt nhóm theo giảng viên, tìm kiếm không dấu xếp hạng + tô sáng từ khớp, lọc và giỏ nháp nguyện vọng | Mọi vai trò / `STUDENT` | Cao | 5 | Sprint 3 | **Done** |
| **PB-08** | EP3 | US-3.4 *(US2.3)* | Sinh viên xem lại, ghi chú ≤ 250 ký tự, gửi & hủy 1–3 nguyện vọng theo thứ tự ưu tiên trong mốc đăng ký | `STUDENT` | Cao | 8 | Sprint 3 | **Done** |
| **PB-09** | EP3 | US-3.5, US-3.6 *(US2.3)* | Giảng viên xét duyệt nguyện vọng theo quy tắc *NV trên xét trước* (ACID `FOR UPDATE`, tự hủy NV khác & tự từ chối khi đủ chỗ) + CNBM phân công SV toàn trường chưa có đề tài sau mốc đăng ký | `LECTURER`, `HEAD_OF_DEPT`, `ACADEMIC_STAFF` | Cao | 8 | Sprint 3 | **Done** |
| **PB-10** | EP4 | US-4.1 | Trang Tổng quan (Dashboard) & thanh điều hướng động theo vai trò đang chọn (tiến độ học kỳ, việc theo mốc, khối trọng tâm đề tài/quản lý) | Mọi vai trò | Trung bình | 5 | Sprint 2–3 | **Done** |
| **PB-13** | EP5 | US-5.1 *(US3.1)* | Xem danh sách nhóm đồ án theo phạm vi vai trò, tạo mốc tiến độ (đơn lẻ & hàng loạt 1–20 mốc) và giao/sửa/xóa task | `LECTURER` (+ xem: SV, CNBM, Giáo vụ) | Cao | 8 | Sprint 4 | **Done** |
| **PB-14** | EP5 | US-5.2 *(US3.1)* | Theo dõi, lọc task theo mốc/người nhận/trạng thái/quá hạn; sinh viên cập nhật trạng thái `TODO ↔ IN_PROGRESS → DONE`, chặn SV mở lại `DONE` | `STUDENT`, `LECTURER` | Cao | 5 | Sprint 4 | **Done** |
| **PB-15** | EP5 | US-5.3, US-5.4 *(US3.2)* | Nộp & nộp lại báo cáo tiến độ/cuối kỳ nhiều phiên bản (file PDF/DOCX ≤ 20 MB kiểm tra nội dung thực, hoặc link `http(s)://`); GVHD xem lịch sử, tải file, duyệt / yêu cầu sửa kèm nhận xét | `STUDENT`, `LECTURER` (+ xem: CNBM, Giáo vụ) | Cao | 13 | Sprint 4 | **Done** |
| **PB-16** | EP5 | US-5.5, US-5.6 *(US3.3)* | GVHD mở khung giờ họp tự chia slot 30 phút (Online nhập link tay / Offline chọn phòng); SV xem lịch tuần (ẩn nhóm khác), đặt tối đa 1 lịch sắp tới (`FOR UPDATE`) và hủy trước ≥ 24 giờ | `LECTURER`, `STUDENT` | Trung bình | 13 | Sprint 4 | **Done** |
| **PB-17** | EP4 | US-4.1, US-4.2 | Chuông thông báo trên topbar (đếm chưa đọc, đánh dấu 1/tất cả đã đọc, click mở thẳng trang liên quan) & khối trọng tâm tiến độ (`GET /api/progress/summary`) | Mọi vai trò | Trung bình | 5 | Sprint 4 | **Done** |
| **PB-18** | EP6 | US-6.1, US-6.2 *(US4.1)* | Giáo vụ lập hội đồng bảo vệ theo chủ đề (mỗi hội đồng một khoa), xếp phòng/lượt & phân công phản biện (chống trùng giờ GV/phòng & phản biện ≠ GVHD, nút Gợi ý); **Chủ nhiệm khoa** của khoa hội đồng chốt lịch / mở lại | `ACADEMIC_STAFF`, `HEAD_OF_FACULTY` | Cao | 13 | Sprint 5 | **Done** |
| **PB-19** | EP6 | US-6.3 *(US4.2)* | Trang xem lịch bảo vệ chính thức sau khi chốt (đề tài, GVHD, GV phản biện, thành viên hội đồng & vai trò, phòng, giờ) | `STUDENT`, `LECTURER` (+ xem: Giáo vụ, Chủ nhiệm khoa, CNBM) | Cao | 5 | Sprint 5 | **Done** |
| **PB-20** | EP6 | US-6.4, US-6.5, US-6.6 *(US4.3)* | GV chấm điểm 3 vai trò (`ADVISOR`/`REVIEWER`/`COUNCIL`), điểm đồ án = trung bình 3 đầu điểm; Chủ tịch hội đồng chốt điểm; **Chủ nhiệm khoa** mở khóa điểm đã chốt; SV xem điểm sau khi chốt | `LECTURER`, `HEAD_OF_FACULTY`, `STUDENT` | Cao | 13 | Sprint 5 | **Done** |

**Tổng quy mô Product Backlog:** **20 PBI — 137 Story Points**
- **Đã hoàn thành (Sprint 2–5):** **20 / 20 PBI — 137 / 137 Story Points**
- Sprint 5 (PB-18 – PB-20, 31 điểm) chi tiết ở [`sprint5_backlog.md`](sprint5_backlog.md). Phần đặc tả ban đầu chưa làm (barem nhiều tiêu chí, giáo vụ điều chỉnh điểm, đồng hồ đếm ngược, sơ đồ phòng) chuyển sang mục "Ngoài phạm vi" của Sprint 5.

---

## 3. Tóm tắt Tiêu chí Chấp nhận & Quyết định Nghiệp vụ cốt lõi

Chi tiết đầy đủ tiêu chí chấp nhận (Acceptance Criteria) của từng hạng mục được trình bày tại [`user_stories.md`](user_stories.md) (28 User Stories) và [`sprint4_backlog.md`](sprint4_backlog.md). Dưới đây là các điểm điều chỉnh quan trọng từ bản nháp Sprint 1 sang bản thực thi hiện hành:

1. **PB-01 & PB-02 (Auth & RBAC):** Sử dụng `bcrypt` (tối đa 72 byte) và JWT Access Token (hết hạn 30 phút); nhập sai mật khẩu 3 lần khóa 15 phút (`423`); đổi mật khẩu sai mật khẩu cũ trả `400` để tránh đăng xuất nhầm phiên; Admin không thể tự vô hiệu hóa hoặc tự gỡ quyền `ADMIN` của chính mình; file Excel/CSV chỉ nhận SV hoặc GV, bắt buộc mã số và mã bộ môn.
2. **PB-03 (Học kỳ & Mốc):** Duy nhất 01 học kỳ hiện tại (`uq_semesters_one_current`); 4 mốc thời gian không chồng chéo (`TOPIC_PROPOSAL ≤ TOPIC_REGISTRATION ≤ REPORT_SUBMISSION ≤ DEFENSE`) và nằm hoàn toàn trong khoảng ngày học kỳ.
3. **PB-04, PB-05, PB-06 (Đề tài):** Thống nhất vòng đời theo database là `PENDING_APPROVAL → APPROVED / REVISION_REQUESTED / REJECTED / CLOSED` (bỏ trạng thái `DRAFT` / `REVISION_REQUIRED` của bản nháp cũ để tránh đề tài kẹt). Tạo mới chỉ trong mốc đề xuất; sửa đề tài `REVISION_REQUESTED` được tới hết mốc đăng ký.
4. **PB-07, PB-08, PB-09 (Đăng ký & Phân công):** Nâng cấp từ đăng ký 1 đề tài lên **1–3 nguyện vọng có thứ tự ưu tiên** kèm giỏ nháp cục bộ (`localStorage`), áp dụng quy tắc **NV trên được xét trước** trong mốc đăng ký (hết mốc tự mở khóa); chống vượt sĩ số bằng `SELECT ... FOR UPDATE` và `UNIQUE (student_id, period_id)`; sau mốc đăng ký, CNBM phân công sinh viên toàn trường chưa có đề tài vào chỗ trống của bộ môn mình (Giáo vụ chỉ xem để đôn đốc).
5. **PB-13 – PB-17 (Tiến độ, Báo cáo, Lịch họp & Thông báo — Sprint 4):** Chốt 15 quyết định Q1–Q15 và 14 quy tắc R1–R14 trong [`sprint4_backlog.md`](sprint4_backlog.md): tạo mốc hàng loạt 1–20 mốc; quá hạn tính động khi đọc; báo cáo kiểm tra nội dung thực PDF/DOCX ≤ 20 MB, nộp lại tăng `version_no`, `FINAL` chỉ nộp trong mốc `REPORT_SUBMISSION`; GV nhập tay link họp Online (Q12), mỗi nhóm giữ tối đa 1 lịch sắp tới (Q14), SV hủy trước ≥ 24 giờ (Q3); chuông thông báo hỗ trợ đánh dấu đã đọc và điều hướng trực tiếp.
6. **PB-18 – PB-20 (Hội đồng & Chấm điểm — Sprint 5):** Đặc tả Sprint 1 gộp một vai trò "Chủ nhiệm bộ môn / Quản lý Khoa"; Sprint 5 **tách thành 2 vai trò**: Chủ nhiệm bộ môn (việc trong bộ môn, Sprint 2–4) và **Chủ nhiệm khoa** (`HEAD_OF_FACULTY`, giảng viên kiêm). Cơ cấu có **2 khoa KHMT, KTMT gắn với chủ đề đề tài** (không gắn với giảng viên / bộ môn); hội đồng gom theo chủ đề nên **mỗi hội đồng chỉ gồm đồ án của một khoa**, và chỉ Chủ nhiệm khoa của khoa đó chốt / mở lại / mở khóa điểm. Giáo vụ lập hội đồng; Chủ tịch hội đồng chốt điểm. Database thêm bảng `topic_themes` (chủ đề), `faculties` (khoa, `head_id`). Chi tiết quy tắc R1–R19 ở [`sprint5_backlog.md`](sprint5_backlog.md).

---

## 4. Tiêu chí Hoàn thành Chung (Definition of Done — Product Level)

Một hạng mục Product Backlog (PBI) chỉ được chuyển sang trạng thái **Done** khi đáp ứng đầy đủ:
1. **Đáp ứng Acceptance Criteria:** Thỏa mãn mọi điều kiện nghiệp vụ và ràng buộc vai trò trong [`user_stories.md`](user_stories.md).
2. **Backend & Bảo mật:** Có kiểm tra xác thực (`401`), phân quyền RBAC + phạm vi sở hữu (`403`), validation Pydantic trả thông báo tiếng Việt rõ ràng (`400`/`409`/`422`) và hiển thị đầy đủ trên Swagger (`/docs`).
3. **Frontend & Trải nghiệm:** Kết nối API thật qua `frontend/js/data.js`, chống XSS bằng `GPM.esc()`, hiển thị tốt trên màn hình nhỏ và cập nhật đúng điều hướng theo vai trò trong `layout.js`.
4. **Database & Seed:** Tương thích lược đồ MySQL 8.4 (`01-schema.sql`), dữ liệu tham chiếu (`02-seed-reference.sql`) và dữ liệu demo (`03-seed-demo.sql`).
5. **Kiểm thử & Tích hợp:** Có unit test tự động (`unittest` trong `backend/tests/`) đạt 100% không làm hỏng test của các Sprint trước; đã qua review Pull Request theo [`quy_chuan_git.md`](quy_chuan_git.md), merge sạch vào `main` và chạy được bằng `docker compose down -v && docker compose up -d --build`.
