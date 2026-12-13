# Product Vision — Hệ thống Quản lý Đồ án Tốt nghiệp

> **Đầu mục quản lý dự án (1):** Tài liệu Tầm nhìn Sản phẩm (*Product Vision*) định nghĩa mục tiêu, đối tượng người dùng, giá trị cốt lõi, phạm vi và lộ trình phát hành của **Hệ thống Quản lý Đồ án Tốt nghiệp** (áp dụng theo bối cảnh đào tạo Trường CNTT&TT — Đại học Bách khoa Hà Nội).

---

## 1. Tuyên bố Tầm nhìn (Vision Statement)

- **Dành cho (For):** Sinh viên làm đồ án tốt nghiệp, Giảng viên hướng dẫn/phản biện, Chủ nhiệm bộ môn, Chủ nhiệm khoa, Giáo vụ Khoa và Quản trị viên hệ thống tại các khoa/viện đào tạo đại học.
- **Những người đang gặp vấn đề (Who):** Quản lý quy trình đồ án rời rạc qua nhiều công cụ rời (Excel, Google Form, Email, nhóm chat), dễ xảy ra sai sót khi đăng ký đề tài vượt sĩ số, khó theo dõi tiến độ từng mốc và lịch sử phiên bản báo cáo, mất thời gian hẹn lịch họp 1-1, dễ trùng lịch giảng viên/phòng khi lập hội đồng bảo vệ và tốn công tổng hợp điểm từ nhiều vai trò.
- **Hệ thống Quản lý Đồ án Tốt nghiệp (The Product):** Là một nền tảng web tập trung theo mô hình phân quyền RBAC đa vai trò.
- **Mang lại giá trị (That):** Số hóa khép kín toàn bộ vòng đời đồ án theo từng học kỳ và đợt đồ án — từ cấp tài khoản hàng loạt, thiết lập 4 mốc thời gian, đề xuất & duyệt đề tài, đăng ký nguyện vọng 1–3 công bằng, phân công sinh viên chưa có đề tài, theo dõi mốc tiến độ/task/báo cáo nhiều phiên bản và đặt lịch họp 1-1, đến tổ chức hội đồng bảo vệ chống xung đột lịch và chấm điểm theo barem có trọng số.
- **Khác với (Unlike):** Cách quản lý thủ công bằng bảng tính, biểu mẫu đơn lẻ hoặc trao đổi phi tập trung thiếu ràng buộc toàn vẹn dữ liệu và lịch sử kiểm toán.
- **Sản phẩm của chúng tôi (Our Product):** Đảm bảo tính nhất quán dữ liệu ngay từ tầng cơ sở dữ liệu (MySQL 8.4 với khóa ngoại ghép, `SELECT ... FOR UPDATE`, 11 trigger nghiệp vụ), giao diện thống nhất thân thiện không cần cài đặt phức tạp, và có thể triển khai nhanh toàn bộ stack chỉ với một lệnh Docker Compose.

---

## 2. Bối cảnh & Vấn đề cần giải quyết

