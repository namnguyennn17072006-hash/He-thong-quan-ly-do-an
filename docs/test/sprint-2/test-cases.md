# Test case Sprint 2

**Phạm vi:** đăng nhập, phân quyền, đổi mật khẩu, tài khoản, nhập danh sách, học kỳ, học kỳ cũ, thông báo.
**Nhánh:** `feature/backend` · **Người test:** Hùng · **Ngày test:** 09/12/2026, test lại 10/12/2026
**Kết quả chi tiết và ảnh:** [ket-qua-kiem-thu.md](ket-qua-kiem-thu.md) · **Lỗi:** [bao-cao-loi.md](../bao-cao-loi.md)

**Cách chạy:** `docker compose down -v` rồi `docker compose up -d --build`, mở http://127.0.0.1:8000/login.html.
Mật khẩu chung: `Password@123`.

| Tài khoản | Vai trò | Ghi chú |
|---|---|---|
| `admin@demo.edu.vn` | Quản trị | |
| `ha.nguyen@demo.edu.vn` | Giáo vụ | |
| `an.tran@demo.edu.vn` | Giảng viên + CNBM | Có 2 vai trò |
| `binh.le@demo.edu.vn` | Giảng viên | |
| `sv01` … `sv04@sis.demo.edu.vn` | Sinh viên | |
| `sv07@sis.demo.edu.vn` | Sinh viên | Phải đổi mật khẩu lần đầu |
| `sv08@sis.demo.edu.vn` | Sinh viên | Bị khoá sẵn, chỉ trong 15 phút đầu sau khi chạy |

**Tổng kết:** 43/43 test case Đạt · 5/5 kịch bản Đạt (TC-S2-32 và KB-S2-05 Đạt sau khi sửa BUG-S2-01).

---

## 1. Đăng nhập

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S2-01 | Đăng nhập đúng | — | Nhập email, mật khẩu, bấm Đăng nhập | `sv01` | Vào Tổng quan, menu của Sinh viên | Đạt |
| TC-S2-02 | Menu Admin | — | Đăng nhập Admin | `admin` | Menu có Tài khoản, Nhập danh sách, Học kỳ | Đạt |
| TC-S2-03 | Sai mật khẩu | — | Nhập sai mật khẩu | `sv01` / `SaiMatKhau1` | Báo "Email hoặc mật khẩu không đúng" | Đạt |
| TC-S2-04 | Email không tồn tại | — | Nhập email chưa có | `khongton@demo.edu.vn` | Báo giống TC-03 (không lộ email có tồn tại) | Đạt |
| TC-S2-05 | Bỏ trống, sai định dạng | — | Bấm Đăng nhập khi trống; nhập email `abc` | — | Báo "Nhập email", "Email chưa đúng định dạng" | Đạt |
| TC-S2-06 | Khoá sau 3 lần sai | — | Sai 3 lần, lần 4 nhập đúng | `sv03` | Lần 3 bị khoá 15 phút, lần 4 vẫn bị chặn | Đạt |
| TC-S2-07 | Tài khoản đang bị khoá | 15 phút đầu | Đăng nhập | `sv08` | Báo đang bị khoá | Đạt |
| TC-S2-08 | Tài khoản bị vô hiệu hoá | Admin đã vô hiệu hoá `sv04` | Đăng nhập | `sv04` | Báo đã bị vô hiệu hoá | Đạt |
| TC-S2-09 | Đổi mật khẩu lần đầu | — | Đăng nhập | `sv07` | Chuyển thẳng tới trang Đổi mật khẩu | Đạt |
| TC-S2-10 | Đăng xuất | Đang đăng nhập | Đăng xuất; mở lại `dashboard.html` | — | Về trang đăng nhập, không vào lại được | Đạt |
| TC-S2-11 | Phiên không hợp lệ | Đang đăng nhập | Sửa `gpm_token` thành `abc` (F12), tải lại | — | Bị đăng xuất | Đạt |

