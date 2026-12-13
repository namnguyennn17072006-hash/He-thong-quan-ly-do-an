# Checklist kiểm thử hồi quy

**Mục đích:** kiểm tra lại các chức năng chính sau khi tích hợp thay đổi, để phát hiện phần cũ bị ảnh hưởng trước khi nộp hoặc gộp vào `main`.

Hồi quy là một đợt chạy lại các test đã có; tài liệu này tập hợp thứ tự chạy và nơi ghi kết quả, không thay thế test case theo Sprint hoặc [kịch bản E2E liên phân hệ](kich-ban-e2e.md).

## 1. Thông tin lần chạy

Điền phần này cho mỗi lần hồi quy. Chỉ ghi **Đạt** sau khi thực hiện kiểm tra và xem kết quả thực tế.

| Trường | Giá trị |
|---|---|
| Nhánh |  |
| Commit được kiểm tra |  |
| Người chạy |  |
| Ngày chạy |  |
| Môi trường | Docker Compose, MySQL 8.4, trình duyệt:  |
| Ghi chú / thay đổi gần nhất |  |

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
| REG-01 | Stack hoạt động; trang đăng nhập và `/health` truy cập được. | Backend và MySQL sẵn sàng; health check thành công. | Đã chạy |  |
| REG-02 | Unit test backend (`backend/tests/`). | Tất cả test đạt; không có lỗi hoặc test bị bỏ qua chưa giải thích. | Đã chạy |  |

### 4.2 Integration test trên MySQL thật

Chạy khi stack local đang hoạt động. Bộ test kiểm tra API kết hợp MySQL, trigger, ràng buộc và các thao tác đồng thời.

```powershell
docker compose exec backend python -m unittest discover -s integration_tests -v
```

| Mã | Kiểm tra | Kết quả mong đợi | Trạng thái | Ghi chú / log |
|---|---|---|---|---|
| REG-03 | Integration test (`backend/integration_tests/`) trên MySQL 8.4. | Tất cả test đạt; trigger/ràng buộc và trường hợp đồng thời được kiểm tra. | Đã chạy |  |

### 4.3 Script giao diện theo Sprint

Các lệnh dưới đây chạy từ thư mục `tests/e2e`. Cần Python 3.11+, Microsoft Edge và các thư viện trong `requirements.txt`. Xem [hướng dẫn đầy đủ](../../tests/e2e/README.md) trước khi chạy; các script có yêu cầu reset dữ liệu riêng.

| Mã | Phạm vi | Lệnh (tại `tests/e2e`) | Trạng thái | Ảnh / ghi chú |
|---|---|---|---|---|
| REG-04 | Giao diện Sprint 2 | `python -X utf8 sprint-2/run_s2.py` | Đã chạy |  |
| REG-05 | Giao diện Sprint 3 | `python -X utf8 sprint-3/run_s3.py` | Đã chạy |  |
| REG-06 | Giao diện Sprint 4, TC-S4-01…45 | `python -X utf8 sprint-4/run_s4.py` | Đã chạy | Reset database riêng trước khi chạy. |
| REG-07 | Giao diện Sprint 4, TC-S4-46…58 | `python -X utf8 sprint-4/run_s4b.py` | Đã chạy | Reset database riêng; không chạy nối sau `run_s4.py`. |
| REG-08 | Giao diện Sprint 5 | `python -X utf8 sprint-5/run_s5.py` | Đã chạy | Reset database riêng trước khi chạy. |

Nếu phát hiện lỗi và đã sửa, chạy lại script kiểm tra tương ứng; ghi rõ mã lỗi, ảnh kiểm tra lại và commit sửa trong ghi chú.

### 4.4 Kịch bản E2E liên phân hệ

| Mã | Luồng cần xác nhận | Trạng thái | Người chạy | Ngày | Ảnh / ghi chú |
|---|---|---|---|---|---|
| E2E-01 | Đăng nhập, học kỳ/đợt, đề xuất/duyệt đề tài, gửi và xét nguyện vọng. | Đạt | Toàn | 13/12/2026 | Theo kết quả được ghi tại [kịch bản E2E](kich-ban-e2e.md). |
| E2E-02 | Lập tiến độ, giao task, nộp/sửa/duyệt báo cáo. | Đạt | Toàn | 13/12/2026 | Theo kết quả được ghi tại [kịch bản E2E](kich-ban-e2e.md). |
| E2E-03 | Mở slot, đặt/hủy lịch họp hướng dẫn. | Đạt | Toàn | 13/12/2026 | Theo kết quả được ghi tại [kịch bản E2E](kich-ban-e2e.md). |
| E2E-04 | Đủ điều kiện bảo vệ, lập/chốt hội đồng, chấm và xem điểm. | Đạt | Toàn | 13/12/2026 | Theo kết quả được ghi tại [kịch bản E2E](kich-ban-e2e.md). |

> Kết quả E2E ở bảng này được chép từ lần chạy do người chạy ghi nhận trong `kich-ban-e2e.md`. Các hàng REG-01…REG-08 vẫn cần được cập nhật theo lần hồi quy tổng hợp thực tế; không suy ra chúng đạt chỉ từ kết quả E2E.

## 5. Tổng hợp kết quả

Điền sau khi hoàn thành một lượt hồi quy. Nếu mục nào chưa chạy hoặc bị bỏ qua, ghi rõ lý do.

| Nhóm | Tổng mục | Đạt | Không đạt | Chưa chạy / bỏ qua |
|---|---:|---:|---:|---:|
| Stack và unit test | 2 |  |  |  |
| Integration test MySQL | 1 |  |  |  |
| Script giao diện theo Sprint | 5 |  |  |  |
| Kịch bản E2E liên phân hệ | 4 | 4 | 0 | 0 |

**Lỗi phát hiện / mã lỗi:**  
**Kết luận lượt hồi quy:** Chưa hoàn tất — chờ cập nhật REG-01…REG-08.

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