| # | Vấn đề hiện tại trong quy trình thủ công | Tác động tiêu cực | Giải pháp của hệ thống |
|---|---|---|---|
| **P1** | Danh sách SV/GV, phân quyền và quản lý học kỳ nằm trên nhiều file rời rạc | Khó kiểm soát quyền truy cập, dễ nhầm lẫn dữ liệu giữa các học kỳ cũ và hiện tại | Cấp tài khoản hàng loạt từ Excel/CSV có báo lỗi từng dòng, phân quyền RBAC đa vai trò, tách dữ liệu theo `semesters` & `thesis_periods`, kho lưu trữ chỉ đọc |
| **P2** | Sinh viên đăng ký đề tài qua Form/Email; khó kiểm soát thứ tự ưu tiên và giới hạn chỗ | Sinh viên mất nguyện vọng 1 vì thầy NV2 nhận trước; vượt sĩ số khi nhiều người đăng ký cùng lúc; sinh viên cuối đợt bị bỏ sót | Đăng ký 1–3 nguyện vọng có thứ tự + quy tắc **NV trên xét trước**, khóa dòng transaction chống vượt chỗ, CNBM phân công sinh viên toàn trường chưa có đề tài sau mốc đăng ký |
| **P3** | Theo dõi tiến độ, giao việc và nộp báo cáo qua chat/email rải rác | Không biết task nào quá hạn, thất lạc các phiên bản báo cáo cũ và nhận xét của GVHD | Lập mốc tiến độ (đơn lẻ/hàng loạt), giao task có deadline tự động cảnh báo quá hạn, nộp báo cáo PDF/DOCX/link lưu đầy đủ phiên bản (`version_no`) và lịch sử nhận xét |
| **P4** | Hẹn lịch họp hướng dẫn thủ công giữa GVHD và nhiều nhóm SV | Mất thời gian nhắn tin qua lại, dễ trùng lịch giữa các nhóm hoặc hủy sát giờ không kịp xử lý | GVHD mở khung giờ → tự chia slot 30 phút; SV đặt slot theo tuần (tối đa 1 lịch sắp tới/nhóm), khóa tranh chấp đồng thời, quy tắc hủy ≥ 24 giờ |
| **P5** | Xếp hội đồng bảo vệ và tổng hợp điểm thủ công từ nhiều phiếu chấm | Dễ xếp trùng giờ giảng viên/phòng, phản biện trùng GVHD, sai sót khi tính điểm trung bình theo trọng số | Kiểm tra xung đột lịch và vai trò ở cả API & trigger DB, cấu hình barem linh hoạt theo đợt, tự động tổng hợp điểm theo trọng số (`v_student_final_scores`) |

---

## 3. Mục tiêu Sản phẩm (Vision Goals — `VIS-01`..`VIS-08`)

Các mục tiêu tầm nhìn dưới đây là điểm xuất phát để truy vết xuống Product Backlog, User Stories, Thiết kế và Kiểm thử trong [`traceability_matrix.md`](traceability_matrix.md):

| Mã | Mục tiêu tầm nhìn | Mô tả & Tiêu chí đo lường thành công | Epic liên kết |
|---|---|---|---|
| **VIS-01** | **Quản trị định danh & phân quyền tập trung** | 100% truy cập API và màn hình được bảo vệ bằng JWT + RBAC cho 6 vai trò (hỗ trợ người dùng kiêm nhiều vai trò); khóa tạm 15 phút sau 3 lần sai mật khẩu; hỗ trợ nhập hàng loạt tới 2.000 tài khoản/file Excel/CSV có kiểm tra lỗi từng dòng. | EP1 |
| **VIS-02** | **Tổ chức học kỳ, mốc thời gian & lưu trữ lịch sử** | Quản lý tách biệt theo học kỳ (tối đa 01 học kỳ hiện tại) và 4 mốc chuẩn (`TOPIC_PROPOSAL`, `TOPIC_REGISTRATION`, `REPORT_SUBMISSION`, `DEFENSE`) tự động điều khiển quyền đóng/mở nghiệp vụ; lưu trữ học kỳ cũ chỉ đọc và ẩn điểm với sinh viên. | EP2 |
| **VIS-03** | **Quy trình đề xuất & kiểm duyệt đề tài minh bạch** | Giảng viên đề xuất/sửa/xóa đề tài đúng mốc; CNBM kiểm duyệt theo đúng bộ môn (Duyệt / Yêu cầu sửa / Từ chối bắt buộc lý do) kèm lịch sử duyệt đầy đủ. | EP3 |
| **VIS-04** | **Đăng ký nguyện vọng công bằng & không bỏ sót sinh viên** | Sinh viên tra cứu xếp hạng theo từ khóa không dấu, đăng ký 1–3 nguyện vọng; áp dụng quy tắc *NV trên xét trước*; không bao giờ vượt sĩ số hay xếp 1 SV vào 2 nhóm; CNBM phân công SV chưa có đề tài sau mốc đăng ký. | EP3 |
| **VIS-05** | **Tổng quan theo vai trò & thông báo kịp thời** | Trang Tổng quan tự biến đổi theo vai trò đang hoạt động (giai đoạn học kỳ, việc cần làm, khối trọng tâm đề tài & tiến độ); chuông thông báo theo thời gian thực khi có sự kiện nghiệp vụ, hỗ trợ đánh dấu đã đọc và mở thẳng trang liên quan. | EP4 |
| **VIS-06** | **Kiểm soát tiến độ & báo cáo theo phiên bản** | GVHD tạo mốc (đơn/hàng loạt) và giao task; hệ thống tự suy diễn task quá hạn; sinh viên nộp báo cáo kèm file PDF/DOCX ≤ 20 MB (kiểm tra nội dung thực) hoặc link, nộp lại tạo phiên bản mới mà không ghi đè lịch sử; báo cáo cuối kỳ kiểm soát đúng mốc. | EP5 |
| **VIS-07** | **Đặt lịch họp hướng dẫn 1-1 không xung đột** | GVHD mở khung giờ tự tách slot 30 phút (Online/Offline); sinh viên xem lịch tuần (ẩn thông tin nhóm khác), đặt lịch chống tranh chấp đồng thời (tối đa 1 lịch sắp tới/nhóm), hủy theo quy tắc 24 giờ. | EP5 |
| **VIS-08** | **Tổ chức hội đồng bảo vệ & chấm điểm theo barem** | Giáo vụ lập hội đồng theo chủ đề (mỗi hội đồng một khoa), không trùng phòng/giờ giảng viên/phản biện; Chủ nhiệm khoa của khoa hội đồng chốt lịch; giảng viên chấm 3 đầu điểm (hướng dẫn, phản biện, bảo vệ), Chủ tịch hội đồng chốt điểm và hệ thống tự tính điểm đồ án. | EP6 |

