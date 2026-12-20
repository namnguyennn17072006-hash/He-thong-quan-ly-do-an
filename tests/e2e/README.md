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

## Chạy

FIX-08 dùng stack demo mới, tách biệt ở `http://127.0.0.1:18008`. Từ `tests/e2e`, chạy `python -X utf8 sprint-5/check_fix08.py`. Script nhập điểm, kiểm tra làm tròn trên bảng điểm của Chủ tịch và trang của sinh viên, rồi mở khóa hội đồng ATKGS01. Kết quả in ra terminal. Chỉ chạy trên dữ liệu thử vì script thay đổi phiếu điểm và trạng thái hội đồng.

Riêng FIX-07 dùng stack demo tạm ở `http://127.0.0.1:18307`. Từ `tests/e2e`, chạy `python -X utf8 sprint-2/check_fix07.py` để kiểm tra hai tab cùng sửa một học kỳ. Script tạo một học kỳ rồi lưu trữ kỳ đó, kiểm tra lỗi 409 và các nút chỉ đọc. Kết quả in ra terminal. Không cần reset database cho bài kiểm tra này.

Hệ thống phải chạy ở `http://127.0.0.1:8000`. Mọi script cần **DB vừa reset** vì dữ liệu bị thay đổi trong lúc test:

```powershell
docker compose down -v
docker compose up -d --build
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
