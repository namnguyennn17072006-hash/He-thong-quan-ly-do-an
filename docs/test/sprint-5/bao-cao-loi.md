# Báo cáo lỗi Sprint 5

| Mã | Lỗi | Mức độ | Test case | Người phát hiện | Trạng thái |
|---|---|---|---|---|---|
| BUG-S5-01 | Hai hội đồng trùng phòng, trùng giờ cùng được lưu khi lưu đồng thời | Cao | IT-13 (integration) | Thiện | Đã sửa (`a609845`), IT-13 Đạt |
| BUG-S5-02 | CNBM bất kỳ chốt / mở lại / mở khóa điểm được mọi hội đồng | Cao | TC-S5-02, TC-S5-04, TC-S5-38, IT-18 | Thiện | Đã sửa (`7d416d7`, `6a5d4aa`), test lại Đạt |
| [BUG-S5-03](#bug-s5-03) | Bảng điểm vẫn hiện nút **Chốt điểm** khi còn sinh viên chưa đủ 3 đầu điểm | Nhỏ | TC-S5-42 | Hùng | Đã sửa (`16c794a`), test lại Đạt |
| [BUG-S5-04](#bug-s5-04) | Hội đồng mẫu ATKGS01 lẫn đồ án của 2 khoa nên không thuộc khoa nào: Chủ nhiệm khoa không mở khóa được điểm | Nhỏ | TC-S5-51 | Hùng | Đã sửa (`16c794a`), test lại Đạt |

BUG-S5-03, BUG-S5-04 **không hẳn là lỗi chức năng**: logic chốt / mở khóa điểm vẫn đúng luật, máy chủ chặn đúng. Đây là lỗi nhỏ do giao diện hiện thừa nút (BUG-S5-03) và do dữ liệu mẫu chưa tốt, database chưa có trigger kiểm tra "một hội đồng một khoa" (BUG-S5-04). Thiện đã sửa cả hai ở commit `16c794a` (đã gộp vào `main`); test lại ngày 13/12/2026 trên `main` `3131af6`: Đạt.

BUG-S5-01, BUG-S5-02 do Thiện tìm khi viết integration test (xem `docs/test/integration-test.md` ở PR #11). Hai lỗi phân quyền của sprint trước được sửa cùng đợt, test lại Đạt: BUG-S2-04 (TC-S5-59), BUG-S4-03 (TC-S5-60).

---

<a id="bug-s5-03"></a>
## BUG-S5-03: Bảng điểm vẫn hiện nút Chốt điểm khi còn sinh viên chưa đủ 3 đầu điểm (lỗi nhỏ, giao diện)

**Lỗi:** hộp thoại **Bảng điểm ATKGS01** của Chủ tịch ghi "Còn 1 sinh viên chưa đủ 3 đầu điểm. Chủ tịch chỉ chốt được khi tất cả đã đủ." nhưng vẫn có nút **Chốt điểm**. Bấm vào thì máy chủ chặn và báo lỗi "Còn 1 sinh viên chưa đủ 3 đầu điểm: Lê Minh Châu". Backlog (KB-S5-03 bước 2) ghi rõ: "không có nút Chốt điểm".

**Các bước:**
1. Reset DB. Đăng nhập `ngoc.tn@demo.edu.vn`, chọn vai trò **Giảng viên**.
2. Mở **Chấm điểm** → khối "Bạn là Chủ tịch hội đồng" → **Bảng điểm ATKGS01**.

**Ảnh:**

![BUG-S5-03](../anh-chup/BUG-S5-03.jpg)

**Nguyên nhân:** `frontend/js/defense-ui.js` (hàm `openScores`, khoảng dòng 95) thêm nút khi `data.council.can_finalize` là true. Backend tính `can_finalize` chỉ theo "là Chủ tịch và hội đồng đã chốt lịch", không xét còn thiếu điểm hay không.

**Đánh giá:** lỗi nhỏ ở giao diện, không ảnh hưởng dữ liệu.

**Đề xuất sửa (nếu sửa):** chỉ thêm nút khi `can_finalize && missing === 0` (hoặc backend trả `can_finalize = false` khi còn thiếu). Không ảnh hưởng dữ liệu vì máy chủ đã chặn (TC-S5-43).

**Cách sửa** (commit `16c794a`, Thiện): `GET /api/councils/{id}/scores` trả `can_finalize = false` khi còn sinh viên chưa đủ 3 đầu điểm nên giao diện không hiện nút; unit test kiểm cả hai trường hợp.

**Test lại** (13/12/2026, `main` `3131af6`, DB vừa reset):

| Kiểm tra | Kết quả |
|---|---|
| Chủ tịch mở Bảng điểm ATKGS01 khi Châu còn thiếu điểm (TC-S5-42) | Đạt: "Còn 1 sinh viên chưa đủ 3 đầu điểm", không có nút Chốt điểm |
| Đủ điểm thì có nút và chốt được (TC-S5-47) | Đạt: "Đã chốt điểm hội đồng ATKGS01", Châu 7.3 |
| Unit test `backend/tests` | Đạt: 25/25 |

![BUG-S5-03 sau khi sửa](../anh-chup/TC-S5-42.jpg)


---

<a id="bug-s5-04"></a>
## BUG-S5-04: Hội đồng mẫu ATKGS01 lẫn đồ án của 2 khoa, Chủ nhiệm khoa không mở khóa được điểm (lỗi nhỏ, dữ liệu mẫu)

**Lỗi:** sau khi Chủ tịch chốt điểm ATKGS01, Chủ nhiệm khoa KTMT (`vinh.lt`) mở **Bảng điểm** thì không có nút **Mở khóa điểm**. Gọi `POST /api/councils/1/unlock` trả 403 "Hội đồng không thuộc khoa bạn phụ trách". Không ai mở khóa được điểm hội đồng này, nên không làm được KB-S5-04 bước 1. Thẻ ATKGS01 cũng không có nhãn khoa (AIOT01 có nhãn KTMT).

**Các bước:**
1. Reset DB. Cô Lan gửi điểm bảo vệ cho Lê Minh Châu, thầy Đức gửi phiếu phản biện nháp, thầy Ngọc chốt điểm ATKGS01 (như KB-S5-03).
2. Đăng nhập `vinh.lt@demo.edu.vn` → **Hội đồng bảo vệ** → tab **Đã chốt điểm** → ATKGS01 → **Bảng điểm**.

**Ảnh:**

![BUG-S5-04](../anh-chup/BUG-S5-04.jpg)

**Theo backlog phải đạt:** S5.3, Q18, R1, R19: Chủ nhiệm khoa **của khoa hội đồng** mở khóa điểm. R4b: một hội đồng chỉ gồm đồ án của một khoa (khoa của chủ đề đề tài). `sprint5_backlog.md` dòng 169: "ATKGS01 và AIOT01 thuộc KTMT". KB-S5-04 bước 1: `vinh.lt` mở khóa điểm ATKGS01.

**Cách hệ thống xác định khoa của hội đồng:** hội đồng không lưu khoa riêng. Hàm `_council_faculty` (`backend/app/api/routes/defense.py`) lấy khoa từ chủ đề của các đồ án trong hội đồng, và trả `None` khi đồ án thuộc hơn một khoa. Mở khóa (`unlock_council`) cần đủ 3 điều kiện: người gọi là Chủ nhiệm khoa, hội đồng "Đã chốt điểm", và hội đồng thuộc khoa người đó. ATKGS01 đủ hai điều kiện đầu nhưng hỏng điều kiện thứ ba.

**Nguyên nhân gốc: dữ liệu mẫu tạo không khớp luật nghiệp vụ.** Các dòng trong `database/db/init/03-seed-demo.sql`:

| Dòng | Nội dung | Commit |
|---|---|---|
| 562 (sửa lại ở 668) | Tạo ATKGS01 ở trạng thái Đã chốt lịch; dòng 668 gán người chốt là Chủ nhiệm khoa KTMT (id 46, thầy Vinh). Chú thích dòng 559: "ATKGS01 (An toàn không gian số -> KTMT)" | `6a5d4aa` |
| 571 | Xếp đồ án 1 "Hệ thống quản lý và theo dõi đồ án tốt nghiệp" (đề tài id 2) vào ATKGS01 | Sprint 5 |
| 614–622 | Gán chủ đề cho đề tài; đề tài id 2 không có trong danh sách nên rơi vào `ELSE 8` (Công nghệ phần mềm, khoa **KHMT**) | `a609845` |

Ba đồ án còn lại của ATKGS01 có chủ đề An toàn không gian số (**KTMT**). Hội đồng lẫn 2 khoa, vi phạm R4b, nên không thuộc khoa nào. Hậu quả: không Chủ nhiệm khoa nào mở lại hoặc mở khóa điểm hội đồng này, không ai nhận thông báo `COUNCIL_PENDING` của nó, và thẻ hội đồng không có nhãn khoa.

**Lỗi lọt từ đâu:**
- Ở `a609845` chưa có khái niệm khoa: CNBM chốt được mọi hội đồng nên trộn chủ đề không sao. Đến `7d416d7`, `6a5d4aa` thì thêm 2 khoa, R4b và vai trò Chủ nhiệm khoa. Khi cập nhật dữ liệu mẫu, khoa của ATKGS01 được suy ra **theo tên hội đồng**, không đối chiếu chủ đề của từng đồ án.

**Nguyên nhân phụ: không có lớp nào kiểm tra dữ liệu mẫu.**
- Dữ liệu mẫu được MySQL nạp thẳng (`docker-compose.yml` gắn `database/db/init` vào `/docker-entrypoint-initdb.d`), không đi qua API.
- R4b chỉ được kiểm tra trong API tạo/sửa hội đồng; database không có ràng buộc hay trigger cho luật này.
- Unit test và integration test (IT-18) chỉ thử hội đồng tạo mới qua API, nên chặn đúng (TC-S5-28 cũng vậy). Không test nào kiểm tra hội đồng có sẵn trong dữ liệu mẫu.

**Backlog cũng tự mâu thuẫn:**
- Dòng 156 liệt kê ATKGS01 gồm đồ án "Quản lý đồ án" (chủ đề Công nghệ phần mềm, KHMT), trong khi dòng 169 ghi ATKGS01 thuộc KTMT.
- Dòng 262 mô tả `test_grading_finalize_and_unlock` là "… khóa, **CNBM** mở khóa", trong khi R1 và Q18 đã chuyển quyền này cho Chủ nhiệm khoa từ `7d416d7`.

**Đánh giá:** lỗi nhỏ do dữ liệu mẫu chưa tốt và database chưa có trigger, không phải lỗi logic mở khóa. Hội đồng tạo qua giao diện / API đều bị chặn lẫn khoa (TC-S5-28), nên chỉ ảnh hưởng hội đồng mẫu ATKGS01 khi demo KB-S5-04.

**Đề xuất sửa (nếu sửa):**
- Dữ liệu mẫu: thêm đề tài id 2 vào nhánh chủ đề An toàn không gian số (`WHEN id IN (18, 19, 28, 29, 30, 36, 2) THEN 2`), hoặc thay đồ án này trong ATKGS01 bằng một đồ án KTMT.
- Thêm trigger trong database chặn xếp đồ án khác khoa vào cùng hội đồng, hoặc unit test chạy trên dữ liệu mẫu: mọi hội đồng trong seed đều xác định được đúng một khoa (`faculty` khác `null`).
- Sửa backlog dòng 156 / 169 cho khớp nhau, và dòng 262 ("Chủ nhiệm khoa mở khóa").
- Nên có đường xử lý khi gặp hội đồng không xác định được khoa: giáo vụ / quản trị vẫn thao tác được, hoặc thẻ ghi rõ "chưa xác định khoa".

**Cách sửa** (commit `16c794a`, Thiện):
- Dữ liệu mẫu: đề tài id 2 chuyển sang chủ đề An toàn không gian số; đoạn gán chủ đề được đưa lên trước mục Hội đồng bảo vệ.
- Trigger `trg_defense_sessions_bi` / `bu`: đồ án chưa có chủ đề hoặc khác khoa với hội đồng thì chặn. Trigger chạy cả khi nạp dữ liệu mẫu, nên dữ liệu mẫu sai sẽ báo lỗi ngay khi `docker compose up`.
- Backlog: R4b ghi có trigger, ATKGS01 / AIOT01 ghi rõ khoa KTMT, mô tả test đổi thành "Chủ nhiệm khoa mở khóa".

**Test lại** (13/12/2026, `main` `3131af6`, DB vừa reset):

| Kiểm tra | Kết quả |
|---|---|
| Khoa các hội đồng mẫu (truy vấn MySQL) | Đạt: ATKGS01, AIOT01 đều chỉ có đồ án KTMT; thẻ ATKGS01 có nhãn KTMT |
| `vinh.lt` mở Bảng điểm ATKGS01 đã chốt điểm, bấm / gọi mở khóa (TC-S5-51) | Đạt: có nút Mở khóa điểm, API 200 |
| Sau khi mở khóa (KB-S5-04 bước 1) | Đạt: hội đồng về "Đã chốt lịch", SV Châu không còn thấy điểm, đồ án về "Đủ điều kiện bảo vệ" |
| Trigger: `INSERT` đồ án Blockchain (KHMT) vào AIOT01 (KTMT) bằng SQL | Đạt: lỗi 1644 "Một hội đồng chỉ gồm đồ án của một khoa" |
| Trigger: `UPDATE` lượt 1 của ATKGS01 sang đồ án KHMT bằng SQL | Đạt: bị chặn, cùng thông báo |
| Integration test `backend/integration_tests` | Đạt: 19/19 |

![BUG-S5-04 sau khi sửa](../anh-chup/TC-S5-51.jpg)

---

## Ghi nhận thêm (không tính là lỗi)

- **C9 chỉ chặn ở giao diện:** gọi thẳng `POST /api/topics` không có `theme_id` vẫn trả 201 (TC-S5-53). Schema ghi "Giao diện bắt buộc chọn" nên đây là thiết kế, nhưng đề tài tạo bằng API sẽ không xếp được vào hội đồng (bị chặn "chưa có chủ đề thuộc khoa nào"). Nên cân nhắc bắt buộc ở máy chủ.
- Thiết kế Sprint 5 khác kế hoạch ở PR #9: mỗi phiếu chỉ một điểm, điểm đồ án là trung bình cộng 3 đầu điểm (không dùng rubric có trọng số). ERD và sơ đồ lớp chưa cập nhật bảng `faculties`, `topic_themes`, cột `topics.theme_id`.
