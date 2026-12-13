# Sprint 3 — Luồng hoạt động & kiểm thử

**Quản lý danh sách đề tài theo học kỳ:** giảng viên đề xuất đề tài (S3.1), sinh viên đăng ký nguyện vọng 1-2-3 (S3.2), giảng viên xét duyệt (S3.3), Chủ nhiệm bộ môn phân công sinh viên chưa có đề tài (PB-09).

Báo cáo công việc đã làm: [sprint3_bao_cao_cong_viec.md](sprint3_bao_cao_cong_viec.md).

**Mục lục:** 1. Vai trò & trang · 2. Mốc thời gian · 3. Luồng chi tiết · 4. Quy tắc nghiệp vụ · 5. Kiểm thử tay · 6. Unit test tự động


> **Cập nhật ở Sprint 5 (13/12/2026):** đơn vị CNBM quản lý là **bộ môn** (trước đây ghi nhầm là "khoa"); demo có 3 bộ môn: An ninh mạng (CNBM `duc.tv`), Hệ thống nhúng (CNBM `ngoc.tn`), Khoa học dữ liệu (CNBM `dung.ct`, thêm ở Sprint 5). Đề tài có thêm trường **Chủ đề** (bắt buộc khi đề xuất), Danh sách đề tài lọc được theo chủ đề. Dữ liệu mẫu Sprint 5 thêm 20 sinh viên đã có đồ án nên tổng sinh viên là 40 (số chưa có đề tài vẫn 16). Logic Sprint 3 không đổi; 51 kiểm tra giao diện Sprint 3 chạy lại đều đạt.

---

## 1. Vai trò & trang

| Vai trò | Trang | Việc chính |
|---|---|---|
| Giảng viên | **Đề tài của tôi**, **Duyệt đăng ký** | Đề xuất đề tài; nhận / từ chối nguyện vọng |
| Chủ nhiệm bộ môn (CNBM) | **Duyệt đề tài**, **Phân công đề tài** | Duyệt đề tài của bộ môn mình; xếp sinh viên (toàn trường) chưa có đề tài vào đề tài còn chỗ **của bộ môn mình** |
| Sinh viên | **Danh sách đề tài**, **Đăng ký nguyện vọng** | Chọn 1–3 đề tài (của bất kỳ bộ môn nào), xem lại, ghi chú, gửi; theo dõi kết quả |
| Giáo vụ | **Học kỳ & đợt đồ án** (Sprint 2), **Phân công đề tài** (chỉ xem) | Đặt mốc đề xuất / đăng ký; theo dõi sinh viên chưa có đề tài để nhắc các CNBM |
| Mọi vai trò | **Tổng quan** | Tóm tắt việc cần làm, thông báo |

**Bộ môn và CNBM.** Mỗi giảng viên thuộc một bộ môn; mỗi bộ môn có một CNBM. Demo có 3 bộ môn: An ninh mạng, Hệ thống nhúng, Khoa học dữ liệu. Mỗi **đề tài** thuộc bộ môn của giảng viên ra đề → CNBM duyệt và quản lý **chỗ trong đề tài của bộ môn mình**.

**Sinh viên không gắn cố định với một bộ môn.** Ngành IT có nhiều chương trình: IT1 (gần KHMT), IT2 (gần KTMT), nhưng IT-E6, IT-E7, IT-E10, IT-EP (Việt–Pháp)… không rõ thuộc bộ môn nào. Vì vậy hệ thống **không dùng bộ môn của sinh viên để quyết định ai phân công**: sinh viên được chọn đề tài của bất kỳ bộ môn nào, và khi phân công thì mọi CNBM đều thấy mọi sinh viên chưa có đề tài (mục 3.4). Trường "bộ môn" trong hồ sơ sinh viên chỉ để tham khảo.

Người vừa là giảng viên vừa là CNBM chọn vai trò ở nút **Vai trò** trên thanh trên.

## 2. Mốc thời gian

| Mốc (giáo vụ đặt) | Trong mốc được làm gì |
|---|---|
| **Đề xuất đề tài** | Giảng viên tạo đề tài mới, sửa đề tài đang chờ duyệt |
| **Đăng ký đề tài** | Sinh viên gửi / sửa / huỷ nguyện vọng. Quy tắc *NV trên được xét trước* có hiệu lực |
| **Sau mốc đăng ký** | Sinh viên không sửa nguyện vọng nữa. Giảng viên nhận được mọi NV còn chờ (bỏ quy tắc NV trên). CNBM phân công sinh viên chưa có đề tài |

Không khoá theo mốc: CNBM duyệt đề tài; giảng viên xét nguyện vọng; giảng viên sửa đề tài bị *yêu cầu chỉnh sửa* (được tới hết mốc đăng ký).
Hai mốc **không được chồng nhau** (quy tắc Sprint 2).

