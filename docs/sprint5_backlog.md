# Sprint 5 — Sprint Backlog: Hội đồng bảo vệ & chấm điểm

**Sprint 5: Quản lý hội đồng bảo vệ & hoàn thiện hệ thống** (S5.1, S5.2, S5.3)
Nhánh: `feature/sprint-5` (tách từ `main` sau khi gộp Sprint 4).
Thời gian: 13/12 – 14/12/2026.

Tài liệu liên quan:

- Bảng dữ liệu: mục 8 (Hội đồng bảo vệ) và mục 9 (Chấm điểm) trong [`database/db/init/01-schema.sql`](../database/db/init/01-schema.sql).
- **Thay đổi database duy nhất của Sprint 5:** thêm bảng `topic_themes` (chủ đề đề tài) và cột `topics.theme_id`. Cần cập nhật ERD và sơ đồ Class (thêm thực thể Chủ đề, quan hệ 1 chủ đề – n đề tài).
- Mẫu viết: [`sprint4_backlog.md`](sprint4_backlog.md).

Các quyết định ở mục 4 được nhóm chốt ngày 13/12/2026.

---

## 1. Mục tiêu sprint

1. **Giáo vụ** lập hội đồng bảo vệ (phòng, ngày giờ, thành viên), xếp đồ án đủ điều kiện và chọn GV phản biện. **Chủ nhiệm khoa** chốt lịch (vai trò mới, xem Q3).
2. **Sinh viên** xem lịch bảo vệ của mình: đề tài, GVHD, GV phản biện, hội đồng, phòng, giờ. **Giảng viên** xem các hội đồng mình liên quan.
3. **GVHD, GV phản biện, thành viên hội đồng** chấm điểm. **Chủ tịch hội đồng** chốt điểm. Sinh viên thấy điểm sau khi chốt.
4. Sửa tên đơn vị cho đúng: **Bộ môn An ninh mạng** (CNBM Trần Vĩnh Đức), **Bộ môn Hệ thống nhúng** (CNBM Trần Nguyên Ngọc).

## 2. Tóm tắt backlog

| Task | Nội dung                                                             | Trạng thái |
| ---- | --------------------------------------------------------------------- | :----------: |
| S5.1 | Giáo vụ lập / sửa / hủy hội đồng; Chủ nhiệm khoa chốt / mở lại; CNBM chỉ xem |     Xong     |
| S5.2 | Lịch bảo vệ cho sinh viên và giảng viên                        |     Xong     |
| S5.3 | Chấm điểm 3 đầu điểm, chủ tịch chốt điểm, Chủ nhiệm khoa mở khóa |     Xong     |
| S5.4 | Đổi "khoa" thành "bộ môn" (dữ liệu mẫu + giao diện Sprint 3) |     Xong     |
| S5.5 | Chủ đề đề tài: GV bắt buộc chọn chủ đề đang hoạt động có khoa khi tạo và sửa (S3.1). Hệ thống kiểm tra lại khi phê duyệt. SV lọc theo chủ đề (S3.2) |     Xong     |
| S5.6 | Form hội đồng nhẹ tay: chọn đồ án theo chủ đề (A), ô chọn giảng viên gõ để tìm + rảnh/bận theo giờ (B), nút Gợi ý (C) |     Xong     |
| S5.7 | Trang Tổng quan: khối "Bảo vệ đồ án" theo vai trò |     Xong     |

## 3. Vai trò

| Vai trò                             | Làm gì                                                     |
| ------------------------------------ | ------------------------------------------------------------ |
| Giáo vụ                            | Lập, sửa (khi Nháp), hủy hội đồng                     |
| Chủ nhiệm khoa (`HEAD_OF_FACULTY`, mới) | Giảng viên kiêm, mỗi khoa một người (`faculties.head_id`). Chốt lịch, mở lại về Nháp, mở khóa điểm — với hội đồng **thuộc khoa mình** (khoa của chủ đề đề tài); nhận thông báo khi giáo vụ lập / sửa hội đồng của khoa mình |
| Chủ nhiệm bộ môn               | Chỉ xem hội đồng (không có nút thao tác) |
| Chủ tịch hội đồng               | Chốt điểm cả hội đồng                                 |
| GVHD / GV phản biện / thành viên | Chấm điểm hướng dẫn / phản biện / bảo vệ           |
| Sinh viên                           | Xem lịch của mình; xem điểm sau khi chốt               |

## 4. Quyết định nghiệp vụ