## 2. Phân quyền

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S2-12 | Chặn trang | Đăng nhập `sv01` | Mở `users.html`, `semesters.html` | — | Báo "Bạn không có quyền xem trang này" | Đạt |
| TC-S2-13 | Chặn API | — | Gọi `GET /api/users`: không token, `sv01`, `admin` | — | Lần lượt 401, 403, 200 | Đạt |
| TC-S2-14 | Đổi vai trò | — | Đăng nhập, đổi vai trò ở thanh trên | `an.tran` | Đổi được, menu đổi theo | Đạt |

## 3. Hồ sơ, đổi mật khẩu

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S2-15 | Xem hồ sơ | Đăng nhập `sv01` | Mở Hồ sơ cá nhân | — | Đúng tên, email, vai trò | Đạt |
| TC-S2-16 | Đổi mật khẩu | Đăng nhập `sv02` | Đổi mật khẩu; đăng nhập bằng mật khẩu cũ, rồi mới | mới `MatKhauMoi1` | Mật khẩu cũ bị từ chối, mới vào được | Đạt |
| TC-S2-17 | Sai mật khẩu cũ | Đăng nhập `sv01` | Nhập sai mật khẩu hiện tại | `SaiCu1234` | Báo "Mật khẩu hiện tại không đúng" | Đạt |
| TC-S2-18 | Mật khẩu mới không hợp lệ | Đăng nhập `sv01` | Nhập mật khẩu yếu / trùng cũ / nhập lại sai | `abcdefgh`, `abc12` | Báo chưa đạt yêu cầu, không lưu | Đạt |

## 4. Quản lý tài khoản (Admin)

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S2-19 | Tạo tài khoản | — | Thêm tài khoản, điền đủ, Lưu | `kiemthu01@sis.demo.edu.vn` | Tạo được, hiện trong danh sách | Đạt |
| TC-S2-20 | Trùng email | — | Thêm tài khoản email đã có | `sv01@sis.demo.edu.vn` | Báo email đã được dùng | Đạt |
| TC-S2-21 | Trùng mã số | — | Thêm tài khoản mã đã có | `20226001` | Báo mã số đã được dùng | Đạt |
| TC-S2-22 | Nhập sai | — | Bỏ trống tên, email gmail, không chọn vai trò | `kiemthu@gmail.com` | Báo lỗi ở từng ô | Đạt |
| TC-S2-23 | Sửa, đặt lại mật khẩu | Có `kiemthu01` | Đổi tên, đặt lại mật khẩu; đăng nhập | `DatLai2026` | Lưu được, đăng nhập được | Đạt |
| TC-S2-24 | Vô hiệu hoá, kích hoạt | — | Vô hiệu hoá rồi kích hoạt lại `sv04` | — | Trạng thái đổi đúng, đăng nhập lại được | Đạt |
| TC-S2-25 | Mở khoá | `sv03` đang bị khoá | Bấm Mở khoá, đăng nhập | — | Đăng nhập được ngay | Đạt |
| TC-S2-26 | Tự vô hiệu hoá | Đăng nhập `admin` | Mở menu dòng của chính mình | — | Không có nút Vô hiệu hoá | Đạt |
| TC-S2-27 | Tìm, lọc | — | Tìm `sv0`; lọc Giảng viên | — | Chỉ hiện dòng phù hợp | Đạt |