Dữ liệu demo: đề xuất **23/11–05/12/2026 (đã đóng)**, đăng ký **06/12–20/12/2026 (đang mở)**.

## 3. Luồng chi tiết

### 3.1 Đề tài (S3.1)

```
Giảng viên gửi ──> Chờ duyệt ──┬──> Đã duyệt ──────────> sinh viên thấy và đăng ký được
                    ^          ├──> Cần chỉnh sửa ──> giảng viên "Sửa và gửi lại" ──┐
                    │          └──> Từ chối                                          │
                    └────────────────────────────────────────────────────────────────┘
```

1. Giảng viên (**Đề tài của tôi** → **Đề xuất đề tài**): tên (≥ 5 ký tự), mô tả (≥ 20 ký tự), **chủ đề** (bắt buộc — thêm ở Sprint 5, để giáo vụ gom đồ án cùng hướng vào một hội đồng), yêu cầu kỹ năng, số sinh viên tối đa 1–5 → *Chờ duyệt*; CNBM của bộ môn nhận thông báo. Một giảng viên có nhiều đề tài.
2. CNBM (**Duyệt đề tài**): **Duyệt** → hiện ngay cho sinh viên; **Yêu cầu sửa** / **Từ chối** → **bắt buộc lý do**. Mỗi lần duyệt lưu lịch sử; giảng viên nhận thông báo kèm ghi chú.
3. Đề tài *Cần chỉnh sửa*: giảng viên **Sửa và gửi lại** → về *Chờ duyệt*, CNBM thấy nhãn "Gửi lại sau chỉnh sửa".
4. Nút trong form sửa: *Gửi đề tài* (mới) · *Lưu thay đổi* (đang chờ duyệt — vẫn chờ, không báo lại CNBM) · *Lưu và gửi lại* (sau yêu cầu sửa — báo CNBM).
5. Xoá: chỉ đề tài chưa được duyệt và chưa có ai đăng ký.

### 3.2 Nguyện vọng của sinh viên (S3.2)

```
Chọn ở Danh sách đề tài ──> Bản nháp (trên trình duyệt, "Chưa gửi") ──> Xem lại & gửi ──> Chờ giảng viên duyệt ──┬──> Được nhận
                                                                                                                 ├──> Bị từ chối
                                                                                                                 └──> Đã huỷ
```

**Bước 1 — chọn (trang Danh sách đề tài):** tìm / lọc đề tài, bấm **Thêm vào NV1/NV2/NV3**. Khung **Nguyện vọng của bạn** bên phải: đổi thứ tự (↑↓), bỏ (✕). Đây là **bản nháp**: giảng viên **chưa thấy**. Đủ 3 thì các đề tài khác hiện "Đã đủ 3 nguyện vọng".

**Bước 2 — xem lại & gửi (trang Đăng ký nguyện vọng):** thẻ NV1–NV3 (không chọn đề tài ở đây), viết **ghi chú / đề xuất ý tưởng** cho từng giảng viên (≤ 250 ký tự), bấm **Gửi nguyện vọng**. Từ lúc này giảng viên thấy. Muốn thêm / đổi đề tài → quay lại Danh sách đề tài.

**Chống quên gửi:** bản nháp khác bản đã gửi → dải vàng "chưa gửi" ở Danh sách đề tài, Đăng ký nguyện vọng và Tổng quan. **Huỷ thay đổi** đưa bản nháp về bản đã gửi.

**Sau khi gửi:** gửi lại sẽ **thay toàn bộ NV đang chờ** bằng danh sách mới; NV đã được xử lý không đổi. Huỷ từng NV đang chờ ở tab *Nguyện vọng đã đăng ký*. Tab này hiện phản hồi / lý do của giảng viên và "Được xét sau khi NV1 có kết quả" cho NV đang phải chờ.

**Ý nghĩa các trạng thái nguyện vọng**

| Trạng thái | Khi nào |
|---|---|
| Chờ giảng viên duyệt | Đã gửi, chưa có kết quả |
| Được nhận | Giảng viên nhận, hoặc CNBM phân công (ghi chú "Chủ nhiệm bộ môn phân công") |
| Bị từ chối | Giảng viên từ chối (kèm lý do), hoặc đề tài đã đủ người ("Đề tài đã đủ số lượng sinh viên") |
| Đã huỷ | Sinh viên tự huỷ ("Sinh viên tự huỷ"), hoặc tự huỷ khi được nhận ở đề tài khác ("Tự huỷ: bạn đã được nhận vào đề tài khác") |