---

## 4. Nhóm Người dùng & Vai trò (Target Users)

| Vai trò (`roles.code`) | Nhu cầu cốt lõi | Giá trị nhận được |
|---|---|---|
| **Sinh viên (`STUDENT`)** | Tìm đề tài phù hợp, đăng ký nguyện vọng rõ ràng, nắm deadline task/báo cáo, đặt lịch họp nhanh, xem lịch bảo vệ và điểm số | Minh bạch trạng thái xét duyệt, không bỏ lỡ hạn nộp, lưu trọn lịch sử nhận xét của GVHD |
| **Giảng viên (`LECTURER`)** | Đề xuất đề tài, chọn sinh viên phù hợp, theo dõi sát các nhóm hướng dẫn, duyệt báo cáo, mở lịch họp và chấm điểm | Giảm thao tác nhắn tin/tổng hợp thủ công, nắm ngay báo cáo chờ duyệt và nhóm có task quá hạn |
| **Chủ nhiệm bộ môn (`HEAD_OF_DEPT`)** | Kiểm soát chất lượng đề tài của bộ môn mình, phân công sinh viên chưa có đề tài, theo dõi tiến độ đồ án của bộ môn | Có số liệu tức thời về sức chứa đề tài của bộ môn và số sinh viên toàn trường chưa có đề tài |
| **Chủ nhiệm khoa (`HEAD_OF_FACULTY`)** | Giảng viên kiêm, mỗi khoa (KHMT, KTMT) một người: chốt lịch hội đồng bảo vệ và mở khóa điểm của khoa mình (khoa gắn với chủ đề đề tài) | Được báo ngay khi có hội đồng chờ chốt; chỉ thấy nút thao tác ở hội đồng khoa mình |
| **Giáo vụ Khoa (`ACADEMIC_STAFF`)** | Điều phối lịch trình học kỳ & 4 mốc thời gian, giám sát tiến độ toàn đợt, lập / sửa / hủy hội đồng bảo vệ và chọn GV phản biện | Mốc thời gian tự động thực thi nghiệp vụ, loại bỏ lỗi trùng phòng/trùng lịch hội đồng |
| **Quản trị hệ thống (`ADMIN`)** | Khởi tạo và quản lý hàng nghìn tài khoản SV/GV, phân quyền đa vai trò, xử lý khóa/vô hiệu hóa tài khoản | Import hàng loạt nhanh chóng có file báo lỗi, quản trị RBAC an toàn |

