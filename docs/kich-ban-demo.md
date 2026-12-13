# Kịch bản demo — Hệ thống Quản lý Đồ án Tốt nghiệp (Sprint 2–5)

Dùng cho **video thuyết trình** (khoảng 18–20 phút) và **demo trên lớp** (bản rút gọn khoảng 10 phút, các cảnh có dấu ★).
Kịch bản đi theo vòng đời một đợt đồ án: tài khoản → đề tài → đăng ký → tiến độ → hội đồng → điểm.

Mật khẩu mọi tài khoản demo: **`Password@123`**.

---

## 1. Ý tưởng xử lý mốc thời gian

Mỗi lúc đợt đồ án chỉ mở **một** mốc (đề xuất → đăng ký → nộp báo cáo cuối kỳ → bảo vệ), nên không thể quay hết các bước trong cùng một trạng thái. Thư mục [`demo/`](../demo/) có **4 file chuyển giai đoạn**. Mỗi file đặt lại các mốc của đợt HK 2026.1 **tính từ thời điểm chạy lệnh**, nên quay hôm nào cũng đúng:

| Giai đoạn | File | Đang mở | Dùng cho cảnh |
|---|---|---|---|
| 1 | `giai-doan-1-de-xuat.sql` | Đề xuất đề tài | Sprint 2, Sprint 3 phần đề xuất / duyệt |
| 2 | `giai-doan-2-dang-ky.sql` | Đăng ký nguyện vọng | Sprint 3 phần đăng ký / nhận sinh viên |
| 3 | `giai-doan-3-sau-han-dang-ky.sql` | Vừa hết hạn đăng ký | Sprint 3 phần phân công (thường làm bằng giao diện, xem cảnh 9) |
| 4 | `giai-doan-4-nop-bao-cao.sql` | Nộp báo cáo cuối kỳ | Sprint 4, Sprint 5 |

**Lệnh chạy** (PowerShell, ở thư mục gốc dự án, stack Docker đang chạy):

```powershell
Get-Content demo\giai-doan-1-de-xuat.sql | docker compose exec -T mysql mysql -uroot -proot_dev_pass thesis_mgmt
```

Đổi tên file cho giai đoạn khác. Git Bash: `docker compose exec -T mysql mysql -uroot -proot_dev_pass thesis_mgmt < demo/giai-doan-1-de-xuat.sql`. Lệnh in ra bảng 4 mốc mới là thành công.

**Quy tắc khi quay:**
- Chạy lệnh **ngoài camera** (tạm dừng quay), sau đó bấm **F5** ở mọi cửa sổ trình duyệt.
- Riêng bước giai đoạn 2 → 3, nên **quay trên giao diện**: giáo vụ tự đóng mốc đăng ký (cảnh 9). Đó cũng là chức năng của Sprint 2.
- Mốc **bảo vệ** luôn giữ 05–09/01/2027 (hội đồng mẫu xếp trong khoảng này). Chấm điểm không phụ thuộc giờ thật, nên Sprint 5 quay ở giai đoạn nào cũng được.
- Lỡ tay làm sai thì reset dữ liệu (mục 2, bước 1) rồi chạy lại từ giai đoạn cần quay.

---

## 2. Chuẩn bị trước khi quay (khoảng 10 phút)

1. **Reset dữ liệu mẫu** (bắt buộc, mỗi lần quay lại từ đầu):
   ```powershell
   git checkout main; git pull
   docker compose down -v; docker compose up -d --build
   docker compose ps   # đợi thesis_mysql và thesis_backend đều "healthy"
   ```
2. **Chạy giai đoạn 1** (lệnh ở mục 1).
3. **Chuẩn bị 3 cửa sổ trình duyệt riêng** (3 profile Chrome, hoặc Chrome thường + Chrome ẩn danh + Edge), để không phải đăng nhập lại liên tục:
   - **Cửa sổ A — Quản lý:** `admin`, `ha.nguyen` (giáo vụ), Chủ nhiệm khoa, CNBM.
   - **Cửa sổ B — Giảng viên.**
   - **Cửa sổ C — Sinh viên.**

   Mở `http://localhost:8000/login.html`, zoom 110%, tắt thông báo hệ điều hành.