| #   | Câu hỏi                                   | Chốt                                                                                                                     |
| --- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Q1  | Ai lập, ai chốt hội đồng               | Giáo vụ lập; Chủ nhiệm khoa chốt                                                                                           |
| Q2  | Ai chọn GV phản biện                     | Giáo vụ, khi xếp đồ án; Chủ nhiệm khoa xem lại khi chốt. Làm theo user story "Tổ chức Hội đồng" của đặc tả Sprint 1 (giáo vụ chọn GV phản biện, chủ tịch, thư ký) |
| Q3  | Hội đồng có thuộc bộ môn không      | Không. Cơ cấu thật có **2 khoa (KHMT, KTMT)**; **khoa gắn với chủ đề đề tài**, không gắn với giảng viên / bộ môn (giảng viên Bộ môn An ninh mạng vẫn hướng dẫn đề tài Blockchain của KHMT). Hội đồng gom theo chủ đề nên thuộc **một khoa**; **Chủ nhiệm khoa** của khoa đó (giảng viên kiêm) chốt / mở lại / mở khóa điểm; CNBM chỉ xem. Đặc tả Sprint 1 gộp một vai trò "Chủ nhiệm bộ môn / Quản lý Khoa"; nhóm tách thành Chủ nhiệm bộ môn (Sprint 2–4) và Chủ nhiệm khoa (Sprint 5). Giáo vụ: một người chung cho cả 2 khoa |
| Q4  | Đồ án nào được xếp                  | Chỉ đồ án "Đủ điều kiện bảo vệ" (Sprint 4), chưa có lịch                                                    |
| Q5  | Số thành viên                            | 3–5: 1 Chủ tịch, 1 Thư ký, ít nhất 1 Ủy viên                                                                     |
| Q6  | GV phản biện                              | Bắt buộc khác GVHD; không bắt buộc là thành viên hội đồng                                                     |
| Q7  | Trùng lịch                                | Chặn trùng phòng, trùng giảng viên (thành viên hoặc phản biện)                                                 |
| Q8  | Giờ từng lượt                           | Tự xếp liên tiếp, mặc định 40 phút, bỏ qua nghỉ trưa 12:00–13:30                                              |
| Q9  | Sửa sau khi chốt                          | Khóa; Chủ nhiệm khoa mở lại về Nháp (khi chưa có ai chấm) hoặc giáo vụ hủy                                             |
| Q10 | Thông báo                                 | Khi chốt / mở lại / hủy: sinh viên, GVHD, GV phản biện, thành viên                                               |
| Q11 | Ai xem gì                                  | SV: lượt của mình, chỉ khi đã chốt. GV: hội đồng liên quan. Giáo vụ, Chủ nhiệm khoa, CNBM: tất cả (CNBM chỉ xem) |
| Q12 | Chấm điểm                                | **Có**, theo cách của Bách Khoa: điểm đồ án = trung bình cộng điểm hướng dẫn, phản biện, bảo vệ |
| Q13 | Dữ liệu mẫu                              | Thêm 9 đồ án đủ điều kiện (tên đề tài theo các hội đồng AIoT, An toàn không gian số, Blockchain)      |
| Q14 | Số đồ án mỗi hội đồng               | Tối đa 10                                                                                                               |
| Q15 | GVHD ngồi hội đồng                      | **Không được** ngồi hội đồng có đồ án mình hướng dẫn (chặn cứng)                                  |
| Q16 | Ai chốt điểm, khi nào                   | Chủ tịch hội đồng, một lần cho cả hội đồng, khi mọi sinh viên đã đủ 3 đầu điểm                       |
| Q17 | Điều kiện giờ khi chấm điểm bảo vệ | Bỏ: chấm được ngay khi hội đồng đã chốt lịch (để demo được)                                              |
| Q18 | Ai hủy hội đồng, ai mở khóa điểm | Giáo vụ hủy hội đồng (khi chưa có phiếu điểm); chỉ Chủ nhiệm khoa mở khóa điểm. Không có chức năng xóa điểm |
| Q19 | Gom đồ án vào hội đồng | Theo **chủ đề đề tài** (đổi database: bảng chủ đề + cột chủ đề của đề tài). GV chọn chủ đề khi đề xuất |
| Q20 | Rảnh / bận khi chọn giảng viên | Theo **giờ**: thành viên phải rảnh cả khung giờ hội đồng; phản biện rảnh đúng lượt của đồ án. Hiện thêm số việc trong đợt để cân tải |

## 5. Quy tắc nghiệp vụ

**Lập hội đồng**

| #  | Quy tắc                                                                                                |
| -- | ------------------------------------------------------------------------------------------------------- |
| R1 | Giáo vụ lập, sửa, hủy. Chủ nhiệm khoa **của khoa hội đồng** chốt, mở lại, mở khóa điểm. Chủ nhiệm khoa khác, CNBM, GV, SV chỉ xem (gọi API thao tác → 403) |
| R2 | Mã không trùng trong đợt; 1 phòng, 1 ngày; nằm trong mốc bảo vệ của đợt                   |
| R3 | 3–5 thành viên: đúng 1 Chủ tịch, 1 Thư ký, ≥ 1 Ủy viên, không trùng người               |
| R4 | Tối đa 10 đồ án; chỉ đồ án "Đủ điều kiện bảo vệ" của đợt, chưa có lịch            |
| R4b | Một hội đồng chỉ gồm đồ án của **một khoa** (khoa của chủ đề đề tài); đề tài chưa có chủ đề thì chưa xếp được. Thành viên hội đồng không giới hạn khoa. Trigger `trg_defense_sessions_bi/bu` chặn ở database (lớp cuối, kiểm cả dữ liệu mẫu) |
| R5 | Mỗi đồ án 1 GV phản biện, khác GVHD                                                              |
| R6 | GVHD không được là thành viên hội đồng có đồ án mình hướng dẫn                        |
| R7 | Lượt mặc định 40 phút, xếp liên tiếp, bỏ qua 12:00–13:30, phải xong trước giờ kết thúc |
| R8 | Không trùng phòng; một giảng viên không có hai việc (thành viên / phản biện) chồng giờ   |