### 3.3 Giảng viên xét nguyện vọng (S3.3)

Trang **Duyệt đăng ký**: nguyện vọng theo từng đề tài; mỗi dòng có MSSV, lớp, email, NV mấy, ghi chú của sinh viên, số NV khác sinh viên đang chờ.

**Quy tắc NV trên được xét trước (phương án B)**
- Giảng viên chỉ **Nhận** được NV k của một sinh viên khi NV 1..k-1 của sinh viên đó **không còn chờ** (bị từ chối hoặc sinh viên huỷ).
- Dòng đang phải chờ: nút **Nhận** mờ, ghi "Chờ NV1 của sinh viên được xét…" (không ghi giảng viên NV1 là ai). **Từ chối** thì luôn được.
- **Hết mốc đăng ký → mở khoá hết**, để giảng viên chậm xét không giữ sinh viên mãi.
- Thứ tự hiển thị: NV nhận được ngay lên đầu (NV1 trước, ai gửi trước xếp trước) → NV đang chờ NV trên → đã nhận → đã xử lý.

Ví dụ: An gửi NV1 thầy A, NV2 cô B. Cô B thấy An nhưng chưa nhận được. Thầy A từ chối → cô B nhận được. Nếu thầy A nhận → An vào đề tài thầy A, NV2 tự huỷ.

**Khi giảng viên Nhận** (hộp xác nhận nói rõ hệ quả):
1. Kiểm tra đề tài còn chỗ (khoá dữ liệu: hai người bấm cùng lúc không vượt số lượng).
2. Tạo nhóm đồ án cho đề tài nếu chưa có, thêm sinh viên vào nhóm.
3. Các NV khác đang chờ của sinh viên **tự huỷ**.
4. Đề tài **vừa đủ người** → NV còn chờ vào đề tài **tự bị từ chối**.

**Khi giảng viên Từ chối:** bắt buộc lý do; sinh viên thấy lý do, không chọn lại được đề tài đó, chọn đề tài khác nếu đợt còn mở.

**Vì sao chọn B:** A (ai nhận trước được trước) làm thứ tự NV gần như vô nghĩa — sinh viên có thể mất NV1. C (xét theo vòng: vòng 1 chỉ NV1…) công bằng nhất nhưng phải thêm mốc, sửa Sprint 2, chậm có kết quả. B tôn trọng thứ tự NV mà không thêm mốc.

### 3.4 Phân công sinh viên chưa có đề tài (PB-09)

**Nguyên tắc: CNBM lấp chỗ trống trong đề tài của bộ môn mình** (không phân công theo bộ môn của sinh viên — xem mục 1).

| Ai | Thấy gì | Làm được gì |
|---|---|---|
| CNBM | **Mọi sinh viên toàn trường** chưa thuộc nhóm đồ án nào trong đợt (kèm chương trình / lớp, tình trạng nguyện vọng) + **đề tài đã duyệt, còn chỗ của bộ môn mình** | Sau mốc đăng ký: xếp sinh viên vào một đề tài còn chỗ **của bộ môn mình** |
| Giáo vụ | Cùng danh sách sinh viên + đề tài còn chỗ toàn trường | **Chỉ xem**, để nhắc CNBM các bộ môn |

Tình trạng nguyện vọng của sinh viên: *Chưa gửi nguyện vọng* / *Còn nguyện vọng đang chờ* / *Bị từ chối / huỷ hết*. Lọc được theo **chương trình** (IT1, IT2, IT-E6, IT-E10, IT-EP…) và theo tình trạng.

**Các bước**
1. **Trong mốc đăng ký:** chỉ xem, nút **Phân công** khoá (không tranh chỗ với sinh viên đang đăng ký).
2. **Sau mốc đăng ký:** CNBM bấm **Phân công** ở một sinh viên → chọn đề tài **đã duyệt, còn chỗ, của bộ môn mình** → ghi chú (tuỳ chọn) → **Phân công**.
3. Không cần giảng viên đồng ý. Hệ thống xếp sinh viên vào nhóm như khi giảng viên nhận: NV đang chờ của sinh viên **tự huỷ**; đề tài vừa đủ → NV còn chờ vào đề tài **tự bị từ chối**. Nguyện vọng được ghi "Chủ nhiệm bộ môn phân công".
4. Sinh viên và giảng viên hướng dẫn nhận thông báo; sinh viên biến khỏi danh sách của **mọi** CNBM và giáo vụ.