4. **Chuẩn bị 1 file PDF nhỏ** (< 20 MB) để nộp báo cáo, hoặc dùng link GitHub của dự án.
5. Phiên đăng nhập hết hạn sau 30 phút. Quay lâu thì đăng nhập lại trước mỗi phần.
6. Người có nhiều vai trò (`duc.tv`, `ngoc.tn`: Giảng viên + CNBM; `phuong.nh`, `vinh.lt`: Giảng viên + Chủ nhiệm khoa) đổi vai trò ở nút **Vai trò** trên thanh trên.

**Tài khoản dùng trong kịch bản**

| Tài khoản | Vai trò | Cảnh |
|---|---|---|
| `admin@demo.edu.vn` | Quản trị | 2, 3 |
| `ha.nguyen@demo.edu.vn` | Giáo vụ (chung 2 khoa) | 4, 9, 14 |
| `long.th235033@sis.demo.edu.vn` | Sinh viên (dùng để demo khóa tài khoản) | 1 |
| `vui.lb@demo.edu.vn` | Giảng viên Bộ môn Hệ thống nhúng | 5, 13 |
| `ngoc.tn@demo.edu.vn` | Giảng viên + CNBM Bộ môn Hệ thống nhúng | 6, 8, 9, 17 |
| `duc.tv@demo.edu.vn` | Giảng viên + CNBM Bộ môn An ninh mạng | 6, 17, 18 |
| `quan.lm234906@sis.demo.edu.vn` | Sinh viên chưa đăng ký gì | 7 |
| `thao.dp225036@sis.demo.edu.vn` | Sinh viên chưa có đề tài, phải đổi mật khẩu lần đầu | 10 |
| `thanh.nt@demo.edu.vn` | GVHD nhóm 1 | 11, 12 |
| `duc.nm224012@sis.demo.edu.vn` | Sinh viên nhóm 1 | 11, 12 |
| `manh.nd224810@sis.demo.edu.vn` | Sinh viên nhóm 2 (GVHD `vui.lb`) | 13 |
| `phuong.nh@demo.edu.vn` | Giảng viên + **Chủ nhiệm khoa KHMT** | 15 |
| `vinh.lt@demo.edu.vn` | Giảng viên + **Chủ nhiệm khoa KTMT** | 15, 18 |
| `minh.dq224601@sis.demo.edu.vn` | Sinh viên đồ án Blockchain | 16 |
| `lan.nth@demo.edu.vn` | Giảng viên, thành viên hội đồng ATKGS01 | 17 |
| `chau.lm224265@sis.demo.edu.vn` | Sinh viên trong ATKGS01 | 17 |

---

## 3. Kịch bản chi tiết

Mỗi cảnh ghi: **giai đoạn** cần có, **cửa sổ / tài khoản**, **thao tác**, **chỗ cần chỉ cho người xem**, và **lời dẫn gợi ý** (đọc tự nhiên, không cần thuộc).

### Mở đầu (30 giây) ★

Màn hình trang đăng nhập.
> *"Hệ thống Quản lý Đồ án Tốt nghiệp số hóa toàn bộ một đợt đồ án: từ cấp tài khoản, đề xuất và đăng ký đề tài, theo dõi tiến độ, đến lập hội đồng và chấm điểm. Hệ thống có 6 vai trò: sinh viên, giảng viên, chủ nhiệm bộ môn, chủ nhiệm khoa, giáo vụ và quản trị. Nhóm demo theo đúng thứ tự một đợt đồ án."*

---

### SPRINT 2 — Tài khoản, phân quyền, học kỳ (khoảng 3 phút) · Giai đoạn 1

**Cảnh 1 — Đăng nhập và khóa tài khoản** (cửa sổ C)
1. Đăng nhập `long.th235033@sis.demo.edu.vn` với mật khẩu **sai** 3 lần.
2. Lần thứ 3 báo tài khoản bị **khóa 15 phút**. Nhập đúng mật khẩu vẫn bị chặn.
> *"Sai mật khẩu 3 lần thì tài khoản bị khóa tạm 15 phút, kể cả khi gửi nhiều lần cùng lúc."*

**Cảnh 2 — Quản lý tài khoản ★** (cửa sổ A, `admin`)
1. Menu **Tài khoản**: lọc theo vai trò **Giảng viên**, gõ tìm "Đức".
2. **Thêm tài khoản**: một giảng viên mới, tick **2 vai trò** Giảng viên + Chủ nhiệm bộ môn → Lưu. Chỉ cho người xem **mật khẩu ban đầu** hiện một lần.
> *"Quản trị cấp tài khoản và gán nhiều vai trò cho một người, ví dụ giảng viên kiêm chủ nhiệm bộ môn."*