**Chốt lịch**

| #   | Quy tắc                                                                                                                                                                  |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R9  | Nháp → Đã chốt lịch → Đã chốt điểm, hoặc Hủy. Chốt lịch thì kiểm tra lại toàn bộ R2–R8, cần ≥ 1 đồ án                                          |
| R10 | Đã chốt thì khóa sửa. Chủ nhiệm khoa mở lại về Nháp hoặc giáo vụ hủy được, nhưng chỉ khi chưa có phiếu điểm. Hủy thì đồ án trở lại "chưa có lịch" |
| R11 | Chốt / mở lại / hủy: thông báo SV, GVHD, GV phản biện, thành viên. Giáo vụ lập / sửa: thông báo Chủ nhiệm khoa của khoa hội đồng (`COUNCIL_PENDING`) |

**Xem lịch**

| #   | Quy tắc                                                                                |
| --- | --------------------------------------------------------------------------------------- |
| R12 | SV chỉ thấy lượt của mình khi hội đồng đã chốt                              |
| R13 | GV thấy hội đồng mình ngồi, lượt mình phản biện, đồ án mình hướng dẫn |

**Chấm điểm**

| #   | Quy tắc                                                                                                                                                                              |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R14 | Mỗi phiếu: 1 điểm 0–10 (tối đa 2 chữ số thập phân) + nhận xét, cho từng sinh viên. Lưu nháp hoặc gửi; sửa được tới khi chốt                                  |
| R15 | Điểm hướng dẫn: GVHD. Điểm phản biện: GV phản biện. Chỉ chấm khi hội đồng đã chốt lịch                                                                            |
| R16 | Điểm bảo vệ: mỗi thành viên. GV phản biện ngồi hội đồng thì không chấm điểm bảo vệ đồ án mình phản biện                                                     |
| R17 | Điểm bảo vệ = trung bình điểm các thành viên được chấm; cần đủ mọi người                                                                                          |
| R18 | Điểm đồ án = (Hướng dẫn + Phản biện + Bảo vệ) / 3, làm tròn 1 chữ số                                                                                                  |
| R19 | Chủ tịch chốt điểm khi mọi SV đủ 3 đầu điểm → phiếu khóa, SV thấy điểm, đồ án "Đã bảo vệ", hội đồng "Đã chốt điểm". Mỗi lần chốt, SV nhận thông báo không kèm điểm. Khi Chủ nhiệm khoa mở khóa, hệ thống ẩn kết quả đến lần chốt tiếp theo, đánh dấu thông báo công bố cũ của SV đã hết hiệu lực và thông báo cho Chủ tịch cùng các SV của hội đồng. |

## 6. Màn hình

| Trang                                     | Ai dùng                     | Nội dung                                                                                                                                                                      |
| ----------------------------------------- | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `councils.html` — Hội đồng bảo vệ | Giáo vụ, Chủ nhiệm khoa, CNBM (xem), Admin (xem) | Danh sách theo trạng thái; tạo / sửa (form chọn phòng, ngày giờ, thành viên, đồ án + phản biện); Chốt lịch / Mở lại / Hủy; Bảng điểm, Mở khóa điểm |
| `defense.html` — Lịch bảo vệ        | Sinh viên, giảng viên     | SV: lượt của mình + kết quả; GV: các hội đồng liên quan, vai trò của mình                                                                                        |
| `grading.html` — Chấm điểm          | Giảng viên                 | 3 tab Hướng dẫn / Phản biện / Bảo vệ; Chủ tịch: Bảng điểm + Chốt điểm                                                                                           |
| `dashboard.html` — Tổng quan | Mọi vai trò | Khối "Bảo vệ đồ án": SV lịch + hội đồng + điểm; GV phiếu chưa gửi, lịch sắp tới, hội đồng chờ chốt điểm (chủ tịch); giáo vụ / Chủ nhiệm khoa / CNBM đồ án chưa có lịch, hội đồng nháp, đang chấm. Chủ nhiệm khoa: khối trọng tâm "Hội đồng chờ bạn chốt lịch" |
| `my-topics.html`, `topics.html`, `topic-review.html` | GV, SV, CNBM | Ô **Chủ đề** khi đề xuất đề tài; bộ lọc Chủ đề; nhãn chủ đề trên đề tài |

