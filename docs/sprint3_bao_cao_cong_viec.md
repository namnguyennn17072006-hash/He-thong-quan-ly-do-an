# Sprint 3 — Báo cáo công việc đã làm

**Sprint 3: Quản lý danh sách đề tài theo học kỳ** (kế hoạch 24/11 – 07/12/2026)
Nhánh: `feature/sprint-3` (tách từ `feature/backend`).

Tài liệu đi kèm: [Luồng hoạt động & kiểm thử Sprint 3](sprint3_luong_hoat_dong_va_kiem_thu.md) — mô tả luồng chi tiết, kịch bản kiểm thử từng bước và cách chạy unit test.


> **Cập nhật ở Sprint 5 (13/12/2026):** đơn vị CNBM quản lý là **bộ môn** (trước đây ghi nhầm là "khoa"); demo có 3 bộ môn: An ninh mạng (CNBM `duc.tv`), Hệ thống nhúng (CNBM `ngoc.tn`), Khoa học dữ liệu (CNBM `dung.ct`, thêm ở Sprint 5). Đề tài có thêm trường **Chủ đề** (bắt buộc khi đề xuất), Danh sách đề tài lọc được theo chủ đề. Dữ liệu mẫu Sprint 5 thêm 20 sinh viên đã có đồ án nên tổng sinh viên là 40 (số chưa có đề tài vẫn 16). Logic Sprint 3 không đổi; 51 kiểm tra giao diện Sprint 3 chạy lại đều đạt.

---

## 1. Tóm tắt

| Task | Nội dung | Trạng thái |
|---|---|---|
| S3.1 | Giảng viên đề xuất đề tài theo học kỳ; Chủ nhiệm bộ môn (CNBM) duyệt / từ chối / yêu cầu sửa; giảng viên sửa và gửi lại | Xong |
| S3.2 | Sinh viên xem danh sách đề tài (tìm, lọc), chọn 1–3 nguyện vọng vào bản nháp, xem lại, ghi chú / đề xuất ý tưởng, gửi | Xong |
| S3.3 | Giảng viên xét nguyện vọng theo quy tắc **NV trên được xét trước**; nhận → NV khác tự huỷ; đề tài đủ → tự từ chối phần còn lại | Xong |
| PB-09 (bổ sung) | CNBM **phân công** sinh viên (toàn trường) chưa có đề tài vào đề tài còn chỗ **của bộ môn mình**, sau khi hết mốc đăng ký; giáo vụ xem danh sách để theo dõi | Xong |
| PB-10 (phần Sprint 3) | Trang Tổng quan dùng dữ liệu thật cho Sinh viên / Giảng viên / CNBM | Xong |

Kiểm thử: **11 unit test backend đạt** (5 của Sprint 2 + 6 mới của Sprint 3), kiểm thử API trên MySQL thật, kiểm thử giao diện tự động bằng trình duyệt giả lập (jsdom) cho cả 6 trang. Chi tiết ở mục 7.

---

## 2. Chức năng theo trang