**Cảnh 3 — Nhập danh sách từ Excel** (cửa sổ A, `admin`)
1. Menu **Nhập danh sách** → **Tải file mẫu** → chọn lại chính file vừa tải.
2. Màn xem trước: dòng hợp lệ / dòng lỗi được đánh dấu từng dòng → **Nhập**.
> *"Đầu kỳ giáo vụ có danh sách hàng trăm sinh viên. Hệ thống kiểm tra từng dòng trước khi tạo tài khoản."*

**Cảnh 4 — Học kỳ, đợt đồ án và 4 mốc ★** (cửa sổ A, đăng xuất, đăng nhập `ha.nguyen`)
1. Menu **Học kỳ & đợt đồ án**: chỉ vào học kỳ hiện tại và 4 mốc: đề xuất (**đang mở**), đăng ký, nộp báo cáo, bảo vệ.
2. **Sửa đợt** → kéo ngày bắt đầu mốc đăng ký lùi vào trong mốc đề xuất → **Lưu thay đổi**: hệ thống báo mốc chồng nhau → **Hủy**.
3. Menu **Học kỳ cũ**: mở HK 2025.2, xem đề tài và đồ án kỳ trước (chế độ chỉ đọc).
> *"Mỗi lúc chỉ một giai đoạn mở. Các mốc này tự điều khiển ai được làm gì: hết mốc đề xuất thì giảng viên không tạo đề tài được nữa."*

---

### SPRINT 3 — Đề tài, nguyện vọng, phân công (khoảng 5 phút)

**Cảnh 5 — Giảng viên đề xuất đề tài ★** · Giai đoạn 1 (cửa sổ B, `vui.lb`)
1. **Đề tài của tôi** → **Đề xuất đề tài**: tên *"Hệ thống cảnh báo cháy rừng bằng cảm biến IoT"*, mô tả 2–3 câu, **Chủ đề: AIoT**, tối đa 2 sinh viên → **Gửi đề tài**.
2. Đề tài ở trạng thái **Chờ duyệt**.
> *"Giảng viên chỉ đề xuất được trong mốc đề xuất. Chủ đề dùng để gom đồ án vào hội đồng ở Sprint 5."*

**Cảnh 6 — CNBM duyệt đề tài ★** · Giai đoạn 1 (cửa sổ A, `ngoc.tn`, nút **Vai trò → Chủ nhiệm bộ môn**)
1. Chuông thông báo có "Có đề tài chờ duyệt". **Duyệt đề tài**, tab **Chờ duyệt** → đề tài cháy rừng → **Duyệt**.
2. *(Tuỳ chọn, cửa sổ B `oanh.nt`)* **Đề tài của tôi**: đề tài bị **yêu cầu chỉnh sửa** có hộp lý do → **Sửa và gửi lại**. `duc.tv` (CNBM) thấy nhãn "Gửi lại sau chỉnh sửa".
> *"Chủ nhiệm bộ môn chỉ duyệt đề tài của giảng viên trong bộ môn mình. Từ chối hay yêu cầu sửa đều phải ghi lý do."*

⏸ **Ngoài camera:** chạy **giai đoạn 2**, F5 mọi cửa sổ.

**Cảnh 7 — Sinh viên chọn và gửi nguyện vọng ★** · Giai đoạn 2 (cửa sổ C, `quan.lm234906`)
1. **Danh sách đề tài**: hộp "Đang mở đăng ký nguyện vọng"; đề tài nhóm theo giảng viên.
2. Gõ "cháy rừng" (không dấu cũng được) → đề tài vừa duyệt ở cảnh 6 lên đầu, chữ khớp tô vàng → **Thêm vào NV1**.
3. Xoá ô tìm, gõ "thực tế ảo" → **Thêm vào NV2**. Khung **Nguyện vọng của bạn** có nhãn *Chưa gửi*.
4. **Xem lại & gửi** → ghi chú NV1 → **Gửi nguyện vọng**. NV2 ghi "Được xét sau khi NV1 có kết quả".
> *"Sinh viên đăng ký tối đa 3 nguyện vọng có thứ tự. Nguyện vọng trên được xét trước, để sinh viên không mất nguyện vọng 1 chỉ vì thầy ở nguyện vọng 2 nhận trước."*