**Form lập hội đồng (giáo vụ):**
1. **Chọn đồ án**: lọc theo chủ đề / bộ môn / ô tìm; tick từng đồ án hoặc **Chọn tất cả** kết quả lọc. Lọc theo chủ đề rồi chọn tất cả thì tự điền mã và tên hội đồng theo chủ đề (nếu còn trống).
2. **Thứ tự và phản biện**: xem trước giờ từng lượt; ô chọn phản biện gõ để tìm, mỗi người hiện bộ môn, số việc trong đợt, *Rảnh 08:40–09:20* hoặc *Bận 08:00–11:40 · ATKGS01*; GVHD của đồ án bị khóa.
3. **Thành viên**: ô chọn tương tự, xét rảnh cả khung giờ hội đồng; GVHD của đồ án trong hội đồng bị khóa.
4. **Gợi ý thành viên & phản biện**: hệ thống chọn người rảnh, cùng bộ môn, ít việc; CNBM (nếu rảnh) làm Chủ tịch; giữ người giáo vụ đã chọn nếu còn hợp lệ; thiếu người thì báo cảnh báo. Lưu vẫn kiểm tra đầy đủ R2–R8.

## 7. API

| Phương thức | Đường dẫn                               | Ai                         | Việc                                            |
| -------------- | ------------------------------------------- | -------------------------- | ------------------------------------------------ |
| GET            | `/api/councils`                           | Giáo vụ, Chủ nhiệm khoa, CNBM, Admin | Danh sách hội đồng của đợt                |
| GET            | `/api/councils/options`                   | Giáo vụ                  | Phòng, chủ đề, bộ môn, giảng viên (kèm số việc), lịch bận, đồ án chưa có lịch |
| POST           | `/api/councils/suggest`                   | Giáo vụ                  | Gợi ý thành viên + GV phản biện             |
| GET            | `/api/topics/themes`                      | Mọi vai trò              | Danh mục chủ đề đề tài                      |
| GET            | `/api/councils/{id}`                      | Như trên + GV liên quan | Chi tiết                                        |
| POST / PUT     | `/api/councils`, `/api/councils/{id}`   | Giáo vụ                  | Tạo / sửa (Nháp)                              |
| POST           | `/api/councils/{id}/approve`, `/reopen` | Chủ nhiệm khoa | Chốt lịch, mở lại                            |
| POST           | `/api/councils/{id}/cancel`               | Giáo vụ                  | Hủy                                             |
| GET            | `/api/councils/{id}/scores`               | Như chi tiết             | Bảng điểm                                     |
| POST           | `/api/councils/{id}/finalize`             | Chủ tịch                 | Chốt điểm                                     |
| POST           | `/api/councils/{id}/unlock`               | Chủ nhiệm khoa | Mở khóa điểm                                 |
| GET            | `/api/defense/me`                         | SV, GV                     | Lịch bảo vệ của tôi                         |
| GET / PUT      | `/api/grading`                            | GV                         | Phiếu điểm của tôi / lưu, gửi một phiếu |

Code: `backend/app/api/routes/defense.py`, `backend/app/schemas/defense.py`. Trigger trong MySQL vẫn là lớp chặn cuối (trùng lịch, phản biện = GVHD).

## 8. Dữ liệu mẫu

Chạy `docker compose down -v` rồi `docker compose up -d --build` để có dữ liệu sạch. Mật khẩu chung `Password@123`.

| Hội đồng                                            | Trạng thái                            | Thành viên                                             | Đồ án (GVHD → phản biện)                                                                                                           |
| ------------------------------------------------------ | --------------------------------------- | -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| **ATKGS01** · 06/01/2027 08:00–11:40 · D6-101 · **KTMT** (chủ đề An toàn không gian số) | Đã chốt lịch (Chủ nhiệm khoa KTMT vinh.lt), **đang chấm** | Chủ tịch ngoc.tn, Thư ký trung.tt, Ủy viên lan.nth | Quản lý đồ án (thanh.nt → oanh.nt); Antivirus (duc.tv → thanh.nt); Chatbot LLM (thanh.nt → duc.tv); Webshell (oanh.nt → duc.tv) |
| **AIOT01** · 07/01/2027 08:00–11:40 · D9-301 · **KTMT** (chủ đề AIoT) | **Nháp**                         | Chủ tịch duc.tv, Thư ký oanh.nt, Ủy viên thanh.nt  | Ong vò vẽ (vui.lb → lan.nth); Camera (lan.nth → vui.lb); RFID & QR (vui.lb → ngoc.tn)                                               |
| *(chưa có)*                                        | —                                      | —                                                       | **14 đồ án chưa có lịch**: **Blockchain** 8 (AMM V3 Cosmos, Ví NFT & DeFi, TMĐT blockchain, chấm điểm NFT, NFT marketplace SUI, truyện AI + Blockchain, DEX Tokens & NFTs, Dapp tài sản số); **Dữ liệu lớn** 3 (chatbot tuyển dụng, hồ dữ liệu chuyến bay, gợi ý sản phẩm); **Định vị và mạng cảm biến** 2 (chống giả mạo GNSS, Q bao phủ mạng cảm biến); **An toàn không gian số** 1 (ký số PKI) |

