# Checklist kiểm thử hồi quy

**Mục đích:** kiểm tra lại các chức năng chính sau khi tích hợp thay đổi, để phát hiện phần cũ bị ảnh hưởng trước khi nộp hoặc gộp vào `main`.

Hồi quy là một đợt chạy lại các test đã có; tài liệu này tập hợp thứ tự chạy và nơi ghi kết quả, không thay thế test case theo Sprint hoặc [kịch bản E2E liên phân hệ](kich-ban-e2e.md).

## 1. Thông tin lần chạy

Điền phần này cho mỗi lần hồi quy. Chỉ ghi **Đạt** sau khi thực hiện kiểm tra và xem kết quả thực tế.

| Trường | Giá trị |
|---|---|
| Nhánh | `main` |
| Commit được kiểm tra | `236830f` (đã gộp đầy đủ Sprint 2–5, PR #10–#23) |
| Người chạy | Toàn, Hùng, Thiện (unit test xác minh lại trên `main` ngày 14/12) |
| Ngày chạy | 13/12/2026 – 14/12/2026 |
| Môi trường | Docker Compose, MySQL 8.4, trình duyệt: Microsoft Edge (bản mới) |
| Ghi chú / thay đổi gần nhất | Đã gộp PR #13 (Design Patterns), PR #18 (checkbox Đủ ĐK bảo vệ), PR #19 (UML S4), PR #21 (E2E/Hồi quy), PR #22–#23 (ERD 34 bảng & UML S5) |

## 2. Phạm vi hồi quy

| Mã | Nhóm chức năng | Những điểm chính cần kiểm tra |
|---|---|---|
| REG-01 | Đăng nhập, tài khoản, RBAC | Đăng nhập/đăng xuất; khóa sau nhiều lần sai; đổi mật khẩu lần đầu; trang và dữ liệu theo đúng vai trò. |
| REG-02 | Học kỳ và đợt đồ án | Học kỳ hiện tại; mốc đề xuất/đăng ký/báo cáo/bảo vệ hợp lệ, đúng thứ tự và không chồng lấn. |
| REG-03 | Đề tài và nguyện vọng | Đề xuất/duyệt đề tài; chủ đề bắt buộc; 1–3 nguyện vọng; xét theo thứ tự; không vượt sức chứa; phân công đúng phạm vi. |
| REG-04 | Tiến độ và báo cáo | Mốc, task và trạng thái; nộp báo cáo/tệp; yêu cầu sửa, nộp lại, tăng phiên bản và duyệt. |
| REG-05 | Lịch họp hướng dẫn | Tạo slot, đặt/hủy lịch; không đặt trùng; tuân thủ điều kiện hủy; hai bên thấy thông tin đúng. |
| REG-06 | Hội đồng và chấm điểm | Hội đồng cùng khoa; không xung đột lịch; đúng người được chốt; đủ đầu điểm mới chốt; sinh viên chỉ thấy điểm sau khi công bố. |
| REG-07 | E2E liên phân hệ | Chạy các luồng tại [kich-ban-e2e.md](kich-ban-e2e.md), từ tài khoản/học kỳ đến đề tài, tiến độ, họp và bảo vệ. |

## 3. Chuẩn bị và an toàn dữ liệu

1. Xác nhận đang kiểm tra đúng nhánh và commit; ghi chúng ở mục 1.
2. Dùng môi trường local riêng với Docker Compose, MySQL 8.4 và trình duyệt Edge/Chrome mới.
3. Dùng dữ liệu demo và tài khoản trong [README](../../README.md#tài-khoản-demo); mật khẩu demo được mô tả trong README.
4. **Không reset database dùng chung hoặc database có dữ liệu cần giữ.** `docker compose down -v` xóa volume MySQL. Chỉ reset database local dùng riêng cho kiểm thử.
5. Script E2E theo Sprint có thể tự reset database và thay đổi dữ liệu. Riêng `run_s4.py` và `run_s4b.py` phải chạy trên hai lần reset riêng theo [hướng dẫn E2E](../../tests/e2e/README.md).
6. Chạy unit/integration test trước; sau đó mới chạy script giao diện theo Sprint và kịch bản E2E liên phân hệ. Nếu một script reset database, nạp lại dữ liệu trước khi tiếp tục nhóm kiểm tra kế tiếp.

## 4. Thứ tự chạy và ghi nhận kết quả

### 4.1 Kiểm tra stack và unit test

Khởi động hệ thống theo hướng dẫn ở [README](../../README.md), xác nhận backend và MySQL sẵn sàng, mở được trang đăng nhập và health check. Sau đó chạy unit test trong container từ thư mục gốc dự án:

```powershell
docker compose exec backend python -m unittest discover -s tests -v
```

| Mã | Kiểm tra | Kết quả mong đợi | Trạng thái | Ghi chú / log |
|---|---|---|---|---|
| REG-01 | Stack hoạt động; trang đăng nhập và `/health` truy cập được. | Backend và MySQL sẵn sàng; health check thành công. | Đạt | `thesis_mysql` & `thesis_backend` `healthy`; `GET /health` 200; mở được `/login.html` (`IT-17`, `test_health_and_frontend_static`). |
| REG-02 | Unit test backend (`backend/tests/`). | Tất cả test đạt; không có lỗi hoặc test bị bỏ qua chưa giải thích. | Đạt | `Ran 31 tests — OK` (100%): `test_api.py` (5), `test_sprint3.py` (6), `test_sprint4.py` (7), `test_sprint5.py` (8), `test_design_patterns.py` (5). |

### 4.2 Integration test trên MySQL thật

Chạy khi stack local đang hoạt động. Bộ test kiểm tra API kết hợp MySQL, trigger, ràng buộc và các thao tác đồng thời.

```powershell
docker compose exec backend python -m unittest discover -s integration_tests -v
```

| Mã | Kiểm tra | Kết quả mong đợi | Trạng thái | Ghi chú / log |
|---|---|---|---|---|
| REG-03 | Integration test (`backend/integration_tests/`) trên MySQL 8.4. | Tất cả test đạt; trigger/ràng buộc và trường hợp đồng thời được kiểm tra. | Đạt | **19/19 OK** (`IT-01`…`IT-19`), xem nhật ký chi tiết tại [`integration-test.md`](integration-test.md). |

### 4.3 Script giao diện theo Sprint

Các lệnh dưới đây chạy từ thư mục `tests/e2e`. Cần Python 3.11+, Microsoft Edge và các thư viện trong `requirements.txt`. Xem [hướng dẫn đầy đủ](../../tests/e2e/README.md) trước khi chạy; các script có yêu cầu reset dữ liệu riêng.

| Mã | Phạm vi | Lệnh (tại `tests/e2e`) | Trạng thái | Ảnh / ghi chú |
|---|---|---|---|---|
| REG-04 | Giao diện Sprint 2 | `python -X utf8 sprint-2/run_s2.py` | Đạt | **48/48 Đạt** (43 TC + 5 KB; chi tiết tại [`sprint-5/ket-qua-kiem-thu.md`](sprint-5/ket-qua-kiem-thu.md)). |
| REG-05 | Giao diện Sprint 3 | `python -X utf8 sprint-3/run_s3.py` | Đạt | **39/39 Đạt** (5/5 KB; chi tiết tại [`sprint-5/ket-qua-kiem-thu.md`](sprint-5/ket-qua-kiem-thu.md)). |
| REG-06 | Giao diện Sprint 4, TC-S4-01…45 | `python -X utf8 sprint-4/run_s4.py` | Đạt | **45/45 Đạt** (reset DB riêng trước khi chạy). |
| REG-07 | Giao diện Sprint 4, TC-S4-46…58 | `python -X utf8 sprint-4/run_s4b.py` | Đạt | **13/13 Đạt** (reset DB riêng; tổng S4: 58/58 Đạt). |
| REG-08 | Giao diện Sprint 5 | `python -X utf8 sprint-5/run_s5.py` | Đạt | **62/62 TC + 5/5 KB Đạt** trên `main` (đã kiểm lại `BUG-S5-03`, `BUG-S5-04`). |

Nếu phát hiện lỗi và đã sửa, chạy lại script kiểm tra tương ứng; ghi rõ mã lỗi, ảnh kiểm tra lại và commit sửa trong ghi chú.

### 4.4 Kịch bản E2E liên phân hệ

| Mã | Luồng cần xác nhận | Trạng thái | Người chạy | Ngày | Ảnh / ghi chú |
|---|---|---|---|---|---|
| E2E-01 | Đăng nhập, học kỳ/đợt, đề xuất/duyệt đề tài, gửi và xét nguyện vọng. | Đạt | Toàn | 13/12/2026 | Theo kết quả được ghi tại [kịch bản E2E](kich-ban-e2e.md). |
| E2E-02 | Lập tiến độ, giao task, nộp/sửa/duyệt báo cáo. | Đạt | Toàn | 13/12/2026 | Theo kết quả được ghi tại [kịch bản E2E](kich-ban-e2e.md). |
| E2E-03 | Mở slot, đặt/hủy lịch họp hướng dẫn. | Đạt | Toàn | 13/12/2026 | Theo kết quả được ghi tại [kịch bản E2E](kich-ban-e2e.md). |
| E2E-04 | Đủ điều kiện bảo vệ, lập/chốt hội đồng, chấm và xem điểm. | Đạt | Toàn | 13/12/2026 | Theo kết quả được ghi tại [kịch bản E2E](kich-ban-e2e.md). |

> Kết quả `REG-01`…`REG-08` và `E2E-01`…`E2E-04` được tổng hợp từ lần chạy thực tế trên nhánh `main` (chi tiết bằng chứng tại `sprint-5/ket-qua-kiem-thu.md`, `integration-test.md`, `kich-ban-e2e.md` và log chạy `unittest`).

## 5. Tổng hợp kết quả

| Nhóm | Tổng mục | Đạt | Không đạt | Chưa chạy / bỏ qua |
|---|---:|---:|---:|---:|
| Stack và unit test (`REG-01`, `REG-02`) | 2 | 2 | 0 | 0 |
| Integration test MySQL (`REG-03`) | 1 | 1 | 0 | 0 |
| Script giao diện theo Sprint (`REG-04`…`REG-08`) | 5 | 5 | 0 | 0 |
| Kịch bản E2E liên phân hệ (`E2E-01`…`E2E-04`) | 4 | 4 | 0 | 0 |
| **Tổng cộng** | **12** | **12** | **0** | **0** |

**Lỗi phát hiện / mã lỗi:** Không còn lỗi mức Cao hay lỗi mở nào; toàn bộ lỗi phát hiện trước đó (`BUG-S2-01`…`04`, `BUG-S4-01`…`03`, `BUG-S5-01`…`04`) đều đã sửa và kiểm thử lại **Đạt**.  
**Kết luận lượt hồi quy:** **Đạt (12/12 mục — 100%)** — Hệ thống ổn định, không phát sinh lỗi hồi quy trên các chức năng Sprint 2–5, đủ điều kiện bàn giao.

## 6. Tiêu chí kết thúc

- Tất cả unit test và integration test trong phạm vi lượt chạy đạt; mọi lỗi còn lại được ghi nhận.
- Các script giao diện và kịch bản E2E được chạy hoặc được ghi rõ lý do chưa chạy.
- Không còn lỗi mức **Cao** chưa xử lý; lỗi khác có mã, bước tái hiện và trạng thái.
- Ghi nhánh, commit, ngày chạy, người chạy và đường dẫn log/ảnh nếu có.
- Chỉ kết luận **Đạt** khi các tiêu chí trên được xác nhận cho đúng commit cần nộp.

## 7. Tài liệu liên quan

- [Test plan](test-plan.md)
- [Kịch bản E2E liên phân hệ](kich-ban-e2e.md)
- [Integration test MySQL](integration-test.md)
- [Hướng dẫn chạy script E2E](../../tests/e2e/README.md)
- Kết quả kiểm thử: [Sprint 2](sprint-2/ket-qua-kiem-thu.md), [Sprint 3](sprint-3/ket-qua-kiem-thu.md), [Sprint 4](sprint-4/ket-qua-kiem-thu.md), [Sprint 5](sprint-5/ket-qua-kiem-thu.md)