**Cảnh 8 — Giảng viên nhận sinh viên** · Giai đoạn 2 (cửa sổ B, `ngoc.tn`, vai trò **Giảng viên**)
1. **Duyệt đăng ký**, đề tài *…rừng nhiệt đới… MODIS* (0/1): Bùi Thị Hồng Nhung (NV1), Phan Quốc Bảo (NV1), Lê Hoàng Nam (NV2, **mờ**: chờ NV1).
2. **Nhận** Nhung → hộp xác nhận "đề tài sẽ đủ, 2 nguyện vọng còn lại bị từ chối tự động" → **Nhận sinh viên**.
> *"Đề tài đủ người thì các nguyện vọng còn lại tự bị từ chối kèm lý do, sinh viên được báo ngay."*

**Cảnh 9 — Giáo vụ đóng mốc đăng ký, CNBM phân công ★** · Giai đoạn 2 → 3 (cửa sổ A)
1. `ha.nguyen` → **Học kỳ & đợt đồ án** → **Sửa đợt** → mốc *Sinh viên đăng ký đề tài*: **Kết thúc** = **5 phút trước giờ hiện tại** → **Lưu thay đổi**.
2. Đăng xuất, đăng nhập `ngoc.tn` (vai trò **Chủ nhiệm bộ môn**) → **Phân công đề tài**: hộp xanh "Đã hết mốc đăng ký"; danh sách sinh viên **toàn trường** chưa có đề tài.
3. Dòng **Đặng Phương Thảo** → **Phân công** → danh sách đề tài **chỉ có đề tài của Bộ môn Hệ thống nhúng** → chọn *Giấu tin trong video và ứng dụng* → **Phân công**.
> *"Sau hạn đăng ký, sinh viên chưa có đề tài được chủ nhiệm bộ môn xếp vào chỗ trống của bộ môn mình, không cần chờ giảng viên đồng ý."*

Nếu bước 1 báo lỗi, chạy **giai đoạn 3** ngoài camera rồi làm tiếp từ bước 2.

**Cảnh 10 — Sinh viên được phân công** (cửa sổ C, `thao.dp225036`)
1. Đăng nhập → bị **bắt đổi mật khẩu lần đầu** → đổi (ví dụ `Demo@12345`).
2. **Đăng ký nguyện vọng**: "Bạn đã được nhận vào đề tài *Giấu tin trong video…*", ghi "Chủ nhiệm bộ môn phân công".

⏸ **Ngoài camera:** chạy **giai đoạn 4**, F5 mọi cửa sổ.

---

### SPRINT 4 — Tiến độ, báo cáo, lịch họp (khoảng 4 phút) · Giai đoạn 4

**Cảnh 11 — Mốc tiến độ và task ★** (cửa sổ B `thanh.nt`, cửa sổ C `duc.nm224012`)
1. `thanh.nt` → **Mốc & task**, nhóm *Hệ thống quản lý và theo dõi đồ án*: các mốc tuần / tháng, task quá hạn tô đỏ.
2. Thêm một task trong mốc, giao cho Nguyễn Minh Đức: "Viết chương kết luận", hạn 3 ngày, ưu tiên Cao.
3. `duc.nm224012` → **Tổng quan**: khối việc gấp; chuông có thông báo task mới. **Mốc & task** → đổi task sang **Đang làm** → **Xong**.
> *"Giảng viên lập mốc theo tuần hoặc tháng và giao task. Sinh viên tự cập nhật trạng thái, việc sắp đến hạn hiện ngay ở trang tổng quan."*

**Cảnh 12 — Báo cáo tiến độ và lịch họp** (cửa sổ C `duc.nm224012`, cửa sổ B `thanh.nt`)
1. `duc.nm224012` → **Báo cáo tiến độ** → mốc đang "Chưa nộp" → **Nộp báo cáo**: đính kèm file PDF (hoặc link GitHub) → Gửi.
2. `thanh.nt` → **Báo cáo tiến độ** → **Duyệt báo cáo** → **Yêu cầu sửa**, nhận xét "Bổ sung số liệu kiểm thử".
3. `duc.nm224012` → **Nộp lại** → báo cáo lên **phiên bản 2**, lịch sử phiên bản còn đủ.
4. `duc.nm224012` → **Lịch họp**: lịch tuần của thầy Thành → đặt một slot trống.
> *"Báo cáo nộp nhiều phiên bản, file được kiểm tra đúng PDF hay DOCX thật. Sinh viên đặt lịch họp 30 phút với giảng viên; mỗi nhóm giữ tối đa một lịch sắp tới."*