10 chủ đề: AIoT, An toàn không gian số, Blockchain, Trí tuệ nhân tạo, Thị giác máy tính, Đồ họa – trò chơi – VR, Viễn thám, Công nghệ phần mềm, Dữ liệu lớn, Định vị và mạng cảm biến. Mọi đề tài mẫu đã được gán chủ đề.

**2 khoa, chủ đề thuộc khoa** (Chủ nhiệm khoa là giảng viên kiêm, vai trò gán cho demo):

| Khoa | Chủ nhiệm khoa | Chủ đề |
| --- | --- | --- |
| Khoa học Máy tính (KHMT) | phuong.nh (Nguyễn Hồng Phương) | Blockchain; Dữ liệu lớn; Trí tuệ nhân tạo; Thị giác máy tính; Đồ họa – trò chơi – VR; Công nghệ phần mềm |
| Kỹ thuật Máy tính (KTMT) | vinh.lt (Lã Thế Vinh) | AIoT; An toàn không gian số; Định vị và mạng cảm biến; Viễn thám |

ATKGS01 (4 đồ án An toàn không gian số, kể cả "Quản lý đồ án" — đề tài 2 được gán chủ đề này để hội đồng mẫu đúng R4b) và AIOT01 thuộc KTMT; 14 đồ án chưa có lịch: Blockchain 8, Dữ liệu lớn 3 (KHMT), Định vị 2, An toàn không gian số 1 (KTMT).

**16 giảng viên, 3 bộ môn** (tên và hướng đề tài theo trang "Định hướng đề tài"):

| Bộ môn | CNBM | Giảng viên |
| --- | --- | --- |
| An ninh mạng | duc.tv (Trần Vĩnh Đức) | thanh.nt, trung.tt, oanh.nt |
| Hệ thống nhúng | ngoc.tn (Trần Nguyên Ngọc) | lan.nth, vui.lb, trung.nt (Ngô Thành Trung), thuan.nd (Nguyễn Đình Thuận), vinh.lt (Lã Thế Vinh), hiep.hv (Hoàng Văn Hiệp) |
| Khoa học dữ liệu | dung.ct (Cao Tuấn Dũng) | hung.tt (Trần Thế Hùng), phuong.nh (Nguyễn Hồng Phương), hieu.nk (Nguyễn Kiêm Hiếu), trang.ntt (Nguyễn Thị Thu Trang) |

Ở ATKGS01, sinh viên **Lê Minh Châu** (`chau.lm224265@sis.demo.edu.vn`) còn thiếu điểm bảo vệ của **lan.nth** và điểm phản biện của **duc.tv** (đang Nháp), nên chủ tịch chưa chốt điểm được.

## 9. Kịch bản kiểm thử trên giao diện

Mở http://localhost:8000. Chủ nhiệm khoa (giảng viên kiêm): `phuong.nh` (KHMT), `vinh.lt` (KTMT). Người nhiều vai trò (duc.tv, ngoc.tn, phuong.nh, vinh.lt) đổi vai trò ở nút **Vai trò** trên thanh trên.

### KB-S5-01 — Giáo vụ tạo hội đồng

| Bước | Tài khoản               | Thao tác                                                                                                                                                                                               | Kết quả mong đợi                                                                                                 |
| ------ | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| 1      | `ha.nguyen@demo.edu.vn` | Menu **Bảo vệ → Hội đồng bảo vệ**                                                                                                                                                         | Thấy ATKGS01 (Đã chốt lịch), AIOT01 (Nháp); dòng "14 đồ án đủ điều kiện chưa có lịch"               |
| 2      |                           | **Tạo hội đồng**, đổi ngày sang **08/01/2027** (giữ 08:00–11:40, phòng D6-101)                                                                                 | Form mở; ô ngày chỉ cho chọn trong mốc bảo vệ                                                                |
| 3      |                           | Đổi giờ kết thúc thành **17:00**. Mục 1: ô chủ đề chọn **Blockchain và ứng dụng (8)** → **Chọn tất cả (8)**                                                                                                                                               | 8 đồ án vào mục 2, giờ xem trước 08:00–08:40, 08:40–09:20… (lượt rơi vào 12:00–13:30 tự dời sang chiều); mã tự điền `BLOCKCHAIN01`, tên "Hội đồng Blockchain và ứng dụng 01" |
| 4      |                           | Mục 3: bấm vào ô thành viên đầu tiên                                                                                                                                                                               | Danh sách 16 giảng viên kèm bộ môn, số việc, Rảnh/Bận; GVHD của 8 đồ án (**Trần Vĩnh Đức**, **Trịnh Thành Trung**, Trần Thế Hùng, Nguyễn Hồng Phương, Cao Tuấn Dũng, Nguyễn Thị Thu Trang) bị mờ "GVHD đồ án trong hội đồng" — R6 |
| 5      |                           | Gõ `ngoc` → chọn **Trần Nguyên Ngọc** (Chủ tịch)                                                                                                                                                                               | Chỉ còn 1 người, ghi "Rảnh 08:00–11:40" |
| 6      |                           | **Gợi ý thành viên & phản biện**                                                                                                                                                                               | Điền đủ Thư ký, Ủy viên và 8 GV phản biện; giữ Chủ tịch Ngọc; không ai là GVHD của đồ án mình phản biện |
| 7      |                           | **Lưu nháp** | Báo "Đã tạo hội đồng BLOCKCHAIN01 (Nháp)"                                        |
| 8      |                           | Thử tạo hội đồng khác ngày **06/01/2027**, bấm ô thành viên | Thành viên ATKGS01 (Ngọc, Trung, Lan) hiện "Bận 08:00–11:40 · ATKGS01" và không chọn được |