> **Đặc thù đa vai trò:** Một giảng viên có thể đồng thời giữ vai trò `LECTURER` và `HEAD_OF_DEPT` (Chủ nhiệm bộ môn) hoặc `HEAD_OF_FACULTY` (Chủ nhiệm khoa). Giao diện cho phép chuyển đổi ngữ cảnh vai trò ngay trên thanh trên (`Vai trò`) mà không cần đăng xuất.

---

## 5. Phạm vi Sản phẩm (Product Scope)

### 5.1 Trong phạm vi (In-Scope — 6 Epics)
1. **EP1 — Xác thực, Tài khoản & Phân quyền RBAC:** Đăng nhập, khóa tạm thời 15 phút, đổi mật khẩu bắt buộc lần đầu, chuyển đổi vai trò, quản lý tài khoản, import Excel/CSV.
2. **EP2 — Học kỳ, Đợt đồ án & Lưu trữ:** Quản lý học kỳ hiện tại, đợt đồ án với 4 mốc thời gian, kho lưu trữ học kỳ cũ chỉ đọc (ẩn điểm với SV).
3. **EP3 — Đề tài, Nguyện vọng 1–3 & Phân công:** Đề xuất/sửa/xóa đề tài, CNBM duyệt theo bộ môn, tìm kiếm xếp hạng + giỏ nháp nguyện vọng, đăng ký 1–3 NV, GV xét theo quy tắc NV trên trước, CNBM phân công SV chưa có đề tài sau mốc đăng ký.
4. **EP4 — Trang Tổng quan & Thông báo:** Dashboard theo vai trò, khối trọng tâm đề tài & tiến độ gấp, chuông thông báo + đánh dấu đã đọc + điều hướng trực tiếp.
5. **EP5 — Tiến độ Đồ án, Báo cáo & Lịch họp:** Quản lý nhóm đồ án, mốc tiến độ (đơn/hàng loạt), task & trạng thái quá hạn, nộp/duyệt báo cáo nhiều phiên bản (file PDF/DOCX/link) & báo cáo cuối kỳ, lịch họp tuần 30 phút (đặt/hủy 24h).
6. **EP6 — Hội đồng Bảo vệ & Chấm điểm:** Giáo vụ lập hội đồng theo chủ đề chống xung đột, Chủ nhiệm khoa chốt lịch, xem lịch bảo vệ, chấm 3 đầu điểm, Chủ tịch chốt điểm, Chủ nhiệm khoa mở khóa, tổng hợp điểm đồ án.

### 5.2 Ngoài phạm vi MVP hiện tại (Out-of-Scope / Giai đoạn mở rộng)
- **Gửi Email SMTP thực tế:** Bản MVP trả mật khẩu khởi tạo một lần trên giao diện Admin và gửi thông báo trong ứng dụng (`notifications`).
- **Tích hợp OAuth API tự tạo link Google Meet / Microsoft Teams:** Giảng viên nhập tay link họp khi mở khung giờ Online (Quyết định Q12 — Sprint 4).
- **Đăng nhập tập trung SSO (Microsoft 365 / HUST OAuth2):** Dùng tài khoản email trường cấp + mật khẩu nội bộ mã hóa `bcrypt`.
- **Ánh xạ tự động chương trình đào tạo → khoa của sinh viên:** Do nhiều chương trình liên ngành (`IT-E6`, `IT-E7`, `IT-E10`, `IT-EP`) không gắn cố định một khoa, hiện dùng cơ chế CNBM phân công sinh viên toàn trường vào chỗ trống đề tài khoa mình (Quyết định Q9 — Sprint 3).
- **Lịch họp lặp lại hằng tuần** và **Triển khai Cloud/CI-CD production** (hiện đóng gói hoàn chỉnh bằng Docker Compose chạy local).

---

## 6. Yêu cầu Phi chức năng Cốt lõi (Non-Functional Requirements)