| Trang | Vai trò | Chức năng |
|---|---|---|
| **Danh sách đề tài** (`topics.html`) | Mọi vai trò | Đề tài đã duyệt của đợt hiện tại, nhóm theo giảng viên (giống trang "Định hướng đề tài" của trường). Tìm kiếm không phân biệt dấu, **xếp kết quả theo mức độ khớp** (tên đề tài > tên giảng viên > kỹ năng > mô tả) và **tô vàng chữ khớp**. Lọc theo chủ đề, bộ môn, giảng viên, còn chỗ / đã đủ, đề tài đã chọn. Sinh viên: nút **Thêm vào NV**, khung **Nguyện vọng của bạn** (sắp thứ tự, bỏ, nhãn *Chưa gửi / Đã gửi*, nút **Xem lại & gửi**) |
| **Đăng ký nguyện vọng** (`registration.html`) | Sinh viên | Bước **xem lại & gửi**: thẻ NV1–NV3 (đổi thứ tự, bỏ, ghi chú / đề xuất ý tưởng ≤ 250 ký tự), báo trước NV không gửi được (đề tài vừa đủ / bị từ chối), **Gửi nguyện vọng**. Tab *Nguyện vọng đã đăng ký*: trạng thái, phản hồi / lý do của giảng viên, huỷ NV đang chờ, "Được xét sau khi NV1 có kết quả". Khối "Bạn đã được nhận vào đề tài" |
| **Đề tài của tôi** (`my-topics.html`) | Giảng viên | Đề xuất đề tài (trong mốc đề xuất), sửa / xoá đề tài chưa duyệt, **Sửa và gửi lại** khi bộ môn yêu cầu, lịch sử duyệt, sinh viên đã nhận. Nút theo trường hợp: *Gửi đề tài* / *Lưu thay đổi* / *Lưu và gửi lại* |
| **Duyệt đăng ký** (`review-registrations.html`) | Giảng viên | Nguyện vọng theo từng đề tài (nhận được ngay xếp trước), thông tin sinh viên + ghi chú; **Nhận** (hộp xác nhận nói rõ hệ quả) / **Từ chối** (bắt buộc lý do); dòng đang chờ NV trên: nút Nhận mờ + lý do |
| **Duyệt đề tài** (`topic-review.html`) | CNBM | Tab theo trạng thái; **Duyệt / Yêu cầu sửa / Từ chối** (hai lựa chọn sau bắt buộc lý do); nhãn "Gửi lại sau chỉnh sửa"; tỷ lệ chỗ trong đề tài của bộ môn đã có sinh viên, số sinh viên toàn trường chưa có đề tài |
| **Phân công đề tài** (`assign.html`) — mới | CNBM, Giáo vụ (chỉ xem) | Sinh viên **toàn trường** chưa có đề tài (chương trình / lớp, tình trạng nguyện vọng: chưa gửi / còn chờ / bị từ chối hết), lọc theo chương trình (IT1, IT2, IT-E6, IT-E10, IT-EP…); số chỗ trống. CNBM: **Phân công** vào đề tài còn chỗ **của bộ môn mình** (chỉ sau khi hết mốc đăng ký); chọn trùng sinh viên với CNBM khác → báo rõ ai đã phân công; tự tải lại khi quay lại tab |
| **Tổng quan** (`dashboard.html`) | SV, GV, CNBM | SV: đề tài được nhận + GVHD, hoặc đếm ngược hạn đăng ký; nhắc "nguyện vọng chưa gửi". GV: số đề tài, sinh viên đã nhận / tổng chỗ, NV chờ duyệt. CNBM: đề tài chờ duyệt, chỗ trong đề tài của bộ môn đã có sinh viên, số sinh viên toàn trường chưa có đề tài (link sang Phân công) |

Mỗi thao tác duyệt / nhận / từ chối / phân công đều gửi **thông báo** cho người liên quan (khối Thông báo ở trang Tổng quan).

---

## 3. Quyết định nghiệp vụ đã chốt trong sprint