### KB-S5-02 — Chủ nhiệm khoa chốt lịch, sinh viên & giảng viên thấy lịch

| Bước | Tài khoản                                                      | Thao tác                                                                                            | Kết quả mong đợi                                                                                                                                                         |
| ------ | ---------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1      | `vinh.lt@demo.edu.vn`, vai trò **Chủ nhiệm khoa** (AIOT01 thuộc KTMT) | Tổng quan: khối "Hội đồng chờ bạn chốt lịch" có AIOT01; chuông có "Có hội đồng chờ chốt lịch". **Hội đồng bảo vệ**, tab **Nháp** → AIOT01 → **Chốt lịch** → xác nhận | Báo "Đã chốt lịch hội đồng AIOT01"; không còn nút Sửa                                                                                                            |
| 2      | `hang.pt224297@sis.demo.edu.vn`                                | **Lịch bảo vệ**                                                                             | Thấy AIOT01, 07/01/2027 08:00–08:40, phòng D9-301, GV phản biện Nguyễn Thị Hoàng Lan, danh sách thành viên; chuông có thông báo "Lịch bảo vệ chính thức" |
| 3      | `duc.tv@demo.edu.vn`, vai trò **Giảng viên**          | **Lịch bảo vệ**                                                                             | ATKGS01 (vai trò Hướng dẫn, Phản biện) và AIOT01 (nhãn "Bạn: Chủ tịch")                                                                                           |

### KB-S5-03 — Chấm điểm và chủ tịch chốt điểm

| Bước | Tài khoản                                  | Thao tác                                                                                                                               | Kết quả mong đợi                                                                                                       |
| ------ | -------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| 1      | `chau.lm224265@sis.demo.edu.vn`            | **Lịch bảo vệ**                                                                                                                | Thấy lịch ATKGS01; ghi "Điểm hiện ở đây sau khi Chủ tịch hội đồng chốt điểm"                               |
| 2      | `ngoc.tn`, vai trò **Giảng viên** | **Chấm điểm** → khối "Bạn là Chủ tịch hội đồng" → **Bảng điểm ATKGS01**                                     | Còn 1 sinh viên chưa đủ 3 đầu điểm; không có nút Chốt điểm                                                  |
| 3      | `lan.nth@demo.edu.vn`                      | **Chấm điểm**, tab **Điểm bảo vệ** → dòng Lê Minh Châu → **Chấm** → điểm 7.6 → **Gửi điểm** | Báo "Đã gửi điểm cho Lê Minh Châu"                                                                                 |
| 4      | `duc.tv`, vai trò **Giảng viên**  | **Chấm điểm**, tab **Điểm phản biện** → Lê Minh Châu (Nháp) → **Sửa** → **Gửi điểm**           | Trạng thái đổi sang "Đã gửi"                                                                                        |
| 5      | `ngoc.tn`, vai trò **Giảng viên** | **Bảng điểm ATKGS01** → **Chốt điểm** → xác nhận                                                                  | Báo "Đã chốt điểm hội đồng ATKGS01"; cột Điểm đồ án có đủ 5 sinh viên (vd Nguyễn Minh Đức 7.9)       |
| 6      | `chau.lm224265`                            | **Lịch bảo vệ**                                                                                                                | Hiện 3 đầu điểm và **Điểm đồ án tốt nghiệp** (7.3); chuông có "Đã có điểm đồ án tốt nghiệp" |
| 7      | `lan.nth`                                  | **Chấm điểm**                                                                                                                  | Các phiếu ATKGS01 ghi "Đã chốt", không còn nút Sửa                                                                |

### KB-S5-04 — Chủ nhiệm khoa mở lại / mở khóa, giáo vụ hủy; CNBM chỉ xem

| Bước | Tài khoản                                          | Thao tác                                                                                                                          | Kết quả mong đợi                                                        |
| ------ | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| 1      | `vinh.lt`, vai trò **Chủ nhiệm khoa** | **Hội đồng bảo vệ**, tab **Đã chốt điểm** → ATKGS01 → **Bảng điểm** → **Mở khóa điểm** | Hội đồng về "Đã chốt lịch"; SV Châu tạm thời không thấy điểm |
| 2      | `phuong.nh`, vai trò **Chủ nhiệm khoa** (Blockchain thuộc KHMT) | Tab **Nháp** → BLOCKCHAIN01 (tạo ở KB-S5-01) → **Chốt lịch**, rồi **Mở lại**. `vinh.lt` mở BLOCKCHAIN01 thì không có nút | Chốt được; mở lại về Nháp được vì chưa ai chấm |
| 2b     | `duc.tv`, vai trò **Chủ nhiệm bộ môn** | **Hội đồng bảo vệ** | Xem được mọi hội đồng nhưng không có nút Chốt lịch / Mở lại / Mở khóa điểm |
| 3      | `ha.nguyen`                                        | BLOCKCHAIN01 → **Hủy**                                                                                                     | Trạng thái "Đã hủy"; dòng "đồ án chưa có lịch" trở lại 14      |