**Cảnh 13 — Báo cáo cuối kỳ** (cửa sổ C `manh.nd224810`, cửa sổ B `vui.lb`)
1. `manh.nd224810` → **Báo cáo tiến độ** → mục **Báo cáo cuối kỳ** (chỉ mở trong mốc nộp báo cáo) → nộp.
2. `vui.lb` → duyệt báo cáo cuối kỳ.
> *"Đồ án có báo cáo cuối kỳ được duyệt sẽ đủ điều kiện bảo vệ. Dữ liệu mẫu đã có sẵn 14 đồ án đủ điều kiện để lập hội đồng ở phần tiếp theo."*

---

### SPRINT 5 — Hội đồng bảo vệ và chấm điểm (khoảng 5–6 phút) · Giai đoạn 4

> *"Trường có 2 khoa, KHMT và KTMT. Khoa gắn với chủ đề đề tài. Hội đồng gom theo chủ đề, nên mỗi hội đồng thuộc một khoa. Giáo vụ lập hội đồng, chủ nhiệm khoa của khoa đó chốt lịch."*

**Cảnh 14 — Giáo vụ lập hội đồng ★** (cửa sổ A, `ha.nguyen`)
1. **Hội đồng bảo vệ**: ATKGS01 (Đã chốt lịch, nhãn KTMT), AIOT01 (Nháp); dòng "14 đồ án đủ điều kiện chưa có lịch".
2. **Tạo hội đồng**: ngày **08/01/2027**, phòng D6-101, giờ **08:00–17:00**.
3. Mục 1: ô chủ đề chọn **Blockchain và ứng dụng · KHMT (8)** → **Chọn tất cả (8)**: mã tự điền `BLOCKCHAIN01`; giờ từng lượt tự dời qua nghỉ trưa.
4. Mục 3: bấm ô thành viên: mỗi giảng viên hiện bộ môn, số việc, **Rảnh / Bận**; GVHD của đồ án trong hội đồng bị **mờ**. Gõ `ngoc` → chọn **Trần Nguyên Ngọc** làm Chủ tịch.
5. **Gợi ý thành viên & phản biện** → điền đủ thư ký, ủy viên và 8 phản biện → **Lưu nháp**.
> *"Hệ thống chặn trùng phòng, trùng giờ giảng viên, phản biện trùng hướng dẫn, và chặn lẫn đồ án của hai khoa."*

**Cảnh 15 — Chủ nhiệm khoa chốt lịch ★** (cửa sổ A, `phuong.nh`, vai trò **Chủ nhiệm khoa**)
1. **Tổng quan**: khối "Hội đồng chờ bạn chốt lịch" có BLOCKCHAIN01; chuông "Có hội đồng chờ chốt lịch".
2. **Hội đồng bảo vệ** → tab **Nháp** → BLOCKCHAIN01 → **Chốt lịch** → xác nhận.
3. Chỉ vào AIOT01 (khoa KTMT): `phuong.nh` **không có nút Chốt lịch**. *(Tuỳ chọn: đăng nhập `vinh.lt`, Chủ nhiệm khoa KTMT, thì thấy nút.)*
> *"Chủ nhiệm khoa chỉ chốt hội đồng của khoa mình. Chủ nhiệm bộ môn chỉ được xem."*

**Cảnh 16 — Sinh viên xem lịch bảo vệ** (cửa sổ C, `minh.dq224601`)
1. Chuông "Lịch bảo vệ chính thức" → **Lịch bảo vệ**: BLOCKCHAIN01, ngày 08/01/2027, phòng, giờ lượt của mình, GVHD, GV phản biện, thành viên hội đồng.