## 5. Nhập danh sách

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S2-28 | File hợp lệ | — | Chọn file CSV, bấm Nhập | 3 dòng hợp lệ | Tạo 3 tài khoản | Đạt |
| TC-S2-29 | File có dòng lỗi | — | Chọn file, Nhập, tải danh sách lỗi | 7 dòng, 5 lỗi | Báo đúng dòng lỗi, chỉ nhập dòng đúng | Đạt |
| TC-S2-30 | Sai định dạng | — | Chọn file `.txt`; file thiếu cột | — | Báo sai loại file / thiếu cột | Đạt |
| TC-S2-31 | File Excel | Có mạng | Chọn file `.xlsx`, Nhập | 1 dòng | Tạo 1 tài khoản | Đạt |
| TC-S2-32 | Đăng nhập tài khoản vừa nhập | Đã làm TC-28 | Tìm mật khẩu ban đầu, đăng nhập | `nhap01` | Có mật khẩu ban đầu, đăng nhập được | Đạt (test lại 10/12, [BUG-S2-01](../bao-cao-loi.md#bug-s2-01) đã sửa) |

## 6. Học kỳ và đợt đồ án (Giáo vụ)

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S2-33 | Tạo học kỳ | Đăng nhập `ha.nguyen` | Tạo học kỳ | `20262`, 01/02–15/06/2027 | Tạo được | Đạt |
| TC-S2-34 | Trùng mã, ngày ngược | — | Tạo học kỳ mã trùng; ngày ngược | `20261` | Báo lỗi, không lưu | Đạt |
| TC-S2-35 | Một học kỳ hiện tại | Có `20262` | Đặt `20262` làm hiện tại | — | `20261` mất nhãn Hiện tại | Đạt |
| TC-S2-36 | Tạo đợt 4 mốc | Có `20262` | Thêm đợt, nhập 4 mốc | Đề xuất → Đăng ký → Báo cáo → Bảo vệ | Lưu đủ 4 mốc | Đạt |
| TC-S2-37 | Thiếu mốc | — | Bỏ trống mốc Đăng ký | — | Báo lỗi, không lưu | Đạt |
| TC-S2-38 | Mốc chồng nhau | — | Đăng ký bắt đầu trước khi Đề xuất kết thúc | — | Báo lỗi thứ tự mốc | Đạt |
| TC-S2-39 | Mốc ngoài học kỳ | — | Đặt mốc sau ngày kết thúc học kỳ | 20/06/2027 | Báo lỗi, không lưu | Đạt |
| TC-S2-40 | Sai vai trò | Đăng nhập `binh.le` | Xem menu; gọi API tạo học kỳ | — | Không có menu; API 403 | Đạt |

## 7. Học kỳ cũ, thông báo

| Mã | Chức năng | Điều kiện trước | Các bước | Dữ liệu nhập | Kết quả mong đợi | Đạt/Không đạt |
|---|---|---|---|---|---|---|
| TC-S2-41 | Xem học kỳ cũ | — | Mở Học kỳ cũ, chọn 2025.2 | `binh.le` | Hiện đề tài, đồ án kỳ cũ | Đạt |
| TC-S2-42 | Ẩn điểm với SV | — | Gọi API archive bằng GV, rồi SV | — | GV thấy điểm, SV không | Đạt |
| TC-S2-43 | Thông báo | Đăng nhập `sv01` | Xem khối Thông báo ở Tổng quan | — | Hiện thông báo của mình | Đạt |

---

## 8. Kịch bản đầu cuối

| Mã | Kịch bản | Các bước | Kết quả |
|---|---|---|---|
| KB-S2-01 | Tài khoản mới | Admin tạo → đăng nhập → bị bắt đổi mật khẩu → đăng nhập bằng mật khẩu mới | Đạt |
| KB-S2-02 | Khoá và mở khoá | Sai 3 lần → bị khoá → Admin mở khoá → đăng nhập được | Đạt |
| KB-S2-03 | Vô hiệu hoá | Admin vô hiệu hoá → người dùng bị đăng xuất, không vào lại được → kích hoạt lại → vào được | Đạt |
| KB-S2-04 | Mở học kỳ mới | Giáo vụ tạo học kỳ, đặt hiện tại, tạo đợt 4 mốc → sinh viên thấy học kỳ mới | Đạt |
| KB-S2-05 | Nhập danh sách | Admin nhập file → tài khoản được tạo → người dùng đăng nhập | Đạt (test lại 10/12, [BUG-S2-01](../bao-cao-loi.md#bug-s2-01) đã sửa) |