### Kiểm tra nhanh các trường hợp bị chặn

| #  | Tài khoản              | Thao tác                                                                                            | Kết quả mong đợi                                                                                                 |
| -- | ------------------------ | ---------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| C1 | `ha.nguyen`            | Tạo hội đồng chỉ có 2 thành viên                                                             | "Hội đồng cần từ 3 đến 5 thành viên"                                                                        |
| C2 | `ha.nguyen`            | Tạo hội đồng ngày **06/01/2027** 08:00, phòng **D6-101**                           | "Phòng D6-101 đã được hội đồng ATKGS01 dùng trong khung giờ này"                                         |
| C3 | `ha.nguyen`            | 2 đồ án, 11:00–13:50, mỗi lượt 40 phút                                                       | "Không đủ thời gian…" (lượt 2 dời qua nghỉ trưa, kết thúc 14:10)                                         |
| C4 | `ha.nguyen`            | Chọn ngày ngoài 05–09/01/2027 (gõ tay)                                                          | "Hội đồng phải nằm trong mốc bảo vệ…"                                                                       |
| C5 | `ha.nguyen`            | Thử chọn thầy Nguyễn Tiến Thành làm thành viên hội đồng ATKGS02 có đồ án Chatbot LLM | Ô bị mờ; nếu đã chọn trước rồi mới thêm đồ án thì hiện cảnh báo đỏ và máy chủ chặn khi lưu |
| C6 | `chau.lm224265`        | Mở thẳng `/councils.html` hoặc `/grading.html`                                                | "Bạn không có quyền xem trang này"                                                                              |
| C7 | `trung.tt@demo.edu.vn` | **Chấm điểm** khi ATKGS01 đã chốt điểm                                                 | Phiếu ghi "Đã chốt", không sửa được                                                                         |
| C8 | `lan.nth`              | **Chấm điểm** → nhập điểm 11                                                            | "Nhập điểm từ 0 đến 10"                                                                                        |
| C9 | `ngoc.tn`, vai trò **Giảng viên** | **Đề tài của tôi** → **Đề xuất đề tài** (khi mốc đề xuất mở) bỏ trống Chủ đề | "Chọn chủ đề của đề tài" |
| C10 | `ha.nguyen` | Tạo hội đồng chọn cả đồ án Blockchain (KHMT) và Định vị (KTMT): ô chủ đề để "Tất cả" rồi tick 2 đồ án | "Một hội đồng chỉ gồm đồ án của một khoa (đang lẫn …)" |
| C11 | `phuong.nh`, vai trò **Chủ nhiệm khoa** | Mở AIOT01 (KTMT) | Không có nút Chốt lịch; gọi API `/approve` → 403 "Hội đồng không thuộc khoa bạn phụ trách" |

### KB-S5-05 — Trang Tổng quan

| Bước | Tài khoản | Thao tác | Kết quả mong đợi |
| ------ | --------- | -------- | ---------------- |
| 1 | `ha.nguyen` | **Tổng quan** | Khối "Bảo vệ đồ án": số đồ án chưa có lịch, hội đồng nháp, hội đồng đang chấm |
| 2 | `lan.nth` | **Tổng quan** | Phiếu điểm chưa gửi (theo hội đồng, loại điểm), lịch bảo vệ sắp tới |
| 3 | `ngoc.tn`, vai trò **Giảng viên** | **Tổng quan** | Mục "Chủ tịch hội đồng": ATKGS01 chờ chốt điểm |
| 4 | `chau.lm224265` | **Tổng quan** | Lịch bảo vệ (thứ, ngày, giờ, phòng), hội đồng; sau khi chốt điểm có Điểm đồ án |

## 10. Unit test

> Integration test trên MySQL thật (`backend/integration_tests/`) nằm ở PR `test/test-plan-integration`, gộp vào `main` **sau** PR này. Chỉ checkout `feature/sprint-5` thì chưa có thư mục đó; muốn chạy trước khi gộp: `git merge origin/test/test-plan-integration` vào một nhánh tạm.

`backend/tests/test_sprint5.py` (chạy SQLite, không cần MySQL):