**Hai CNBM cùng chọn một sinh viên**
- **Ai bấm Phân công trước thì được**; một sinh viên không bao giờ thuộc hai nhóm.
- Người sau nhận báo lỗi nói rõ: *"Sinh viên đã được phân công vào đề tài "…" bởi <tên CNBM> lúc <giờ>"*, danh sách tự tải lại.
- Kể cả khi hai người bấm **đúng cùng lúc**: database có khoá duy nhất (sinh viên, đợt) ở bảng thành viên nhóm đồ án → người ghi sau bị từ chối, không lưu nửa chừng.
- Danh sách cũng **tự tải lại khi quay lại tab** trình duyệt, để ít khi làm việc trên danh sách cũ.
- Không có cơ chế "giữ chỗ" sinh viên: trường hợp trùng hiếm, khi xảy ra thì các thầy cô trao đổi trực tiếp.

**Thống kê của CNBM** (trang Duyệt đề tài, Tổng quan): *chỗ trong đề tài của bộ môn đã có sinh viên (x / y)* và *số sinh viên toàn trường chưa có đề tài* — không đếm "sinh viên của bộ môn".

### 3.5 Thông báo

| Sự kiện | Người nhận |
|---|---|
| Giảng viên gửi đề tài / gửi lại sau chỉnh sửa | CNBM của bộ môn |
| CNBM duyệt / yêu cầu sửa / từ chối | Giảng viên |
| Giảng viên nhận / từ chối; đề tài đủ người | Sinh viên |
| CNBM phân công | Sinh viên + giảng viên hướng dẫn |

## 4. Quy tắc nghiệp vụ

| # | Quy tắc |
|---|---|
| R1 | Chỉ giảng viên tạo đề tài; chỉ chủ đề tài sửa / xoá; chỉ sửa đề tài *Chờ duyệt* / *Cần chỉnh sửa*; chỉ xoá đề tài chưa duyệt, chưa ai đăng ký |
| R2 | Tên ≥ 5 ký tự, mô tả ≥ 20 ký tự, số sinh viên 1–5 |
| R3 | CNBM chỉ duyệt đề tài của bộ môn mình, chỉ đề tài đang *Chờ duyệt*; từ chối / yêu cầu sửa bắt buộc lý do |
| R4 | Sinh viên chỉ thấy đề tài *Đã duyệt* của học kỳ hiện tại |
| R5 | 1–3 nguyện vọng, không trùng đề tài; ghi chú ≤ 250 ký tự; chỉ gửi / huỷ trong mốc đăng ký |
| R6 | Không gửi NV vào đề tài đã đủ, chưa duyệt, hoặc đã từ chối mình |
| R7 | Đã được nhận (hoặc được phân công) thì không đăng ký / sửa nguyện vọng nữa |
| R8 | NV trên được xét trước (tới hết mốc đăng ký); từ chối luôn được |
| R9 | Được nhận → NV khác tự huỷ; đề tài vừa đủ → NV còn chờ tự bị từ chối |
| R10 | Một sinh viên chỉ thuộc một nhóm đồ án trong một đợt |
| R11 | Giảng viên từ chối nguyện vọng bắt buộc lý do |
| R12 | CNBM phân công: chỉ sau mốc đăng ký; sinh viên **toàn trường** chưa có đề tài; đề tài phải **của bộ môn CNBM**, đã duyệt, còn chỗ. Giáo vụ chỉ xem |
| R13 | Hai CNBM chọn trùng một sinh viên: người phân công trước được, người sau bị từ chối kèm thông tin ai đã phân công |

---

## 5. Kiểm thử tay

### 5.1 Chuẩn bị

1. Mở **Docker Desktop**, đợi *Engine running*.
2. Trong thư mục dự án: `docker compose down -v && docker compose up -d --build` (đưa dữ liệu về ban đầu). Đợi 30–60 giây, `docker compose ps` thấy cả hai container **(healthy)**.
3. Mở http://127.0.0.1:8000/login.html, bấm **Ctrl + F5** một lần. Mật khẩu chung **`Password@123`**.
4. `duc.tv`, `ngoc.tn` mặc định vào với vai trò *Chủ nhiệm bộ môn*; đổi ở nút **Vai trò** → **Giảng viên** khi cần.
5. Làm **theo thứ tự KB1 → KB5**, rồi các trường hợp chặn. **KB5 phải làm cuối** (đóng mốc đăng ký). Làm lại từ đầu thì reset như bước 2.

### 5.2 Tài khoản dùng trong kiểm thử