| # | Vấn đề | Quyết định |
|---|---|---|
| Q1 | Số nguyện vọng | Sinh viên đăng ký **1 đến 3** nguyện vọng, có thứ tự |
| Q2 | Ai nhận khi nhiều giảng viên cùng có NV của một sinh viên | **Phương án B — NV trên được xét trước**: giảng viên chỉ *nhận* được NV k khi NV 1..k-1 của sinh viên đã có kết quả (bị từ chối / huỷ). Từ chối luôn được. **Hết mốc đăng ký thì mở khoá hết.** Không ghi tên giảng viên NV1 trên dòng bị khoá. (Đã cân nhắc A: ai nhận trước được trước; C: xét theo vòng — xem mục 3 file luồng) |
| Q3 | Sinh viên lười bấm lưu khi chọn nhiều đề tài | Chọn đề tài ở **Danh sách đề tài** (bản nháp, lưu trên trình duyệt), **Xem lại & gửi** ở trang Đăng ký. Giảng viên chỉ thấy khi sinh viên gửi. Có nhắc "chưa gửi" ở 3 trang |
| Q4 | Trang đăng ký có chọn đề tài không | **Không** — chỉ chọn ở Danh sách đề tài; trang đăng ký chỉ xem lại, sắp thứ tự, ghi chú, gửi (tránh lẫn hai nghiệp vụ) |
| Q5 | Ghi chú cho giảng viên | Giữ, ≤ 250 ký tự / NV; dùng để nêu kinh nghiệm hoặc **đề xuất ý tưởng / hướng làm** (đề tài mở) |
| Q6 | Tách "Lưu nháp" và "Gửi duyệt" cho đề tài của giảng viên | **Không tách** (database không có trạng thái nháp; tránh đề tài kẹt không ai duyệt). Đặt tên nút theo đúng việc |
| Q7 | Chủ nhiệm bộ môn | Mỗi bộ môn 1 CNBM; CNBM duyệt đề tài **của bộ môn mình** và quản lý **chỗ trong đề tài của bộ môn mình**. Demo: `duc.tv` (Bộ môn An ninh mạng), `ngoc.tn` (Bộ môn Hệ thống nhúng); Sprint 5 thêm `dung.ct` (Bộ môn Khoa học dữ liệu) |
| Q8 | Sinh viên không có đề tài khi hết đợt | CNBM phân công (theo PB-09), **chỉ sau khi hết mốc đăng ký**, **không cần giảng viên đồng ý** (giảng viên được thông báo) |
| Q9 | Sinh viên thuộc bộ môn nào? | Ngành IT có nhiều chương trình (IT1, IT2, IT-E6, IT-E7, IT-E10, IT-EP…), nhiều chương trình **không gắn rõ với một bộ môn** → **không phân công theo bộ môn của sinh viên**. Chọn **hướng A**: CNBM thấy **sinh viên toàn trường** chưa có đề tài, chỉ xếp vào **đề tài còn chỗ của bộ môn mình**; **giáo vụ xem** danh sách để đôn đốc. Đã cân nhắc B (giáo vụ phân công toàn bộ — lệch PB-09, giáo vụ không nắm chuyên môn) và C (danh mục ngành → bộ môn — cần sửa database và bảng ánh xạ thật của trường; để sau). Khoa trong hồ sơ sinh viên chỉ để tham khảo; thống kê của CNBM đổi sang *chỗ trong đề tài của bộ môn* |
| Q10 | Hai CNBM cùng chọn một sinh viên | **Ai phân công trước được**; người sau bị chặn với thông báo nói rõ đề tài + người + thời điểm; danh sách tự tải lại (sau lỗi và khi quay lại tab). Database chặn cả trường hợp bấm đúng cùng lúc (khoá duy nhất sinh viên–đợt). Không làm "giữ chỗ" |
| Q11 | Mốc thời gian | Giữ quy tắc Sprint 2: mốc đề xuất và mốc đăng ký **không chồng nhau**. Tạo đề tài mới chỉ trong mốc đề xuất; đề tài bị yêu cầu sửa sửa được tới hết mốc đăng ký; duyệt đề tài / xét NV không khoá theo mốc |
| Q12 | Trạng thái đề tài | Theo database: `PENDING_APPROVAL → APPROVED / REVISION_REQUESTED / REJECTED` (không dùng `DRAFT` / `REVISION_REQUIRED` như bản backlog cũ) |

---

## 4. Backend

File mới: `backend/app/api/routes/topics.py`, `backend/app/schemas/topic.py`. Đăng ký router trong `backend/app/main.py`.

