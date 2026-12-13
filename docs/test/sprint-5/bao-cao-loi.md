# Báo cáo lỗi Sprint 5

| Mã | Lỗi | Mức độ | Test case | Người phát hiện | Trạng thái |
|---|---|---|---|---|---|
| BUG-S5-01 | Hai hội đồng trùng phòng, trùng giờ cùng được lưu khi lưu đồng thời | Cao | IT-13 (integration) | Thiện | Đã sửa (`a609845`), IT-13 Đạt |
| BUG-S5-02 | CNBM bất kỳ chốt / mở lại / mở khóa điểm được mọi hội đồng | Cao | TC-S5-02, TC-S5-04, TC-S5-38, IT-18 | Thiện | Đã sửa (`7d416d7`, `6a5d4aa`), test lại Đạt |
| [BUG-S5-03](#bug-s5-03) | Bảng điểm vẫn hiện nút **Chốt điểm** khi còn sinh viên chưa đủ 3 đầu điểm | Thấp | TC-S5-42 | Hùng | Mới |
| [BUG-S5-04](#bug-s5-04) | Hội đồng mẫu ATKGS01 lẫn đồ án của 2 khoa nên không thuộc khoa nào: Chủ nhiệm khoa không mở khóa được điểm | Cao | TC-S5-51 | Hùng | Mới |

BUG-S5-01, BUG-S5-02 do Thiện tìm khi viết integration test (xem `docs/test/integration-test.md` ở PR #11). Hai lỗi phân quyền của sprint trước được sửa cùng đợt, test lại Đạt: BUG-S2-04 (TC-S5-59), BUG-S4-03 (TC-S5-60).

---

<a id="bug-s5-03"></a>
## BUG-S5-03: Bảng điểm vẫn hiện nút Chốt điểm khi còn sinh viên chưa đủ 3 đầu điểm

**Lỗi:** hộp thoại **Bảng điểm ATKGS01** của Chủ tịch ghi "Còn 1 sinh viên chưa đủ 3 đầu điểm. Chủ tịch chỉ chốt được khi tất cả đã đủ." nhưng vẫn có nút **Chốt điểm**. Bấm vào thì máy chủ chặn và báo lỗi "Còn 1 sinh viên chưa đủ 3 đầu điểm: Lê Minh Châu". Backlog (KB-S5-03 bước 2) ghi rõ: "không có nút Chốt điểm".

**Các bước:**
1. Reset DB. Đăng nhập `ngoc.tn@demo.edu.vn`, chọn vai trò **Giảng viên**.
2. Mở **Chấm điểm** → khối "Bạn là Chủ tịch hội đồng" → **Bảng điểm ATKGS01**.

**Ảnh:**

![BUG-S5-03](../anh-chup/TC-S5-42.jpg)

**Nguyên nhân:** `frontend/js/defense-ui.js` (hàm `openScores`, khoảng dòng 95) thêm nút khi `data.council.can_finalize` là true. Backend tính `can_finalize` chỉ theo "là Chủ tịch và hội đồng đã chốt lịch", không xét còn thiếu điểm hay không.

**Đề xuất sửa:** chỉ thêm nút khi `can_finalize && missing === 0` (hoặc backend trả `can_finalize = false` khi còn thiếu). Không ảnh hưởng dữ liệu vì máy chủ đã chặn (TC-S5-43).

---

<a id="bug-s5-04"></a>
## BUG-S5-04: Hội đồng mẫu ATKGS01 lẫn đồ án của 2 khoa, Chủ nhiệm khoa không mở khóa được điểm

**Lỗi:** sau khi Chủ tịch chốt điểm ATKGS01, Chủ nhiệm khoa KTMT (`vinh.lt`) mở **Bảng điểm** thì không có nút **Mở khóa điểm**. Gọi `POST /api/councils/1/unlock` trả 403 "Hội đồng không thuộc khoa bạn phụ trách". Không ai mở khóa được điểm hội đồng này, nên không làm được KB-S5-04 bước 1. Thẻ ATKGS01 cũng không có nhãn khoa (AIOT01 có nhãn KTMT).

**Các bước:**
1. Reset DB. Cô Lan gửi điểm bảo vệ cho Lê Minh Châu, thầy Đức gửi phiếu phản biện nháp, thầy Ngọc chốt điểm ATKGS01 (như KB-S5-03).
2. Đăng nhập `vinh.lt@demo.edu.vn` → **Hội đồng bảo vệ** → tab **Đã chốt điểm** → ATKGS01 → **Bảng điểm**.

**Ảnh:**

![BUG-S5-04](../anh-chup/TC-S5-51.jpg)

**Nguyên nhân:** khoa của hội đồng được suy ra từ chủ đề các đồ án (`_council_faculty` trong `backend/app/api/routes/defense.py`). Hàm trả `None` khi đồ án thuộc hơn một khoa. Trong `database/db/init/03-seed-demo.sql` (đoạn `UPDATE topics SET theme_id = CASE ...`, khoảng dòng 614), đề tài id 2 "Hệ thống quản lý và theo dõi đồ án tốt nghiệp" rơi vào `ELSE 8` (Công nghệ phần mềm, khoa KHMT). Ba đồ án còn lại của ATKGS01 là chủ đề An toàn không gian số (KTMT). Dữ liệu mẫu vi phạm R4b nên hội đồng không thuộc khoa nào: không Chủ nhiệm khoa nào mở lại, mở khóa điểm hay nhận thông báo `COUNCIL_PENDING` của hội đồng này.

**Đề xuất sửa:**
- Dữ liệu mẫu: gán đề tài id 2 vào một chủ đề KTMT (vd An toàn không gian số), hoặc thay đồ án này trong ATKGS01 bằng một đồ án KTMT.
- Nên thêm kiểm tra: hội đồng cũ không xác định được khoa thì giáo vụ / quản trị vẫn có đường xử lý, hoặc ghi rõ trên thẻ là "chưa xác định khoa".

---

## Ghi nhận thêm (không tính là lỗi)

- **C9 chỉ chặn ở giao diện:** gọi thẳng `POST /api/topics` không có `theme_id` vẫn trả 201 (TC-S5-53). Schema ghi "Giao diện bắt buộc chọn" nên đây là thiết kế, nhưng đề tài tạo bằng API sẽ không xếp được vào hội đồng (bị chặn "chưa có chủ đề thuộc khoa nào"). Nên cân nhắc bắt buộc ở máy chủ.
- Thiết kế Sprint 5 khác kế hoạch ở PR #9: mỗi phiếu chỉ một điểm, điểm đồ án là trung bình cộng 3 đầu điểm (không dùng rubric có trọng số). ERD và sơ đồ lớp chưa cập nhật bảng `faculties`, `topic_themes`, cột `topics.theme_id`.