| Tài khoản | Vai trò | Dùng cho |
|---|---|---|
| `quan.lm234906@sis.demo.edu.vn` | Sinh viên lớp IT1, chưa đăng ký gì | KB1, KB3 |
| `nam.lh224388@sis.demo.edu.vn` | Sinh viên lớp IT-E10, NV1 thầy Đức, NV2 thầy Ngọc | KB2 |
| `tam.lt234297@sis.demo.edu.vn` | Sinh viên lớp IT-E10, NV1 cô Oanh, NV2 thầy Thành | KB4 |
| `uyen.mp235218@sis.demo.edu.vn` | Sinh viên lớp IT-E6, đã được nhận | C4 |
| `thao.dp225036@sis.demo.edu.vn` | Sinh viên lớp IT-EP, NV duy nhất đã huỷ (bắt đổi mật khẩu lần đầu) | KB5 |
| `thanh.nt@demo.edu.vn` | Giảng viên KHMT | KB4, C2, C5, C6 |
| `oanh.nt@demo.edu.vn` | Giảng viên KHMT, có đề tài cần sửa | KB3, KB4 |
| `vui.lb@demo.edu.vn`, `lan.nth@demo.edu.vn` | Giảng viên KTMT | KB1, KB5 |
| `duc.tv@demo.edu.vn` | GV + CNBM Bộ môn An ninh mạng | KB3, C3, KB5 |
| `ngoc.tn@demo.edu.vn` | GV + CNBM Bộ môn Hệ thống nhúng | KB2, KB5 |
| `ha.nguyen@demo.edu.vn` | Giáo vụ (xem danh sách chưa có đề tài, dời mốc) | KB5 |

### 5.3 Kịch bản chính

#### KB1 — Sinh viên chọn & gửi nguyện vọng

Đăng nhập **`quan.lm234906@sis.demo.edu.vn`**.

| Bước | Làm | Kết quả đúng |
|---|---|---|
| 1 | Menu **Danh sách đề tài** | Hộp xanh "Đang mở đăng ký nguyện vọng"; "20 đề tài · 7 giảng viên"; khung **Nguyện vọng của bạn** bên phải trống |
| 2 | Gõ "thực tế ảo" vào ô tìm | Thầy Trịnh Thành Trung lên đầu, đề tài VR đứng đầu nhóm, chữ khớp tô vàng |
| 3 | Bấm **Thêm vào NV1** ở đề tài VR; xoá ô tìm, gõ "zalo", bấm **Thêm vào NV2** ở *Ứng dụng điểm danh… Zalo Mini App* | Khung: NV1 VR, NV2 Zalo, nhãn vàng *Chưa gửi* |
| 4 | Trong khung bấm ↑ ở NV2 | Zalo thành NV1, VR thành NV2 |
| 5 | Vào **Tổng quan** | Dải vàng "Bạn có 2 nguyện vọng chưa gửi" |
| 6 | Quay lại **Danh sách đề tài** → **Xem lại & gửi (2)** | Trang đăng ký hiện 2 thẻ NV1 Zalo, NV2 VR (không có ô chọn / ô tìm đề tài); dải "Bạn có thay đổi chưa gửi" |
| 7 | Ghi chú NV1: "Em đề xuất thêm điểm danh bằng QR động" → **Gửi nguyện vọng** | "Đã gửi 2 nguyện vọng cho giảng viên"; tab danh sách 2 dòng *Chờ giảng viên duyệt*; NV2 ghi "Được xét sau khi NV1 có kết quả" |
| 8 | Đăng nhập `vui.lb` → **Duyệt đăng ký** | Thấy Lưu Minh Quân NV1 ở đề tài Zalo kèm ghi chú |

#### KB2 — Nhận vào đề tài chỉ có 1 chỗ

Đăng nhập **`ngoc.tn@demo.edu.vn`**, **Vai trò → Giảng viên**.

| Bước | Làm | Kết quả đúng |
|---|---|---|
| 1 | **Duyệt đăng ký**, đề tài *…rừng nhiệt đới… MODIS* (0 / 1) | Bùi Thị Hồng Nhung (NV1), Phan Quốc Bảo (NV1) nhận được; Lê Hoàng Nam (NV2) **mờ**, "Chờ NV1…" |
| 2 | **Nhận** Nhung | Hộp xác nhận: "Đề tài sẽ đủ 1 sinh viên: 2 nguyện vọng còn lại bị từ chối tự động" |
| 3 | **Nhận sinh viên** | Đề tài biến khỏi danh sách. Bỏ tick **Chỉ hiện nguyện vọng chờ duyệt** → "Đã nhận: Bùi Thị Hồng Nhung"; Bảo, Nam *Bị từ chối* "Đề tài đã đủ số lượng sinh viên" |
| 4 | Đăng nhập **`nam.lh224388`** → **Đăng ký nguyện vọng** | NV2 *Bị từ chối* kèm lý do; NV1 (ZKP) vẫn *Chờ giảng viên duyệt* |

#### KB3 — Sửa đề tài theo yêu cầu, bộ môn duyệt, sinh viên thấy