| Endpoint | Vai trò | Mục đích |
|---|---|---|
| `GET /api/topics` | Mọi vai trò | Đề tài đã duyệt của đợt hiện tại (+ `my_registration` cho sinh viên) |
| `GET /api/topics/mine` | Giảng viên | Đề tài của mình, mọi trạng thái, kèm lịch sử duyệt, sinh viên đã nhận |
| `GET /api/topics/review` | CNBM | Đề tài của bộ môn + thống kê: chỗ trong đề tài của bộ môn (`seats_total`, `seats_taken`), sinh viên toàn trường chưa có đề tài |
| `POST /api/topics`, `PUT /api/topics/{id}`, `DELETE /api/topics/{id}` | Giảng viên | Đề xuất / sửa (gửi lại) / xoá đề tài |
| `POST /api/topics/{id}/review` | CNBM cùng bộ môn | Duyệt / từ chối / yêu cầu sửa |
| `GET /api/registrations/me`, `PUT /api/registrations/me` | Sinh viên | Xem / gửi danh sách nguyện vọng (thay toàn bộ NV đang chờ) |
| `POST /api/registrations/{id}/cancel` | Sinh viên | Huỷ một NV đang chờ |
| `GET /api/registrations/incoming` | Giảng viên | NV vào các đề tài của mình (+ `waiting_for_rank`) |
| `POST /api/registrations/{id}/decision` | Giảng viên chủ đề tài | Nhận / từ chối |
| `GET /api/assignments` | CNBM, Giáo vụ | Sinh viên toàn trường chưa có đề tài + đề tài còn chỗ (CNBM: của bộ môn mình; giáo vụ: toàn trường, `can_assign = false`) |
| `POST /api/assignments` | CNBM | Phân công sinh viên vào đề tài còn chỗ của bộ môn mình; trùng với CNBM khác → 409 nói rõ ai đã phân công |

Điểm kỹ thuật:
- **Chống vượt số lượng / nhận trùng:** khoá dòng đề tài bằng `SELECT … FOR UPDATE` khi nhận / phân công; khoá duy nhất `(student_id, period_id)` ở `thesis_project_members` chặn hai người cùng xếp một sinh viên; trigger MySQL có sẵn (`trg_topic_reg_bi/bu`) là lớp chặn cuối.
- **Phần chung "xếp sinh viên vào đề tài"** (`_admit_student`): tạo đồ án nếu chưa có (GVHD = giảng viên của đề tài), thêm thành viên, tự huỷ NV khác, tự từ chối NV còn chờ khi đề tài vừa đủ — dùng chung cho *giảng viên nhận* và *CNBM phân công*.
- **Lỗi thân thiện:** lỗi trigger / ràng buộc MySQL đổi thành 409 kèm thông báo tiếng Việt; dữ liệu sai trả 422 với thông báo tiếng Việt.
- **Thông báo** (`notifications`): `TOPIC_SUBMITTED`, `TOPIC_REVIEWED`, `REGISTRATION_APPROVED`, `REGISTRATION_REJECTED`, `TOPIC_ASSIGNED`.
- Phân công ghi thêm một dòng nguyện vọng `APPROVED` (ghi chú "Chủ nhiệm bộ môn phân công") để số chỗ và lịch sử thống nhất với luồng thường.

---

## 5. Database & dữ liệu demo

- **Không đổi schema** (`01-schema.sql` giữ nguyên) — các bảng `topics`, `topic_reviews`, `topic_registrations` (có `preference_rank` 1–3), `thesis_projects`, `thesis_project_members` đã đủ.
- **Viết lại `03-seed-demo.sql`:**
  - 7 giảng viên theo trang "Định hướng đề tài" (giữ id cũ để dữ liệu Sprint 4–5 — tiến độ, hội đồng, điểm — vẫn đúng); 2 CNBM.
  - 20 sinh viên (8 cũ đổi email theo quy ước + 12 mới), MSSV `2022xxxx` / `2023xxxx`, lớp theo chương trình thật: `IT1-01 K67`, `IT2-02 K68`, `IT-E6 01 K68`, `IT-E7 01 K68`, `IT-E10 01 K67`, `IT-EP 01 K67`…
  - 26 đề tài kỳ hiện tại (20 đã duyệt, 3 chờ duyệt, 2 cần sửa, 1 từ chối) + lịch sử duyệt.
  - 25 nguyện vọng đủ trạng thái, gồm các tình huống demo: đề tài 1 chỗ có 3 NV chờ, NV2 chờ NV1, sinh viên đã được nhận, sinh viên chưa đăng ký.
  - Mốc: đề xuất 23/11–05/12/2026 (đã đóng), đăng ký 06/12–20/12/2026 (đang mở).
