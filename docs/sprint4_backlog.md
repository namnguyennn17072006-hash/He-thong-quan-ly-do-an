# Sprint 4 — Sprint Backlog: Tiến độ đồ án

**Sprint 4: Theo dõi tiến độ đồ án** (EP3/EP5 — US3.1, US3.2, US3.3 / US-5.1–US-5.6 & US-4.1–US-4.2)
Nhánh: `feature/sprint-4`, `feature/sprint-4-backend` — **Đã hoàn thành và gộp vào `main`** (PR #5 `610b172`, PR #8 `4362710`; 5/5 unit test `test_sprint4.py` đạt).
Thời gian thực hiện: 11/12 – 12/12/2026.

Tài liệu liên quan:
- Luồng chi tiết: AD5, AD6, AD7 trong [`docs/diagrams/activity-diagram.md`](diagrams/activity-diagram.md)
- Bảng dữ liệu: mục 6 (Tiến độ) và mục 7 (Lịch họp) trong [`database/db/init/01-schema.sql`](../database/db/init/01-schema.sql)
- Tổng hợp các Sprint & tiến độ: [`sprint_backlogs.md`](sprint_backlogs.md), [`sprint_progress.md`](sprint_progress.md)
- Cách viết theo mẫu Sprint 3: [`sprint3_bao_cao_cong_viec.md`](sprint3_bao_cao_cong_viec.md), [`sprint3_luong_hoat_dong_va_kiem_thu.md`](sprint3_luong_hoat_dong_va_kiem_thu.md)

Cả 15 quyết định ở mục 4 đã được nhóm chốt ngày 11/12/2026.

---

## 1. Mục tiêu sprint

Sau Sprint 4, giảng viên hướng dẫn (GVHD) và nhóm sinh viên theo dõi được toàn bộ quá trình làm đồ án ngay trên hệ thống:

1. GVHD lập **mốc tiến độ** và **giao task**; sinh viên cập nhật trạng thái, hệ thống tự đánh dấu task **quá hạn**.
2. Sinh viên **nộp báo cáo** theo mốc (file hoặc link); GVHD **duyệt** hoặc **yêu cầu sửa**; nộp lại tạo **phiên bản mới**.
3. GVHD mở **khung giờ họp**; nhóm sinh viên **đặt lịch**, không hai nhóm nào đặt trùng một slot; huỷ theo quy tắc 24 giờ.
4. Mọi thao tác trên đều gửi **thông báo** cho người liên quan.

---

## 2. Tóm tắt backlog

| Task | Nội dung | User story | Ưu tiên | Điểm | Trạng thái |
|---|---|---|:-:|:-:|:-:|
| **S4.1** | Mốc tiến độ & task | S4.1-1 → S4.1-4 | Cao | 13 | Hoàn thành |
| **S4.2** | Báo cáo tiến độ | S4.2-1 → S4.2-4 | Cao | 13 | Hoàn thành |
| **S4.3** | Lịch họp với GVHD | S4.3-1 → S4.3-4 | Trung bình | 13 | Hoàn thành |
| **S4.4** | Thông báo & trang Tổng quan | S4.4-1 → S4.4-2 | Trung bình | 5 | Hoàn thành |
| | | | | **44** | |

*Điểm (story point) ước lượng theo dãy 1, 2, 3, 5, 8: càng lớn càng tốn công. Cả nhóm ước lượng lại ở buổi lập kế hoạch sprint.*

---

## 3. User stories và tiêu chí chấp nhận

### S4.1 — Mốc tiến độ & task (US3.1)

#### S4.1-1 · Xem danh sách nhóm đồ án — 2 điểm
> **Là** giảng viên hướng dẫn, **tôi muốn** thấy danh sách các nhóm đồ án mình hướng dẫn **để** chọn nhóm cần theo dõi.

- [x] GV chỉ thấy nhóm mình là GVHD (`thesis_projects.advisor_id`).
- [x] Sinh viên vào thẳng nhóm của mình trong đợt hiện tại; chưa có nhóm thì giao diện (`progress.js`, `reports.js`, `meetings.js`) hiện tiêu đề **"Bạn chưa có nhóm đồ án"** kèm link sang trang Đăng ký nguyện vọng (API `GET /api/projects/me` trả `"Bạn chưa có đề tài trong đợt đồ án hiện tại"`).
- [x] Giáo vụ thấy mọi nhóm của đợt hiện tại; CNBM thấy nhóm có đề tài thuộc bộ môn mình. Cả hai **chỉ xem**.
- [x] Mỗi nhóm hiện: tên đề tài, thành viên, số task quá hạn, số báo cáo chờ duyệt.

#### S4.1-2 · Tạo mốc tiến độ — 3 điểm
> **Là** GVHD, **tôi muốn** tạo các mốc tiến độ theo tuần hoặc theo tháng cho nhóm **để** nhóm biết khi nào phải hoàn thành phần việc nào.

- [x] Mốc gồm: tiêu đề (bắt buộc), mô tả, loại (`WEEKLY` / `MONTHLY` / `CUSTOM`), hạn (`due_date`, bắt buộc).
- [x] **Tạo hàng loạt:** chọn loại tuần/tháng, ngày bắt đầu, số mốc (1–20) → hệ thống sinh sẵn các mốc "Tuần 1, Tuần 2…" cách đều; GV sửa lại tiêu đề sau.
- [x] GV sửa được mốc bất kỳ lúc nào.
- [x] Xoá mốc: xem R5.
- [x] Mốc hiện theo thứ tự hạn, mốc đã qua hạn hiện khác màu.

#### S4.1-3 · Giao task — 5 điểm
> **Là** GVHD, **tôi muốn** giao task cho từng sinh viên hoặc cả nhóm, có hạn và mức ưu tiên, **để** chia nhỏ công việc và theo dõi ai đang làm gì.

- [x] Task gồm: tiêu đề (bắt buộc), mô tả, mức ưu tiên (`LOW` / `MEDIUM` / `HIGH`), hạn (bắt buộc), mốc (không bắt buộc), người nhận (một sinh viên trong nhóm, hoặc để trống = **cả nhóm**).
- [x] Người nhận phải thuộc nhóm; mốc phải thuộc cùng đồ án. Sai thì báo lỗi rõ ràng (database cũng chặn bằng khoá ngoại ghép).
- [x] Giao xong → thông báo `TASK_ASSIGNED` tới người nhận (cả nhóm nếu để trống).
- [x] GV sửa và xoá được task của nhóm mình.
- [x] Danh sách task lọc được theo mốc, người nhận, trạng thái, "chỉ task quá hạn".

#### S4.1-4 · Sinh viên cập nhật trạng thái task — 3 điểm
> **Là** sinh viên, **tôi muốn** tự chuyển task của mình sang "Đang làm" hoặc "Xong" **để** giảng viên biết tiến độ mà không cần nhắn tin.

- [x] Sinh viên đổi trạng thái `TODO → IN_PROGRESS → DONE` (và lùi `IN_PROGRESS → TODO`) cho task giao cho mình hoặc cho cả nhóm.
- [x] Sinh viên **không** sửa được tiêu đề, mô tả, hạn, ưu tiên, người nhận (API trả 403).
- [x] Chuyển sang `DONE` → lưu `completed_at`. Chỉ GV **mở lại** task đã `DONE` (xoá `completed_at`).
- [x] Task có `deadline < hiện tại` và chưa `DONE` hiện nhãn **Quá hạn** (tính khi đọc, không lưu DB).

### S4.2 — Báo cáo tiến độ (US3.2)

#### S4.2-1 · Nộp báo cáo theo mốc — 5 điểm
> **Là** sinh viên, **tôi muốn** nộp báo cáo tiến độ kèm file hoặc link cho từng mốc **để** GVHD đánh giá phần việc đã làm.

- [x] Báo cáo gồm: mốc (bắt buộc với báo cáo tiến độ), tiêu đề (bắt buộc), nội dung, ít nhất **1 đính kèm**.
- [x] Đính kèm là **file** PDF hoặc DOCX ≤ 20 MB, hoặc **link** bắt đầu bằng `http://` / `https://` (GitHub, Figma…). Một báo cáo có nhiều đính kèm.
- [x] Kiểm tra loại file theo nội dung (không chỉ đuôi file); sai loại / quá dung lượng → báo lỗi, không lưu gì.
- [x] Báo cáo và đính kèm lưu **trong cùng một transaction**: lỗi một phần thì huỷ cả.
- [x] Nộp sau hạn của mốc vẫn được, nhưng hiện nhãn **Nộp muộn**.
- [x] Nộp xong → thông báo `REPORT_SUBMITTED` tới GVHD.

#### S4.2-2 · Nộp lại khi bị yêu cầu sửa — 3 điểm
> **Là** sinh viên, **tôi muốn** nộp lại báo cáo sau khi GV yêu cầu sửa **để** bổ sung theo nhận xét mà vẫn giữ bản cũ để đối chiếu.

- [x] Chỉ nộp lại được khi phiên bản mới nhất của mốc đó đang `REVISION_REQUESTED`.
- [x] Nộp lại = **dòng mới**, `version_no + 1`; bản cũ giữ nguyên, không sửa.
- [x] Khi bản mới nhất đang `SUBMITTED` (chờ duyệt) hoặc đã `APPROVED` → không nộp thêm được, nút nộp mờ kèm lý do.

#### S4.2-3 · GV duyệt hoặc yêu cầu sửa — 3 điểm
> **Là** GVHD, **tôi muốn** xem báo cáo, tải file, rồi duyệt hoặc yêu cầu sửa kèm nhận xét **để** nhóm biết cần làm gì tiếp.

- [x] GV thấy danh sách báo cáo chờ duyệt của các nhóm mình hướng dẫn.
- [x] Hai lựa chọn: **Duyệt** (`APPROVED`) hoặc **Yêu cầu sửa** (`REVISION_REQUESTED`). Yêu cầu sửa **bắt buộc** nhận xét.
- [x] Lưu `feedback`, `reviewed_by`, `reviewed_at`; chỉ duyệt được bản đang `SUBMITTED`.
- [x] Duyệt xong → thông báo `REPORT_REVIEWED` tới cả nhóm.

#### S4.2-4 · Xem lịch sử báo cáo — 2 điểm
> **Là** thành viên nhóm, GVHD, CNBM hoặc giáo vụ, **tôi muốn** xem các phiên bản báo cáo theo từng mốc **để** nắm quá trình làm đồ án.

- [x] Báo cáo nhóm theo mốc; mỗi mốc liệt kê các phiên bản, mới nhất ở trên, kèm trạng thái và nhận xét.
- [x] Tải file chỉ dành cho người có quyền xem nhóm đó (thành viên, GVHD, CNBM bộ môn, giáo vụ, và `ADMIN` qua API); người khác → 403.
- [x] Báo cáo cuối kỳ (`FINAL`, không gắn mốc) hiện riêng một mục: xem R11.

### S4.3 — Lịch họp với GVHD (US3.3)

#### S4.3-1 · GV mở khung giờ rảnh — 5 điểm
> **Là** GVHD, **tôi muốn** mở một khung giờ rảnh và để hệ thống tự chia thành các slot 30 phút **để** các nhóm tự chọn giờ họp.

- [x] Nhập: ngày, giờ bắt đầu, giờ kết thúc, hình thức **Online** (nhập link họp) hoặc **Trực tiếp** (chọn phòng, bắt buộc), nội dung dự kiến.
- [x] Hệ thống chia thành các slot 30 phút liên tiếp; phần lẻ dưới 30 phút bị bỏ.
- [x] Chỉ tạo slot **trong tương lai**. Slot trùng giờ bắt đầu với slot đã có của chính GV → bỏ qua và báo "đã có slot lúc …".
- [x] Link họp online do GV **nhập tay** (xem Q12).

#### S4.3-2 · Xem lịch dạng tuần — 3 điểm
> **Là** sinh viên hoặc GVHD, **tôi muốn** xem lịch họp theo tuần **để** thấy ngay giờ nào còn trống, giờ nào đã có nhóm đặt.

- [x] Lịch tuần, chuyển được tuần trước / tuần sau.
- [x] Sinh viên chỉ thấy slot của **GVHD nhóm mình**. Màu: trống / nhóm mình đã đặt / nhóm khác đã đặt (không hiện tên nhóm khác) / đã huỷ.
- [x] GV thấy tất cả slot của mình, kèm tên nhóm đã đặt.

#### S4.3-3 · Sinh viên đặt slot — 3 điểm
> **Là** sinh viên, **tôi muốn** đặt một slot trống của GVHD **để** hẹn họp với thầy/cô.

- [x] Chỉ đặt slot `AVAILABLE`, trong tương lai, của GVHD nhóm mình.
- [x] Mỗi nhóm có tối đa **1 lịch họp sắp diễn ra** với GVHD (Q14).
- [x] Hai sinh viên bấm đặt cùng lúc → **chỉ một người thành công**; người kia nhận "Slot vừa có nhóm khác đặt, chọn slot khác" và lịch tự tải lại.
- [x] Đặt xong → slot `BOOKED` (lưu `project_id`, `booked_by`, `booked_at`); thông báo `MEETING_BOOKED` tới GV và các thành viên còn lại.

#### S4.3-4 · Huỷ lịch họp — 2 điểm
> **Là** sinh viên hoặc GVHD, **tôi muốn** huỷ lịch họp khi có việc đột xuất **để** người kia biết và slot không bị bỏ phí.

- [x] Sinh viên trong nhóm huỷ được lịch nhóm mình đã đặt nếu còn **ít nhất 24 giờ** trước giờ họp → slot trở lại `AVAILABLE`, thông báo `MEETING_CANCELLED` tới GV.
- [x] Còn dưới 24 giờ → nút huỷ mờ, ghi "Còn dưới 24 giờ, liên hệ giảng viên để huỷ"; gọi API thẳng cũng bị chặn.
- [x] GV huỷ hoặc xoá slot bất kỳ lúc nào (xem Q13); slot đã có nhóm đặt → thông báo `MEETING_CANCELLED` tới cả nhóm.
- [x] Mốc 24 giờ là cấu hình `meeting_cancel_min_hours: int = 24` trong lớp `Settings` của `backend/app/core/config.py` (đổi được qua biến môi trường `MEETING_CANCEL_MIN_HOURS`).

### S4.4 — Thông báo & trang Tổng quan

#### S4.4-1 · Thông báo — 3 điểm
> **Là** người dùng, **tôi muốn** thấy thông báo mới và đánh dấu đã đọc **để** không bỏ sót việc cần làm.

- [x] Biểu tượng chuông trên thanh trên, kèm số thông báo chưa đọc.
- [x] Bấm vào thông báo → đánh dấu đã đọc và mở đúng trang liên quan (task, báo cáo, lịch họp).
- [x] Nút "Đánh dấu tất cả đã đọc".
- [x] Dùng lại bảng `notifications` và API `GET /api/announcements` đã có; bổ sung API đánh dấu đã đọc.

#### S4.4-2 · Khối "trọng tâm" ở trang Tổng quan — 2 điểm
> **Là** sinh viên hoặc giảng viên, **tôi muốn** thấy ngay việc gấp nhất khi đăng nhập **để** không phải mở từng trang.

- [x] Sinh viên: task sắp đến hạn (7 ngày tới) và task quá hạn, lịch họp sắp tới, báo cáo bị yêu cầu sửa.
- [x] Giảng viên: báo cáo chờ duyệt, lịch họp sắp tới, nhóm có task quá hạn.

---

## 4. Quyết định nghiệp vụ

| # | Vấn đề | Quyết định | |
|---|---|---|:-:|
| Q1 | GV có được duyệt báo cáo tiến độ? | **Có**: duyệt hoặc yêu cầu sửa, kèm nhận xét. Bổ sung quyền `U/A` trên `PROGRESS_REPORT` cho GV | Chốt |
| Q2 | SV có được cập nhật task? | **Chỉ đổi trạng thái** task của mình hoặc của cả nhóm; các trường khác chỉ GV sửa. Chỉ GV mở lại task đã `DONE` | Chốt |
| Q3 | SV có được huỷ lịch họp đã đặt? | **Có, nếu còn ≥ 24 giờ**. Sát giờ hơn thì liên hệ GV; GV huỷ lúc nào cũng được. Mốc 24 giờ là hằng số cấu hình | Chốt |
| Q4 | Quá hạn | Không lưu DB; tính khi đọc: `deadline < hiện tại` và chưa `DONE` | Chốt |
| Q5 | Nộp lại báo cáo | Tạo phiên bản mới (`version_no + 1`), không sửa bản cũ | Chốt |
| Q6 | Đính kèm | File PDF / DOCX ≤ 20 MB, hoặc link `http(s)://` | Chốt |
| Q7 | Mô hình lịch họp | Giống đặt lịch họp giữa các nhóm trong công ty: GV mở khung giờ, hệ thống chia slot 30 phút, mỗi slot một nhóm | Chốt |
| Q8 | Ai lập mốc và giao task | Chỉ **GVHD của nhóm**. CNBM và giáo vụ chỉ xem (đúng quyền `R` hiện có) | Chốt |
| Q9 | Phạm vi xem của CNBM / giáo vụ | Giáo vụ: mọi nhóm của đợt. CNBM: nhóm có đề tài thuộc bộ môn mình (giống Q7 của Sprint 3) | Chốt |
| Q10 | Đồ án ở trạng thái nào thì còn thao tác được | `IN_PROGRESS` và `ELIGIBLE_FOR_DEFENSE`: thao tác bình thường. `DEFENDED` / `CANCELLED`: chỉ xem | Chốt |
| Q11 | Nộp lại khi bản mới nhất chưa được duyệt | **Không**: chỉ nộp lại khi bị yêu cầu sửa, tránh GV phải đọc nhiều bản cùng lúc | Chốt |
| Q12 | Link họp online | GV **nhập tay** (Google Meet / Teams). Không tích hợp API tạo link tự động: cần tài khoản Google Workspace, để sau | Chốt |
| Q13 | GV huỷ slot | Slot **trống** → xoá hẳn. Slot **đã có nhóm đặt** → chuyển `CANCELLED` để giữ lịch sử. Tạo lại slot cùng giờ → dùng lại dòng `CANCELLED` (vì DB không cho trùng `lecturer_id + start_at`) | Chốt |
| Q14 | Số lịch họp một nhóm được giữ | Tối đa **1 lịch sắp diễn ra**, tránh một nhóm giữ hết slot | Chốt |
| Q15 | Báo cáo cuối kỳ (`FINAL`) | Dùng chung luồng nộp/duyệt, không gắn mốc; **chỉ nộp trong mốc "Nộp báo cáo cuối kỳ"** của đợt (`period_milestones.type = REPORT_SUBMISSION`) | Chốt |

---

## 5. Quy tắc nghiệp vụ

| # | Quy tắc |
|---|---|
| R1 | Chỉ thành viên nhóm, GVHD, CNBM bộ môn và giáo vụ (cùng `ADMIN` qua API theo `_require_project_view`, dù giao diện ẩn menu với `ADMIN`) xem/tải được dữ liệu tiến độ của nhóm; người khác → 403 |
| R2 | Chỉ GVHD của nhóm tạo / sửa / xoá mốc, task, slot họp của mình |
| R3 | Mốc: tiêu đề ≥ 3 ký tự, bắt buộc hạn; tạo hàng loạt 1–20 mốc |
| R4 | Task: tiêu đề ≥ 3 ký tự, bắt buộc hạn; người nhận phải thuộc nhóm (hoặc để trống = cả nhóm); mốc phải thuộc cùng đồ án |
| R5 | Xoá mốc **đã có báo cáo** → chặn. Mốc chỉ có task → hỏi xác nhận, xoá kèm các task trong mốc |
| R6 | SV chỉ đổi trạng thái task của mình / của cả nhóm; `DONE` thì lưu `completed_at`; chỉ GV mở lại task `DONE` |
| R7 | Báo cáo tiến độ bắt buộc gắn mốc và có ≥ 1 đính kèm; file PDF/DOCX ≤ 20 MB; link bắt đầu `http(s)://` |
| R8 | Nộp lại chỉ khi bản mới nhất `REVISION_REQUESTED`; bản mới có `version_no + 1` |
| R9 | GV chỉ duyệt bản đang `SUBMITTED` của nhóm mình; yêu cầu sửa bắt buộc nhận xét |
| R10 | Slot: 30 phút, trong tương lai, không trùng giờ bắt đầu với slot khác của cùng GV; trực tiếp phải có phòng, online phải có link |
| R11 | Báo cáo `FINAL` chỉ nộp trong mốc `REPORT_SUBMISSION` của đợt |
| R12 | SV chỉ đặt slot `AVAILABLE` của GVHD nhóm mình; mỗi nhóm tối đa 1 lịch sắp diễn ra; hai người đặt cùng lúc → một người thành công |
| R13 | SV huỷ lịch khi còn ≥ `MEETING_CANCEL_MIN_HOURS` (24) giờ; GV huỷ bất kỳ lúc nào |
| R14 | Đồ án `DEFENDED` / `CANCELLED`: mọi thao tác ghi bị chặn, chỉ xem |

---

## 6. Các trường hợp phải bị chặn (gợi ý cho test case)

Tài khoản theo dữ liệu mẫu, mật khẩu chung `Password@123`.

| # | Đăng nhập | Làm | Kết quả đúng |
|---|---|---|---|
| C1 | `duc.nm224012` (SV nhóm 1) | Sửa hạn của một task | Không có ô sửa; gọi API thẳng → 403 |
| C2 | `manh.nd224810` (SV nhóm 2) | Mở tiến độ của nhóm 1 | "Bạn không có quyền xem nhóm này" |
| C3 | `thanh.nt` (GVHD nhóm 1) | Giao task cho `manh.nd224810` (không thuộc nhóm) | Báo người nhận không thuộc nhóm |
| C4 | `vui.lb` (GVHD nhóm 2) | Bấm **Yêu cầu sửa**, để trống nhận xét | "Nhập nhận xét để nhóm biết cần sửa gì" |
| C5 | `duc.nm224012` | Nộp file `.png` hoặc file PDF 25 MB | Báo sai loại / quá 20 MB, không lưu |
| C6 | `manh.nd224810` | Nộp lại khi báo cáo đang chờ duyệt | Nút nộp mờ, có lý do |
| C7 | `duc.nm224012` và `trang.tt224157` | Cùng bấm đặt một slot | Một người thành công, người kia được báo slot đã có nhóm đặt |
| C8 | `manh.nd224810` (SV nhóm 2) | Huỷ lịch họp nhóm 2 đã đặt (dữ liệu mẫu: còn khoảng 4–5 giờ) | Nút huỷ mờ: "Còn dưới 24 giờ, liên hệ giảng viên" |
| C9 | `ha.nguyen` (giáo vụ) | Mở trang tiến độ một nhóm | Xem được, không có nút tạo / sửa / xoá |
| C10 | `thanh.nt` | Mở slot trùng giờ bắt đầu với slot đã có | Báo "đã có slot lúc …", không tạo trùng |
| C11 | `manh.nd224810` | Đặt thêm một slot khi nhóm đã có lịch sắp diễn ra | Bị chặn: "Nhóm đã có lịch họp sắp diễn ra" (Q14) |

Người kiểm thử bổ sung thành 20–30 test case theo mẫu ở tài liệu phân công.

---

## 7. Thay đổi database & môi trường chạy

Schema (`01-schema.sql`) đã đủ bảng, **không cần sửa**. Cần sửa:

| File | Thay đổi |
|---|---|
| `database/db/init/02-seed-reference.sql` | Bảng `role_permissions`: GV trên `PROGRESS_REPORT` (resource 6) thêm `U`, `A`; SV trên `PROJECT_MILESTONE` (resource 5, gồm task) thêm `U` (ghi chú "U = đổi trạng thái task"); SV trên `MEETING_SLOT` (resource 7) thêm `U` (ghi chú "U = huỷ lịch trước 24 giờ") |
| `database/db/init/03-seed-demo.sql` | Thêm **vào cuối file**: slot họp trong tương lai tính theo `NOW()` (để ngày demo nào cũng có slot trống, slot đặt được và huỷ được); task có hạn trong tuần tới. Không ghi `id` cố định cho dòng mới để tránh trùng |
| File mẫu đính kèm | Thêm 3 file PDF/DOCX nhỏ trong `backend/uploads/demo/` khớp `storage_path` trong `03-seed-demo.sql` (`demo/bao_cao_tuan6.pdf`, `demo/bao_cao_tuan8_v2.docx`, `demo/bao_cao_tot_nghiep.pdf`) để demo tải file không lỗi |
| `docker-compose.yml` | Thêm volume cho `/app/backend/uploads` trong service `backend`, để file đã nộp không mất mỗi lần `docker compose up --build` |
| `.gitignore` | Thêm `backend/uploads/*` và ngoại lệ `!backend/uploads/demo/` |

Lưu ý: backend hiện kiểm tra quyền bằng `require_roles(...)` cộng kiểm tra "thuộc nhóm / là GVHD" trong từng API, **không đọc** bảng `role_permissions`. Sửa bảng này để tài liệu RBAC khớp với chức năng; việc chặn thật nằm ở backend.

---

## 8. API đã triển khai (35 endpoints Sprint 4)

Tiền tố `/api`, tổ chức thành 4 module route thực tế:
- `backend/app/api/routes/projects.py` (24 endpoints: đồ án, mốc tiến độ, task, báo cáo, đính kèm)
- `backend/app/api/routes/meetings.py` (8 endpoints: phòng họp & khung lịch họp 1-1)
- `backend/app/api/routes/announcements.py` (2 endpoints mới: đánh dấu đã đọc 1 / tất cả)
- `backend/app/api/routes/progress.py` (1 endpoint: `GET /api/progress/summary` cho khối trọng tâm tiến độ)

| Nhóm | Phương thức & đường dẫn | Ai gọi |
|---|---|---|
| Nhóm đồ án | `GET /api/projects` · `GET /api/projects/me` · `GET /api/projects/{id}` · `PATCH /api/projects/{id}/status` · `GET /api/projects/{id}/final-window` | GV, giáo vụ, CNBM, Admin · SV · GVHD (đổi trạng thái) |
| Mốc | `GET/POST /api/projects/{id}/milestones` · `POST /api/projects/{id}/milestones/bulk` · `PUT/DELETE /api/milestones/{id}` | GVHD (đọc: có quyền xem) |
| Task | `GET/POST /api/projects/{id}/tasks` · `PUT/DELETE /api/tasks/{id}` · `PATCH /api/tasks/{id}/status` | GVHD · SV (chỉ đổi trạng thái) |
| Báo cáo | `GET/POST /api/projects/{id}/reports` (multipart/JSON) · `GET /api/reports/{id}` · `POST /api/reports/{id}/review` | SV nộp · GVHD duyệt |
| Đính kèm / File | `POST /api/reports/{id}/attachments` · `POST /api/reports/{id}/attachments/upload` · `DELETE /api/attachments/{id}` · `GET /api/attachments/{id}` · `GET /api/attachments/{id}/download` | SV quản lý đính kèm khi `SUBMITTED` · người có quyền xem tải file |
| Lịch họp | `GET/POST /api/meeting-slots` · `PUT/DELETE /api/meeting-slots/{id}` · `POST /api/meeting-slots/{id}/book` · `POST /api/meeting-slots/{id}/cancel` · `POST /api/meeting-slots/{id}/cancel-booking` · `GET /api/rooms` | GV · SV |
| Tiến độ tổng quan | `GET /api/progress/summary` | Mọi người (theo vai trò) |
| Thông báo | `POST /api/announcements/{id}/read` · `POST /api/announcements/read-all` | Mọi người |

Loại thông báo (`notifications.type` → `ref_type`): `PROJECT_ELIGIBLE` → `PROJECT`; `MILESTONE_CREATED` → `PROJECT_MILESTONE` / `PROJECT`; `TASK_ASSIGNED`, `TASK_UPDATED` → `TASK`; `REPORT_SUBMITTED`, `REPORT_REVIEWED` → `PROGRESS_REPORT`; `MEETING_BOOKED`, `MEETING_UPDATED`, `MEETING_CANCELLED` → `MEETING_SLOT`. Các `ref_type` này đã có sẵn nhãn nguồn trong `announcements.py`.

---

## 9. Phân công & Trạng thái Thực hiện

Nhóm 4 người. **BE1, FE1** viết code; **BE2, FE2** review, đồng thời phụ trách test, dữ liệu mẫu và tài liệu. Toàn bộ khối lượng Backend & Frontend Sprint 4 đã hoàn tất và merge vào `main` qua **PR #5** (`610b172`) và **PR #8** (`4362710`).

| # | Việc | Làm | Review | Xong |
|---|---|---|---|:-:|
| 0.1 | Chốt thời gian sprint và phân công thực hiện | Cả nhóm | — | [x] |
| 0.2 | Chốt danh sách API (mục 8) và dữ liệu gửi/nhận | BE1 + FE1 | BE2 + FE2 | [x] |
| 0.3 | Sửa `02-seed-reference.sql`, `03-seed-demo.sql`, file mẫu, volume `uploads` (mục 7) | BE2 | BE1 | [x] |
| B1 | API nhóm đồ án (S4.1-1) | BE1 | BE2 | [x] |
| B2 | API mốc, kể cả tạo hàng loạt (S4.1-2) | BE1 | BE2 | [x] |
| B3 | API task + đổi trạng thái (S4.1-3, S4.1-4) | BE1 | BE2 | [x] |
| B4 | API nộp / nộp lại / duyệt báo cáo, lưu và tải file (S4.2) | BE1 | BE2 | [x] |
| B5 | API lịch họp: tạo khung giờ, đặt, huỷ 24 giờ (S4.3) | BE1 | BE2 | [x] |
| B6 | Tạo thông báo + API đánh dấu đã đọc + dữ liệu khối trọng tâm (S4.4) | BE1 | BE2 | [x] |
| T1 | `backend/tests/test_sprint4.py`: các trường hợp C1–C11 và quyền 401/403 | BE2 | BE1 | [x] |
| F1 | Menu "Tiến độ" trong `layout.js`, hàm gọi API trong `data.js`, dữ liệu giả trong `mock.js` | FE1 | FE2 | [x] |
| F2 | `progress.html`: nhóm, mốc, task (S4.1) | FE1 | FE2 | [x] |
| F3 | `reports.html`: nộp, lịch sử phiên bản, duyệt (S4.2) | FE1 | FE2 | [x] |
| F4 | `meetings.html`: lịch tuần, tạo khung giờ, đặt, huỷ (S4.3) | FE1 | FE2 | [x] |
| F5 | Chuông thông báo + khối trọng tâm ở `dashboard.js` (S4.4) | FE1 | FE2 | [x] |
| T2 | Kiểm thử tay theo 4 vai trò, cả màn hình nhỏ | FE2 | FE1 | [x] |
| D1 | Tổng hợp báo cáo & mức độ hoàn thành Sprint 4 *(đã gộp vào [`sprint_progress.md`](sprint_progress.md) thay vì tách 2 file riêng như Sprint 3)* | FE2 + BE2 | Cả nhóm | [x] |

**Thứ tự:** 0.1–0.3 → S4.1 (B1–B3, F1–F2) → S4.2 (B4, F3) → S4.3 (B5, F4) → S4.4 (B6, F5) → T1, T2, D1 và tập demo.

---

## 10. Định nghĩa hoàn thành (Definition of Done)

Một user story được coi là **Xong** khi:

1. Đạt mọi tiêu chí chấp nhận ở mục 3.
2. API có kiểm tra đăng nhập (401) và quyền (403), hiện trong tài liệu `/docs` (Swagger).
3. Có unit test cho luồng chính và các trường hợp bị chặn liên quan; toàn bộ test cũ (`test_api.py`, `test_sprint3.py`) vẫn đạt.
4. Trang giao diện dùng dữ liệu thật, có chế độ xem thử (`?preview=`), hiển thị đúng trên màn hình nhỏ.
5. Người review đã chạy thử và đánh dấu đạt.
6. Chạy được bằng `docker compose down -v` rồi `docker compose up -d --build` trên máy sạch.

---

## 11. Ngoài phạm vi Sprint 4

- Tự tạo link Google Meet / Teams (Q12).
- Gửi email; Sprint 4 chỉ có thông báo trong hệ thống.
- Giao diện thao tác xét "đủ điều kiện bảo vệ" (`ELIGIBLE_FOR_DEFENSE`), quy trình Giáo vụ chốt danh sách bảo vệ, tổ chức hội đồng và chấm điểm → **Sprint 5** *(tầng Backend Sprint 4 đã cài đặt sẵn API `PATCH /api/projects/{project_id}/status` và tham số `mark_eligible` trong `POST /api/reports/{report_id}/review` tại `backend/app/api/routes/projects.py`; giao diện Frontend `progress.js`, `reports.js` chưa gắn nút thao tác)*.
- Lịch họp lặp lại hằng tuần.