| Bước | Đăng nhập | Làm | Kết quả đúng |
|---|---|---|---|
| 1 | **`oanh.nt`** | **Đề tài của tôi** | Đề tài *…ký sinh trùng sốt rét…* xếp đầu, *Cần chỉnh sửa*, hộp "Bộ môn yêu cầu chỉnh sửa: …"; đề tài *Nhận dạng mống mắt* có hộp đỏ "Lý do từ chối" |
| 2 | | **Sửa và gửi lại** → thêm vào mô tả "Dữ liệu: bộ ảnh NIH Malaria; đánh giá bằng mAP." → **Lưu và gửi lại** | Đề tài chuyển *Chờ duyệt* |
| 3 | **`duc.tv`** (CNBM) | **Duyệt đề tài**, tab *Chờ duyệt* | Đề tài sốt rét có nhãn "Gửi lại sau chỉnh sửa", lịch sử duyệt mở sẵn |
| 4 | | **Duyệt** → **Duyệt** | "Đã duyệt đề tài"; tab *Đã duyệt* tăng 1 |
| 5 | **`quan.lm…`** | **Danh sách đề tài** | "21 đề tài", có đề tài sốt rét và nút **Thêm vào NV…** |
| 6 | **`oanh.nt`** | **Tổng quan** → Thông báo | Có "Đề tài được duyệt" |

#### KB4 — NV2 chờ NV1 được xét

Dữ liệu sẵn: Lý Thanh Tâm có NV1 ở cô Oanh (*Phân tích video giám sát… y tế*), NV2 ở thầy Thành (*Chấm tính chuẩn động tác…*).

| Bước | Đăng nhập | Làm | Kết quả đúng |
|---|---|---|---|
| 1 | **`thanh.nt`** | **Duyệt đăng ký** | Dòng Tâm (NV2) xếp cuối, "Chờ NV1 của sinh viên được xét…", **Nhận** mờ, **Từ chối** bấm được; dòng thuộc tính "(1 đang chờ NV trên của sinh viên)" |
| 2 | **`tam.lt234297`** | **Đăng ký nguyện vọng** | NV2 ghi "Được xét sau khi NV1 có kết quả" |
| 3 | **`oanh.nt`** | **Duyệt đăng ký** → **Từ chối** Tâm, lý do "Cần kinh nghiệm xử lý video y tế" | "Đã từ chối nguyện vọng" |
| 4 | **`thanh.nt`** | Tải lại **Duyệt đăng ký** → **Nhận** Tâm | **Nhận** đã sáng; "Đã nhận: Lý Thanh Tâm" |

#### KB5 — Phân công sinh viên chưa có đề tài (làm cuối)

Số liệu dưới đây tính trên dữ liệu gốc (KB1–KB4 không đổi các con số này nếu làm đúng thứ tự; nếu lệch 1–2 sinh viên là do đã nhận / phân công thêm ở bước trước).

| Bước | Đăng nhập | Làm | Kết quả đúng |
|---|---|---|---|
| 1 | **`ngoc.tn`** (CNBM Bộ môn Hệ thống nhúng) | Menu **Phân công đề tài** | "… / 40 sinh viên (toàn trường) chưa có đề tài" — có cả sinh viên IT1, IT-E10, IT-EP…; cột **Chương trình / lớp**; hộp "Chưa phân công được… sau khi hết mốc đăng ký"; nút **Phân công** mờ |
| 2 | | **Bộ lọc → Chương trình → IT-EP** | Chỉ còn sinh viên lớp IT-EP (Đặng Phương Thảo, Hồ Ngọc Hân) |
| 3 | **`ha.nguyen`** (giáo vụ) | Menu **Phân công đề tài** | Cùng danh sách sinh viên, **không có nút Phân công**, ghi "Chỉ Chủ nhiệm bộ môn phân công…" |
| 4 | **`ha.nguyen`** | **Học kỳ & đợt đồ án** → **Sửa đợt** HK 2026.1 → mốc *Sinh viên đăng ký đề tài*: Bắt đầu `06/12/2026 00:00`, Kết thúc `06/12/2026 00:30` (thời điểm **đã qua**) → **Lưu thay đổi** | Lưu thành công (mốc đăng ký đã kết thúc) |
| 5 | **`duc.tv`** (CNBM KHMT) | Mở **Phân công đề tài** ở **một tab riêng**, để đó (chưa bấm gì) | Hộp xanh "Đã hết mốc đăng ký"; danh sách có Đặng Phương Thảo |
| 6 | **`ngoc.tn`** (tab / trình duyệt khác) | Tải lại **Phân công đề tài** → **Phân công** ở dòng Vương Đình Phúc | Hộp thoại cảnh báo "còn 1 nguyện vọng đang chờ; các nguyện vọng này sẽ tự huỷ" → bấm **Huỷ** |
| 7 | | **Phân công** ở dòng Thảo → bấm **Phân công** khi chưa chọn đề tài | Báo "Chọn đề tài". Danh sách đề tài **chỉ có đề tài của Bộ môn Hệ thống nhúng** |
| 8 | | Chọn *Giấu tin trong video và ứng dụng — Nguyễn Thị Hoàng Lan* → **Phân công** | "Đã phân công Đặng Phương Thảo…"; Thảo biến khỏi danh sách |
| 9 | **`duc.tv`** (tab ở bước 5, **không tải lại**) | **Phân công** ở dòng Thảo → chọn một đề tài KHMT → **Phân công** | Bị chặn: *"Sinh viên đã được phân công vào đề tài "Giấu tin trong video và ứng dụng" bởi Trần Nguyên Ngọc lúc …"*; danh sách tự tải lại, không còn Thảo |
| 10 | **`thao.dp225036`** (đổi mật khẩu lần đầu) | **Đăng ký nguyện vọng** | "Bạn đã được nhận vào đề tài *Giấu tin trong video…*", GVHD Nguyễn Thị Hoàng Lan; dòng nguyện vọng ghi "Chủ nhiệm bộ môn phân công" |
| 11 | **`lan.nth`** | **Tổng quan** → Thông báo | "Có sinh viên được phân công vào đề tài của bạn" |
| 12 | **`duc.tv`** (CNBM) | **Duyệt đề tài** / **Tổng quan** | Thống kê "x / y chỗ trong đề tài của bộ môn đã có sinh viên" và link "… sinh viên (toàn trường) chưa có đề tài" |

