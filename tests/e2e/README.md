# Kiểm thử giao diện (E2E)

Script Python dùng Playwright, mở trình duyệt Microsoft Edge và thao tác trên giao diện thật của hệ thống, chụp ảnh làm bằng chứng. Tài liệu kết quả nằm ở [`docs/test/`](../../docs/test/).

Unit test backend nằm riêng ở `backend/tests/`, không liên quan thư mục này.

## Cài đặt

Cần Python 3.11+, Microsoft Edge và Docker Desktop.

```powershell
cd tests/e2e
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Không cần `playwright install` vì script dùng Edge có sẵn trên máy (`channel="msedge"`).

## Kiểm tra riêng FIX-04 đến FIX-08

Chạy trong PowerShell tại `tests/e2e` sau khi kích hoạt môi trường Python. Cần Docker Compose từ 2.24.4 để dùng `!override` trong [compose.fix.yaml](compose.fix.yaml). Mỗi bài dùng một project Compose riêng, chỉ mở cổng web trên máy cục bộ. Không cần dừng ứng dụng ở cổng 8000.

| Bài | Cổng web | Script | Nội dung kiểm tra |
|---|---:|---|---|
| FIX-04 | 18004 | `sprint-5/check_fix04.py` | Chốt điểm hội đồng ATKGS01, mở khóa, sửa và chốt lại. Kiểm tra điểm và thông báo của sinh viên. |
| FIX-05 | 18005 | `sprint-2/check_fix05.py` | Chuyển giao chức vụ, hiển thị bộ môn và khoa, nhập tài khoản, đổi mật khẩu, duyệt và đăng ký đề tài. |
| FIX-06 | 18006 | `sprint-3/check_fix06.py` | Yêu cầu chủ đề hợp lệ khi tạo, duyệt và gửi lại đề tài. Kiểm tra đăng ký sau khi duyệt. |
| FIX-07 | 18307 | `sprint-2/check_fix07.py` | Hủy cảnh báo khi nhập nhầm ngày, lưu trữ học kỳ từ tab khác và kiểm tra biểu mẫu cũ bị từ chối với HTTP 409. |
| FIX-08 | 18008 | `sprint-5/check_fix08.py` | Nhập điểm, đối chiếu làm tròn trên trang Chủ tịch và sinh viên, sau đó mở khóa hội đồng. |

Các script thay đổi dữ liệu. FIX-05 và FIX-06 còn dùng `docker exec` để chỉnh mốc thời gian trong `fix05_mysql` và `fix06_mysql`. Giữ nguyên tên project và cổng tương ứng. Dành riêng các tên `fix04` đến `fix08` cho dữ liệu thử.

Đặt `$id` thành `04`, `05`, `06`, `07` hoặc `08` rồi chạy cả khối sau. Mỗi lần chạy cần một bộ dữ liệu mẫu mới. Kết quả in ra terminal. Lệnh `down -v` trong khối này xóa cả MySQL và tệp tải lên của **project thử đã chọn**.

```powershell
$id = '05'
$scripts = @{
    '04' = 'sprint-5/check_fix04.py'
    '05' = 'sprint-2/check_fix05.py'
    '06' = 'sprint-3/check_fix06.py'
    '07' = 'sprint-2/check_fix07.py'
    '08' = 'sprint-5/check_fix08.py'
}
if (-not $scripts.ContainsKey($id)) { throw 'Mã FIX không hợp lệ' }
$env:FIX_PORT = if ($id -eq '07') { '18307' } else { "180$id" }
$dc = @('compose', '-p', "fix$id", '-f', '../../docker-compose.yml', '-f', 'compose.fix.yaml')
docker @dc up -d --build --wait
if ($LASTEXITCODE) { throw 'Không khởi động được môi trường thử' }
try {
    python -X utf8 $scripts[$id]
    if ($LASTEXITCODE) { throw "FIX-$id thất bại" }
} finally {
    docker @dc down -v
}
```

## Chạy bộ kiểm thử theo Sprint

Các script bên dưới dùng `http://127.0.0.1:8000`. Chỉ chạy trên môi trường thử có thể xóa dữ liệu. **Lệnh sau xóa volume MySQL và tệp đã nộp của project mặc định.** Chạy từ thư mục gốc để nạp lại dữ liệu mẫu trước mỗi bài yêu cầu reset.

```powershell
docker compose down -v
docker compose up -d --build --wait
```

| Sprint | Lệnh (chạy trong `tests/e2e`) | Ghi chú |
|---|---|---|
| 2 | `python -X utf8 sprint-2/run_s2.py` | Tự reset DB. Chạy riêng vài case: `run_s2.py TC-S2-05 TC-S2-06`. Sau đó `to_jpg.py` (chép ảnh sang `docs/test/anh-chup`) và `gen_report.py` (sinh `ket-qua-kiem-thu.md`) |
| 2 | `python -X utf8 sprint-2/retest_bug01.py` | Test lại BUG-S2-01 |
| 3 | `python -X utf8 sprint-3/run_s3.py` | Tự reset DB |
| 4 | `python -X utf8 sprint-4/run_s4.py` | TC-S4-01 → 45 và KB-S4-01 → 05. Reset DB trước khi chạy |
| 4 | `python -X utf8 sprint-4/run_s4b.py` | TC-S4-46 → 58. **Reset DB riêng**, không chạy nối sau `run_s4.py` |
| 4 | `python -X utf8 sprint-4/retest_bug01.py` | Test lại BUG-S4-01 (số ngày còn lại) |
| 5 | `python -X utf8 sprint-5/run_s5.py` | TC-S5-01 → 62 (gồm KB-S5-01 → 05). Reset DB trước khi chạy. `h5.py` là hàm dùng chung (đăng nhập, chụp ảnh, gọi API) |

Kết quả ghi ra `results.json` (mỗi test case: kết quả thực tế, Đạt/Không đạt, tên ảnh) và ảnh trong `shots/` cạnh script. Hai thứ này không commit; ảnh dùng cho tài liệu được chọn rồi chép sang `docs/test/anh-chup/`.

## Lưu ý

- Mật khẩu các tài khoản demo là mật khẩu trong dữ liệu mẫu `database/db/init/03-seed-demo.sql`.
- Dữ liệu demo Sprint 4 tạo theo ngày giờ lúc khởi tạo DB. Không chạy vắt qua 0h, nếu không ngày sẽ lệch giữa dữ liệu và script.
- Script được viết theo giao diện tại thời điểm test từng sprint. Giao diện đổi ở sprint sau thì có thể phải chỉnh lại bộ chọn (selector) của sprint trước.
- Nếu một case báo Không đạt, xem ảnh trong `shots/` trước: có thể do script (chờ chưa đủ, chữ trên giao diện đổi) chứ không phải lỗi hệ thống.