**Cảnh 17 — Chấm điểm và chủ tịch chốt điểm ★** (hội đồng ATKGS01)
1. Cửa sổ C `chau.lm224265` → **Lịch bảo vệ**: ghi "Điểm hiện ở đây sau khi Chủ tịch hội đồng chốt điểm".
2. Cửa sổ B `ngoc.tn` (vai trò **Giảng viên**) → **Chấm điểm** → khối "Bạn là Chủ tịch hội đồng" → **Bảng điểm ATKGS01**: còn 1 sinh viên thiếu điểm, **chưa có nút Chốt điểm**.
3. Cửa sổ B `lan.nth` → **Chấm điểm**, tab **Điểm bảo vệ** → Lê Minh Châu → **Chấm** **7.6** → **Gửi điểm**.
4. Cửa sổ B `duc.tv` (vai trò **Giảng viên**) → tab **Điểm phản biện** → Lê Minh Châu (Nháp) → **Sửa** → **Gửi điểm**.
5. Cửa sổ B `ngoc.tn` → **Bảng điểm ATKGS01** → giờ có nút **Chốt điểm** → chốt.
6. Cửa sổ C `chau.lm224265` → F5 **Lịch bảo vệ**: 3 đầu điểm và **Điểm đồ án 7.3**.
> *"Giảng viên hướng dẫn, phản biện và thành viên hội đồng chấm riêng. Điểm đồ án là trung bình 3 đầu điểm. Chỉ chủ tịch chốt được, và chỉ khi đủ điểm."*

**Cảnh 18 — Mở khóa điểm và phân quyền** (cửa sổ A)
1. `vinh.lt` (vai trò **Chủ nhiệm khoa**, ATKGS01 thuộc KTMT) → **Hội đồng bảo vệ** → tab **Đã chốt điểm** → ATKGS01 → **Bảng điểm** → **Mở khóa điểm**: hội đồng về "Đã chốt lịch", sinh viên tạm không thấy điểm.
2. `duc.tv` (vai trò **Chủ nhiệm bộ môn**) → **Hội đồng bảo vệ**: xem được nhưng **không có nút** chốt / mở lại / mở khóa.

### Kết (30 giây) ★

Quay lại **Tổng quan** của `ha.nguyen`.
> *"Một đợt đồ án đi trọn vòng: tài khoản, đề tài, nguyện vọng, tiến độ, hội đồng, điểm. Hệ thống có 25 unit test và 19 integration test trên MySQL thật, phát hiện và sửa nhiều lỗi thao tác đồng thời. Cảm ơn thầy cô và các bạn đã theo dõi."*

---

## 4. Bản rút gọn trên lớp (khoảng 10 phút)

Chỉ làm các cảnh có ★: **Mở đầu → 2 → 4 → 5 → 6 → 7 → 9 → 11 → 14 → 15 → 17 → Kết**.

Chuẩn bị trước giờ lên lớp: reset dữ liệu, chạy **giai đoạn 1**, đăng nhập sẵn 3 cửa sổ. Hai lần chuyển giai đoạn (1 → 2 trước cảnh 7, 3 → 4 trước cảnh 11) để một bạn chạy lệnh trong lúc người thuyết trình nói phần giới thiệu sprint tiếp theo.

---

## 5. Gặp sự cố khi quay

| Hiện tượng | Xử lý |
|---|---|
| Thao tác báo "Ngoài thời gian …" | Chưa chạy đúng giai đoạn, hoặc chưa F5 sau khi chạy |
| Trang báo hết phiên / tự về trang đăng nhập | Phiên hết hạn sau 30 phút: đăng nhập lại |
| Không thấy menu cần dùng | Kiểm tra nút **Vai trò** (người nhiều vai trò) |
| Dữ liệu lệch do quay lỗi giữa chừng | Reset (mục 2 bước 1), chạy lại giai đoạn của cảnh đang quay |
| Cảnh 12 không đặt được lịch họp | Nhóm đã có một lịch sắp tới (mỗi nhóm tối đa 1): hủy lịch cũ hoặc bỏ qua bước này |
| Lệnh chạy giai đoạn báo sai mật khẩu MySQL | File `.env` đổi `MYSQL_ROOT_PASSWORD`: thay `root_dev_pass` trong lệnh |

## 6. Giới hạn đã biết

- Giao diện duyệt báo cáo cuối kỳ **chưa có ô "Xác nhận đủ điều kiện bảo vệ"** (API đã hỗ trợ `mark_eligible`). Vì vậy cảnh 13 không chuyển nhóm 2 sang Sprint 5; hội đồng dùng 14 đồ án mẫu đã đủ điều kiện.
- Các file `demo/*.sql` chỉ dùng cho demo: chúng sửa trực tiếp mốc trong database, bỏ qua kiểm tra của API.