Xong KB5: reset dữ liệu (mục 5.1 bước 2).

### 5.4 Các trường hợp phải bị chặn

| # | Đăng nhập | Làm | Kết quả đúng |
|---|---|---|---|
| C1 | `quan.lm…` | Ở Danh sách đề tài chọn đủ 3 đề tài | Đề tài khác hiện nút mờ "Đã đủ 3 nguyện vọng" |
| C2 | `thanh.nt` | **Duyệt đăng ký** → **Từ chối** một sinh viên, để trống lý do | "Nhập lý do để sinh viên biết" |
| C3 | `duc.tv` (CNBM) | **Duyệt đề tài** → **Từ chối** đề tài của thầy Trung, để trống lý do | "Nhập lý do khi từ chối hoặc yêu cầu chỉnh sửa" |
| C4 | `uyen.mp235218` | **Đăng ký nguyện vọng** | Khối "Bạn đã được nhận vào đề tài"; tab đăng ký bị khoá |
| C5 | `thanh.nt` | **Đề tài của tôi** | Nút **Đề xuất đề tài** mờ, hộp "Đã hết thời gian đề xuất đề tài mới" |
| C6 | `thanh.nt` | Mở thẳng `/topic-review.html` hoặc `/assign.html` | "Bạn không có quyền xem trang này" |
| C7 | `ngoc.tn` (CNBM) | **Phân công đề tài** khi mốc đăng ký còn mở (KB5 bước 1) | Nút **Phân công** mờ, có lý do |
| C8 | `ha.nguyen` (giáo vụ) | **Phân công đề tài** | Không có nút **Phân công** (chỉ xem) |
| C9 | `duc.tv` (CNBM) | Phân công sinh viên mà CNBM khác vừa phân công (KB5 bước 9) | Bị chặn, báo rõ đề tài + người đã phân công |

### 5.5 Báo lỗi

Ghi: mã kịch bản (vd *KB2 bước 3*), tài khoản, ảnh chụp màn hình, kết quả mong đợi. Lỗi máy chủ thì kèm `docker compose logs --tail 50 backend`.

---

## 6. Unit test tự động

**Chạy** (không cần MySQL — dùng SQLite trong bộ nhớ, dữ liệu riêng cho test):

```bash
docker compose exec backend python -m unittest discover -s tests -v
```

Hoặc chạy trực tiếp trong `backend/` (đã cài `requirements.txt`): `python -m unittest discover -s tests -v`. Kết quả hiện tại: **11 test, OK**.

### `backend/tests/test_sprint3.py` (Sprint 3)