- Quy ước email: giảng viên `ten.<chữ cái đầu họ+đệm>@demo.edu.vn`; sinh viên thêm 6 số cuối MSSV, `@sis.demo.edu.vn`. Bảng tài khoản: [README gốc](../README.md#tài-khoản-demo).
- **Tài khoản demo cũ (`an.tran`, `binh.le`, `sv01`…) không còn** → ai đã chạy DB cũ cần `docker compose down -v && docker compose up -d --build`.

---

## 6. Frontend

- 6 trang Sprint 3 (mục 2), CSS chung `css/pages/topics.css`, tiện ích chung `js/topic-ui.js`:
  - `GPM.topicUI.matcher / highlight` — tìm kiếm xếp hạng + tô chữ khớp (không phân biệt dấu, chỉ tô đầu từ);
  - `GPM.prefDraft` — bản nháp nguyện vọng trên trình duyệt (`localStorage`, theo tài khoản + đợt);
  - khối báo mốc thời gian, số chỗ, lịch sử duyệt, mô tả thu gọn "Xem thêm".
- `js/data.js`: thêm `GPM.data.topics / registrations / assignments`; khối "trọng tâm" trang Tổng quan dùng API thật.
- `js/layout.js`: 6 trang bật `ready: true`, thêm mục menu *Phân công đề tài*.
- Đổi số phiên bản `?v=` ở mọi trang HTML (hiện `20261206f`) để trình duyệt tải bản mới.

---

## 7. Kiểm thử đã thực hiện

### 7.1 Unit test backend — 11 test, đều đạt

Chạy: `docker compose exec backend python -m unittest discover -s tests -v` (SQLite trong bộ nhớ, không cần MySQL). Danh sách và nội dung từng test: xem [file luồng & kiểm thử, mục 6](sprint3_luong_hoat_dong_va_kiem_thu.md#6-unit-test-tự-động).

| File | Số test | Phạm vi |
|---|---|---|
| `backend/tests/test_api.py` | 5 | Sprint 2 (đăng nhập, tài khoản, học kỳ, thông báo) — vẫn đạt sau thay đổi |
| `backend/tests/test_sprint3.py` (mới) | 6 | Đề xuất & duyệt đề tài, quy tắc đăng ký NV, xét NV (tự huỷ / đủ người), NV trên xét trước, phân công, thiếu đợt hiện tại |

### 7.2 Kiểm thử API trên MySQL thật

Gọi API trên stack Docker (MySQL 8.4 + trigger + `FOR UPDATE`): lưu NV, nhận vào đề tài 1 chỗ (2 NV khác tự bị từ chối), nhận lại (409), tạo đề tài ngoài mốc (400), duyệt sai bộ môn (403), thiếu lý do (422). **Phát hiện và sửa:** alias SQL `dec` là từ khoá MySQL (SQLite không báo) → API nguyện vọng trả 500.

### 7.3 Kiểm thử giao diện tự động (jsdom)

Chạy từng trang với tài khoản demo, bấm / nhập / gửi như người dùng, gọi backend thật:
- Mở 13 trang theo các vai trò: không lỗi JavaScript, đúng nội dung.
- Luồng chọn → xem lại → gửi nguyện vọng (17 kiểm tra), NV2 chờ NV1 (7), phân công (11 — gồm giáo vụ chỉ xem, hai CNBM chọn trùng một sinh viên, thống kê theo chỗ), tìm kiếm xếp hạng / tô chữ, sửa & gửi lại đề tài, duyệt đề tài, nhận / từ chối có lý do.
- **Phát hiện và sửa:** đọc ô form bằng `form.title` trùng thuộc tính sẵn có; tô chữ khớp quá rộng ("ảo" tô cả "giáo"); xếp hạng tìm kiếm khớp giữa từ ("ao" trong "tạo").

### 7.4 Người dùng kiểm tra tay

Đã chạy thử các kịch bản chính trên trình duyệt thật; góp ý đã xử lý: xếp kết quả tìm kiếm, ô tìm trong form đăng ký (sau đó bỏ hẳn, chọn đề tài chỉ ở Danh sách đề tài), luồng giỏ nguyện vọng, quy tắc NV trên xét trước, phân công sinh viên chưa có đề tài, sinh viên nhiều chương trình không gắn với bộ môn (đổi sang phân công theo chỗ trong đề tài của bộ môn), hai CNBM chọn trùng một sinh viên.

Chưa có test riêng cho trường hợp hai CNBM bấm **đúng cùng một lúc** (database chặn bằng khoá duy nhất; cùng cơ chế với giảng viên nhận trùng). Trường hợp chọn trùng nối tiếp (danh sách cũ) đã có trong unit test và kiểm thử giao diện.

---

## 8. Hạn chế / để sau

| # | Nội dung | Ghi chú |
|---|---|---|
| H1 | Bản nháp nguyện vọng chỉ lưu trên trình duyệt | Đổi máy thì không thấy bản nháp (bản đã gửi vẫn còn). Muốn theo tài khoản cần thêm bảng / trạng thái mới |
| H2 | Mốc đề xuất và đăng ký không chồng nhau | Demo tạo đề tài mới hoặc phân công: giáo vụ phải dời mốc |
| H3 | Bộ môn của sinh viên chưa có nguồn chuẩn | Hiện chỉ là ô nhập khi tạo tài khoản, không dùng để phân công. Muốn suy ra từ ngành / chương trình (IT1 → KHMT, IT-E10 → …) cần thêm danh mục ngành và bảng ánh xạ thật của trường (hướng C, sprint sau) |
| H4 | Chế độ xem thử `?preview=` | Chưa có dữ liệu mẫu cho 6 trang Sprint 3 (chỉ chạy với API thật) |
| H5 | Học vị giảng viên | Để trống trong dữ liệu demo |
| H6 | Xét theo vòng (phương án C) | Chưa làm; có thể nâng cấp ở sprint sau nếu khoa cần ngày công bố kết quả |

---

## 9. File thay đổi

**Mới**
- Backend: `app/api/routes/topics.py`, `app/schemas/topic.py`, `tests/test_sprint3.py`
- Frontend: `topics.html`, `registration.html`, `my-topics.html`, `review-registrations.html`, `topic-review.html`, `assign.html`; `js/pages/{topics,registration,my-topics,review-registrations,topic-review,assign}.js`; `js/topic-ui.js`; `css/pages/topics.css`
- Tài liệu: `docs/sprint3_bao_cao_cong_viec.md`, `docs/sprint3_luong_hoat_dong_va_kiem_thu.md`

**Sửa**
- Backend: `app/main.py` (đăng ký router), `tests/test_api.py` (thêm cột / bảng vào schema SQLite của test), `README.md`
- Database: `db/init/03-seed-demo.sql`
- Frontend: `js/data.js`, `js/layout.js`, `js/icons.js`, `js/pages/dashboard.js`, `dashboard.html` và các trang HTML cũ (đổi `?v=`), `README.md`
- Gốc: `README.md` (tài khoản demo, mốc thời gian), `run-demo.sh` (tài khoản in ra)