| Mã NFR | Nhóm | Yêu cầu cụ thể |
|---|---|---|
| **NFR-01** | Bảo mật & Phân quyền | Mật khẩu băm `bcrypt`; xác thực JWT (`HS256`, hết hạn 30 phút); khóa tạm 15 phút sau 3 lần sai mật khẩu; kiểm tra RBAC độc lập ở Backend (`require_roles` + kiểm tra sở hữu nhóm/khoa/đề tài); chống XSS (`GPM.esc`) và path traversal khi tải tệp. |
| **NFR-02** | Toàn vẹn & Đồng thời | Thiết kế chuẩn hóa 32 bảng MySQL 8.4 (InnoDB, `utf8mb4`), 2 view tổng hợp, 11 trigger nghiệp vụ, khóa ngoại ghép và khóa dòng `SELECT ... FOR UPDATE` ngăn vượt sĩ số đề tài, nhận trùng sinh viên và đặt trùng slot họp. |
| **NFR-03** | Kiểm soát tệp đính kèm | Upload báo cáo giới hạn ≤ 20 MB, chỉ chấp nhận PDF/DOCX kiểm tra theo nội dung thực (magic bytes / cấu trúc OOXML), lưu báo cáo & đính kèm trong cùng transaction, tách volume Docker để bảo toàn tệp khi rebuild. |
| **NFR-04** | Trải nghiệm & Khả dụng | Giao diện HTML/CSS/JS thuần nhẹ không cần bước build, thiết kế sạch theo chuẩn hệ thống biến CSS (`variables.css`), responsive trên màn hình nhỏ, hỗ trợ chế độ xem thử (`?preview=`) và tìm kiếm tiếng Việt không dấu. |
| **NFR-05** | Khả năng triển khai | Chạy toàn bộ hệ thống (MySQL 8.4 + FastAPI + Static Frontend + tùy chọn Adminer) bằng một lệnh `docker compose up -d --build`, có `healthcheck` cho cả DB và Backend. |
| **NFR-06** | Khả năng kiểm thử | Bộ unit test tự động (`unittest` + SQLite in-memory) chạy độc lập không cần MySQL, bao phủ luồng chính và các kịch bản bị chặn quyền/nghiệp vụ cho từng Sprint. |

---

## 7. Lộ trình Phát hành (Release Roadmap)

| Giai đoạn | Trọng tâm | Sản phẩm bàn giao chính | Trạng thái hiện tại |
|---|---|---|---|
| **Sprint 1** | Khởi tạo, Phân tích & Thiết kế nền tảng | Đặc tả yêu cầu, Product Backlog, Quy chuẩn Git, Thiết kế DB 32 bảng + ERD, Prototype ban đầu | **Hoàn thành (100%)** |
| **Sprint 2** | Tài khoản, RBAC, Học kỳ & Lưu trữ (EP1, EP2, EP4 cơ bản) | 22 API endpoints, 7 màn hình giao diện, Docker 1 lệnh, 5 unit tests (`test_api.py`), sơ đồ UML | **Hoàn thành (100%)** |
| **Sprint 3** | Đề tài, Nguyện vọng 1–3 & Phân công (EP3, EP4 nâng cao) | 14 API endpoints, 6 màn hình giao diện, 6 unit tests (`test_sprint3.py`), báo cáo & kịch bản kiểm thử, sơ đồ UML | **Hoàn thành (100%)** |
| **Sprint 4** | Tiến độ, Báo cáo nhiều phiên bản & Lịch họp (EP5, EP4 hoàn thiện) | 35 API endpoints, 3 màn hình mới + Chuông thông báo & Khối trọng tâm tiến độ, 5 unit tests (`test_sprint4.py`) | **Hoàn thành (100%)** |
| **Sprint 5** | Hội đồng Bảo vệ & Chấm điểm Tổng kết (EP6) | API & giao diện Hội đồng, lịch bảo vệ, chấm 3 đầu điểm, chốt / mở khóa điểm; 2 khoa KHMT, KTMT gắn với chủ đề; vai trò Chủ nhiệm khoa | **Hoàn thành** |