| Test | Kiểm tra |
|---|---|
| `test_topic_proposal_review_and_resubmit` | Chỉ giảng viên tạo đề tài; dữ liệu sai trả 422 (tên ngắn, số SV ngoài 1–5); CNBM của bộ môn được thông báo; CNBM bộ môn khác / giảng viên thường không duyệt được (403); từ chối / yêu cầu sửa thiếu lý do (422); yêu cầu sửa → giảng viên thấy ghi chú; duyệt lại đề tài không còn chờ (409); hết mốc đề xuất: không tạo mới / sửa đề tài chờ duyệt (400) nhưng sửa được đề tài cần chỉnh sửa; giảng viên khác không sửa được (403); duyệt → hiện cho sinh viên, đề tài chưa duyệt không hiện; không xoá đề tài đã duyệt, xoá được đề tài chờ duyệt; CNBM chỉ thấy đề tài bộ môn mình + thống kê chỗ trong đề tài của bộ môn và sinh viên toàn trường chưa có đề tài |
| `test_student_preferences_rules` | Ngoài mốc đăng ký không gửi được (400, `can_edit = false`); quá 3 NV, trùng đề tài, danh sách rỗng, ghi chú > 250 ký tự (422); đề tài chưa duyệt (400); giảng viên không dùng được API sinh viên (403); gửi 3 NV đúng thứ tự + ghi chú; gửi lại đổi thứ tự / bỏ bớt; danh sách đề tài trả `my_registration`; huỷ NV (huỷ lại 400, huỷ của người khác 404); chọn lại đề tài đã huỷ được |
| `test_lecturer_decisions_auto_cancel_and_full` | Thứ tự danh sách của giảng viên (NV1 trước, ai gửi trước xếp trước); giảng viên khác không xét được (404); từ chối thiếu lý do (422); nhận vào đề tài 1 chỗ → NV khác của sinh viên tự huỷ, NV khác vào đề tài tự bị từ chối "đã đủ", tạo đồ án đúng GVHD, thông báo; nhận lại (409); sinh viên đã được nhận không gửi thêm được; không chọn lại đề tài đã đủ / đã từ chối mình |
| `test_higher_preference_reviewed_first` | **NV trên xét trước**: `waiting_for_rank` đúng; nhận NV2 khi NV1 còn chờ → 409; giảng viên NV1 từ chối → NV2 mở khoá, xếp lên đầu, nhận được; sinh viên huỷ NV1 → NV2 mở khoá; hết mốc đăng ký → mở khoá, nhận NV2 được, NV1 tự huỷ |
| `test_head_assigns_students_without_topic` | **Phân công**: giảng viên thường không vào được (403); CNBM thấy **sinh viên toàn trường** chưa có đề tài + tình trạng NV (`NONE` / `PENDING` / `NO_RESULT`) và chỉ đề tài còn chỗ **của bộ môn mình**; còn mốc đăng ký → 400; **giáo vụ** thấy cùng danh sách + đề tài toàn trường, không phân công được (403); đề tài bộ môn khác (403), chưa duyệt (400); phân công vào đề tài 1 chỗ → NV chờ của sinh viên khác tự bị từ chối, sinh viên có đề tài, ghi chú "Chủ nhiệm bộ môn phân công", thông báo sinh viên + giảng viên; **CNBM bộ môn khác chọn trùng → 409 nói rõ đề tài + người đã phân công**; vào đề tài đã đủ (409); CNBM bộ môn CE xếp được sinh viên hồ sơ "bộ môn CS" vào đề tài CE; GVHD là giảng viên của đề tài; thống kê `seats_total` / `seats_taken` / `students_unassigned` |
| `test_requires_current_period` | Học kỳ hiện tại chưa có đợt đồ án → 404 với thông báo rõ ràng |

### `backend/tests/test_api.py` (Sprint 2 — chạy lại để đảm bảo không hỏng)

| Test | Kiểm tra |
|---|---|
| `test_health_and_frontend_static` | `/health`, phục vụ trang `login.html` |
| `test_auth_login_lock_disabled_and_change_password` | Đăng nhập nhiều vai trò, tài khoản vô hiệu hoá, khoá 15 phút sau 3 lần sai, đổi mật khẩu, kiểm tra quyền |
| `test_users_crud_unlock_and_import` | Thêm / sửa / khoá / mở khoá tài khoản, đổi vai trò, nhập danh sách |
| `test_semesters_periods_topics_and_archive` | Học kỳ, đợt, mốc thời gian (thứ tự, nằm trong học kỳ), đề tài theo học kỳ, học kỳ cũ |
| `test_announcements` | Thông báo theo người dùng |

### Kiểm thử tự động khác đã chạy trong sprint (không nằm trong repo)

- Gọi API trên MySQL thật (trigger, khoá dòng): lưu NV, nhận đề tài 1 chỗ, 409 / 400 / 403 / 422.
- Chạy giao diện bằng trình duyệt giả lập (jsdom) với backend thật: mở các trang theo vai trò không lỗi JavaScript; các luồng KB1–KB5 ở trên bằng thao tác bấm / nhập / gửi.