| Test                                          | Kiểm tra                                                                                                                                                                         |
| --------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `test_council_rules_and_schedule`           | R2 (mốc, mã trùng), R3, R4 (đủ điều kiện, tối đa 10), R5, R6, R7 (xếp giờ, nghỉ trưa, không đủ giờ), giảng viên không tạo được                           |
| `test_schedule_conflicts`                   | R8: trùng phòng, trùng thành viên, đồ án đã có lịch, phản biện trùng giờ (thành viên hội đồng khác / lượt phản biện khác)                              |
| `test_approve_reopen_cancel_and_visibility` | R9–R13: chốt, thông báo, khóa sửa, SV/GV xem lịch đúng vai trò, mở lại, hủy trả đồ án về chưa có lịch                                                        |
| `test_faculty_head_scope_and_head_of_dept_only_views` | R1, R4b, R11: không lẫn đồ án 2 khoa; chỉ Chủ nhiệm khoa của khoa hội đồng nhận `COUNCIL_PENDING`, chốt, mở lại; Chủ nhiệm khoa khác và CNBM → 403, không có cờ thao tác |
| `test_grading_finalize_and_unlock`          | R14–R19: đúng người chấm, điểm 0–10, nháp không tính, thiếu điểm không chốt được, chỉ chủ tịch chốt, tính điểm, SV thấy điểm, khóa, Chủ nhiệm khoa mở khóa (Chủ nhiệm khoa khác, CNBM → 403); nút Chốt điểm chỉ hiện khi đủ điểm (BUG-S5-03) |
| `test_grading_list_for_lecturer`            | Danh sách phiếu theo vai trò; chủ tịch có `chair_council_ids`; SV bị chặn                                                                                               |
| `test_options_and_suggest`                  | Chủ đề trong options; lịch bận (thành viên cả khung giờ, phản biện theo lượt); gợi ý không chọn GVHD, ưu tiên CNBM làm Chủ tịch, giữ người đã chọn nếu hợp lệ, bỏ người đang bận, cảnh báo khi thiếu người |
| `test_topic_theme_in_sprint3`               | Danh mục chủ đề; GV đề xuất đề tài có chủ đề; chủ đề không tồn tại bị chặn |

Chạy tất cả: `docker compose exec backend python -m unittest discover -s tests` → 25 test đạt (cả bộ test backend Sprint 2–5).

**Integration test trên MySQL thật** (`backend/integration_tests/test_mysql.py`, 19 test cho Sprint 2–5, tự dọn dữ liệu): trigger và ràng buộc (đề tài đủ người, trùng lịch hội đồng, phản biện = GVHD, barem khác đợt, điểm ngoài 0–10, 2 chủ tịch); **thao tác đồng thời** (S2: nhiều lần sai mật khẩu, 2 lượt nhập cùng email; S3: 2 lượt nhận vào đề tài 1 chỗ, 2 CNBM phân công cùng sinh viên; S4: 2 nhóm cùng đặt 1 slot, 1 nhóm đặt 2 slot, 2 lượt nộp báo cáo; S5: 2 hội đồng trùng phòng / chung giảng viên, Chủ nhiệm khoa bấm chốt 2 lần cùng lúc); phân quyền theo vai trò (đề tài chưa duyệt, lịch họp bộ môn khác, CNBM không chốt được hội đồng); khóa tài khoản sau 3 lần sai; nhập danh sách trùng email; nộp và tải tệp PDF thật; API của mọi vai trò; luồng gợi ý → tạo → chốt → mở lại.
Chạy: `docker compose exec backend python -m unittest discover -s integration_tests -v` → 19 test đạt (sau khi gộp cùng `feature/sprint-5`).

> **Lỗi tìm được nhờ integration test (đã sửa 13/12):** hai giáo vụ lưu hai hội đồng **trùng phòng, trùng giờ cùng lúc** thì cả hai đều được lưu. Nguyên nhân: MySQL đọc dữ liệu theo "ảnh chụp" đầu giao dịch nên người thứ hai kiểm tra trùng trên dữ liệu cũ; trigger chỉ chặn trùng giảng viên, không chặn trùng phòng. Sửa: khóa dòng phòng + giảng viên ngay đầu một giao dịch mới rồi mới kiểm tra (`_lock_resources` trong `defense.py`); chốt / sửa hội đồng kiểm tra lại trạng thái sau khi khóa. Unit test SQLite không phát hiện được lỗi này.
>
> Bộ test mở rộng cho Sprint 2–4 tìm thêm 3 lỗi đồng thời (đã sửa 13/12): **(1)** gửi nhiều lần sai mật khẩu cùng lúc chỉ đếm 1 lần nên không khóa tài khoản → cộng số lần sai ngay trong câu UPDATE (`auth.py`); **(2)** hai lượt nhập danh sách cùng một email mới → lỗi 500 → bắt lỗi trùng của database, báo DUPLICATE_EMAIL (`users.py`); **(3)** hai bạn cùng nhóm đặt hai slot khác nhau cùng lúc đều được → khóa dòng đồ án trước khi kiểm tra lịch sắp diễn ra (`meetings.py`).

## 11. Ngoài phạm vi (backlog sau)

Chấm theo nhiều tiêu chí (barem), quy đổi điểm chữ, khiếu nại điểm, giảng viên xác nhận tham gia hội đồng, biên bản / xuất PDF, một hội đồng nhiều ngày, mỗi CNBM chỉ chốt hội đồng của bộ môn mình.
