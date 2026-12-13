# Kịch bản kiểm thử đầu cuối (E2E)

**Phạm vi:** các luồng liên phân hệ từ Sprint 2 đến Sprint 5.  
**Mục đích:** kiểm tra một quy trình hoàn chỉnh qua nhiều màn hình, vai trò và dữ liệu; bảo đảm kết quả ở bước trước được dùng đúng ở bước sau.

Tài liệu này bổ sung kịch bản E2E tổng thể. Test case giao diện theo từng Sprint vẫn nằm trong thư mục [`sprint-2`](sprint-2/), [`sprint-3`](sprint-3/), [`sprint-4`](sprint-4/) và [`sprint-5`](sprint-5/). Script E2E giao diện theo Sprint nằm trong [`tests/e2e/`](../../tests/e2e/README.md).

## 1. Quy ước chạy

- Chạy trên môi trường local dùng Docker Compose và MySQL 8.4; không chạy trên dữ liệu thật hoặc môi trường dùng chung.
- Tài khoản demo dùng mật khẩu `Password@123`; danh sách và vai trò được mô tả trong [README](../../README.md#tài-khoản-demo).
- Khi chuyển vai trò trong bảng bước, đăng xuất rồi đăng nhập bằng tài khoản của vai trò đó; nếu tài khoản có nhiều vai trò thì chọn đúng vai trò làm việc trước khi tiếp tục.
- Dùng một học kỳ/đợt đồ án demo hiện có. Điều chỉnh các mốc nghiệp vụ để phù hợp ngày chạy và bảo đảm các mốc không chồng lấn. Không tạo thêm học kỳ hiện tại nếu đã có học kỳ hiện tại.
- Chỉ reset database bằng lệnh trong [test plan](test-plan.md) trên database local có thể xóa được. Lệnh reset xóa dữ liệu trong volume MySQL.
- Mỗi kịch bản có thể chạy riêng sau khi chuẩn bị đủ dữ liệu nêu ở phần điều kiện trước. Nếu chạy liên tiếp, có thể dùng nhóm đồ án tạo ở `E2E-01` cho `E2E-02`, `E2E-03` và `E2E-04`.
- Ghi kết quả thực tế, người chạy, ngày chạy và ảnh/log sau khi thực hiện. Trạng thái để **Chưa chạy** cho tới khi có bằng chứng chạy thật.

## 2. Tóm tắt kịch bản

| Mã | Luồng | Phân hệ / Sprint | Vai trò chính |
|---|---|---|---|
| E2E-01 | Đăng nhập, chuẩn bị đợt, đề xuất/duyệt đề tài và đăng ký nguyện vọng | Tài khoản, học kỳ (S2); đề tài, đăng ký (S3) | Giáo vụ, giảng viên, CNBM, sinh viên |
| E2E-02 | Theo dõi tiến độ, giao task và nộp/duyệt báo cáo | Tiến độ, báo cáo, thông báo (S4) | Giảng viên hướng dẫn, sinh viên |
| E2E-03 | Mở slot và đặt lịch họp hướng dẫn | Lịch họp, thông báo (S4) | Giảng viên hướng dẫn, sinh viên |
| E2E-04 | Lập hội đồng, chốt lịch, chấm và công bố điểm | Hội đồng, lịch bảo vệ, chấm điểm (S5) | Giáo vụ, Chủ nhiệm khoa, giảng viên, sinh viên |

## 3. E2E-01 — Từ đăng nhập đến được nhận vào đề tài

**Mục tiêu:** kiểm tra người dùng đăng nhập đúng vai trò, đợt đồ án có mốc phù hợp, đề tài đi qua duyệt và sinh viên được nhận theo nguyện vọng.

**Căn cứ:** [test case Sprint 2](sprint-2/test-cases.md) (đăng nhập, phân quyền, học kỳ/đợt); [test case Sprint 3](sprint-3/test-cases.md) (đề xuất/duyệt đề tài, nguyện vọng, xét duyệt).

**Điều kiện trước:**

- Stack local đang chạy và database có dữ liệu demo.
- Có học kỳ/đợt hiện tại; có tài khoản giáo vụ, giảng viên, CNBM cùng bộ môn và sinh viên.
- Chọn một sinh viên chưa có đồ án, một giảng viên có thể đề xuất đề tài và một đề tài/chủ đề còn chỗ.
- Điều chỉnh mốc đề xuất và đăng ký để có thể lần lượt thực hiện các bước; mốc phải hợp lệ và không chồng lấn.

| Bước | Vai trò | Thao tác | Kết quả mong đợi |
|---:|---|---|---|
| 1 | Sinh viên | Đăng nhập bằng tài khoản demo. | Đăng nhập thành công; hệ thống hiển thị đúng vai trò và menu sinh viên. |
| 2 | Giáo vụ | Mở Học kỳ & đợt đồ án, xác nhận đợt hiện tại và đặt mốc đề xuất/đăng ký phù hợp ngày chạy. | Mốc được lưu; không cho lưu ngày sai hoặc mốc chồng lấn. |
| 3 | Giảng viên | Đăng nhập, đề xuất đề tài cho đúng đợt và chọn chủ đề. | Đề tài được tạo ở trạng thái chờ duyệt. |
| 4 | CNBM | Đăng nhập đúng bộ môn, mở danh sách chờ duyệt và duyệt đề tài. | Đề tài chuyển sang đã duyệt; lịch sử duyệt được ghi nhận; người liên quan nhận thông báo nếu quy tắc áp dụng. |
| 5 | Sinh viên | Mở danh sách đề tài, chọn từ 1 đến 3 nguyện vọng khác nhau và gửi. | Nguyện vọng được lưu theo thứ tự; sinh viên thấy trạng thái chờ xét. |
| 6 | Giảng viên hướng dẫn | Mở danh sách nguyện vọng đến, xét nguyện vọng theo đúng thứ tự ưu tiên và nhận sinh viên vào đề tài còn chỗ. | Quyết định được lưu; nguyện vọng ưu tiên cao hơn được xét trước; đề tài không vượt sức chứa. |
| 7 | Sinh viên | Mở trang đề tài của tôi/Tổng quan. | Thấy kết quả được nhận và thông tin nhóm đồ án tương ứng. |

**Kết quả cần ghi:** đăng nhập đúng vai trò; mốc hợp lệ; trạng thái đề tài; thứ tự/trạng thái nguyện vọng; nhóm đồ án sau khi được nhận.

## 4. E2E-02 — Theo dõi tiến độ và duyệt báo cáo

**Mục tiêu:** kiểm tra dữ liệu nhóm đồ án được dùng xuyên suốt từ lập kế hoạch đến nộp lại và duyệt báo cáo.

**Căn cứ:** [test case Sprint 4](sprint-4/test-cases.md) (mốc, task, báo cáo, thông báo); [Sprint 4 backlog](../sprint4_backlog.md).

**Điều kiện trước:** có nhóm đồ án đang hoạt động, gồm sinh viên và giảng viên hướng dẫn; mốc nộp báo cáo phù hợp ngày chạy. Có thể dùng nhóm vừa tạo trong `E2E-01`.

| Bước | Vai trò | Thao tác | Kết quả mong đợi |
|---:|---|---|---|
| 1 | Giảng viên hướng dẫn | Mở nhóm đồ án, tạo mốc tiến độ và giao task cho thành viên. | Mốc/task gắn đúng nhóm; sinh viên được giao thấy công việc và hạn hoàn thành. |
| 2 | Sinh viên | Cập nhật trạng thái task rồi mở trang báo cáo. | Trạng thái task được lưu và hiển thị lại đúng. |
| 3 | Sinh viên | Nộp báo cáo kèm tệp PDF/DOCX hợp lệ hoặc liên kết được hỗ trợ. | Báo cáo được lưu với phiên bản đầu tiên; tệp/đường dẫn hiển thị đúng với nhóm. |
| 4 | Giảng viên hướng dẫn | Mở báo cáo và yêu cầu chỉnh sửa kèm nhận xét. | Trạng thái chuyển sang yêu cầu sửa; sinh viên nhận thông báo. |
| 5 | Sinh viên | Sửa và nộp lại báo cáo. | Phiên bản tăng; lịch sử bản cũ vẫn xem được. |
| 6 | Giảng viên hướng dẫn | Duyệt báo cáo đã nộp lại. | Báo cáo chuyển sang đã duyệt; sinh viên thấy nhận xét/trạng thái mới. |

**Kết quả cần ghi:** task được cập nhật; báo cáo và tệp truy cập đúng quyền; phiên bản tăng khi nộp lại; thông báo và trạng thái duyệt đúng.

## 5. E2E-03 — Đặt lịch họp hướng dẫn

**Mục tiêu:** kiểm tra giảng viên mở thời gian rảnh và sinh viên đặt được một lịch họp gắn đúng nhóm.

**Căn cứ:** [test case Sprint 4](sprint-4/test-cases.md), mục Lịch họp và kịch bản KB-S4-04.

**Điều kiện trước:** nhóm đồ án đang hoạt động; có giảng viên hướng dẫn và sinh viên thành viên; chọn giờ tương lai còn trống, cách thời điểm chạy đủ để kiểm tra quy tắc hủy 24 giờ nếu cần.

| Bước | Vai trò | Thao tác | Kết quả mong đợi |
|---:|---|---|---|
| 1 | Giảng viên hướng dẫn | Mở một khung giờ rảnh trong tương lai, chọn hình thức/địa điểm hoặc liên kết họp theo giao diện. | Slot được tạo và xuất hiện trong lịch giảng viên. |
| 2 | Sinh viên | Mở lịch tuần và đặt slot cho nhóm đồ án. | Slot chuyển thành đã đặt; lịch hiển thị đúng ở phía sinh viên và giảng viên. |
| 3 | Sinh viên cùng nhóm (nếu có) | Mở trang lịch/Tổng quan. | Thành viên thấy lịch chung của nhóm và thông báo phù hợp. |
| 4 | Sinh viên | Thử đặt thêm một lịch sắp tới khác cho cùng nhóm. | Hệ thống chặn nếu nhóm đã có lịch sắp diễn ra theo quy tắc. |
| 5 | Sinh viên hoặc giảng viên | Hủy lịch theo điều kiện nghiệp vụ (hủy bởi sinh viên phải trước ít nhất 24 giờ). | Hủy hợp lệ được lưu và thông báo cho bên liên quan; yêu cầu hủy không hợp lệ bị chặn. |

**Kết quả cần ghi:** slot/lịch hiển thị đúng ở hai phía; ràng buộc một lịch sắp tới của nhóm; quy tắc hủy và thông báo.

## 6. E2E-04 — Từ đủ điều kiện bảo vệ đến công bố điểm

**Mục tiêu:** kiểm tra đồ án sau khi hoàn tất báo cáo có thể đi vào luồng hội đồng, chấm điểm và xem điểm theo đúng quyền.

**Căn cứ:** [test case Sprint 4](sprint-4/test-cases.md) (điều kiện bảo vệ); [test case Sprint 5](sprint-5/test-cases.md) và [Sprint 5 backlog](../sprint5_backlog.md).

**Điều kiện trước:** có nhóm đồ án đủ điều kiện bảo vệ (có thể tạo từ `E2E-01` và duyệt báo cáo cuối kỳ trong `E2E-02`); đề tài có chủ đề thuộc một khoa; xác định đúng Chủ nhiệm khoa của khoa đó và các giảng viên có thể tham gia hội đồng.

| Bước | Vai trò | Thao tác | Kết quả mong đợi |
|---:|---|---|---|
| 1 | Giáo vụ | Tạo hội đồng, chọn các đồ án đủ điều kiện cùng khoa, phòng, thời gian và thành viên; lưu nháp. | Hội đồng được tạo; đồ án và thành viên hợp lệ; dữ liệu khác khoa hoặc lịch xung đột bị chặn. |
| 2 | Chủ nhiệm khoa phụ trách | Mở hội đồng thuộc khoa mình và chốt lịch. | Hội đồng chuyển sang đã chốt; thông báo được gửi; Chủ nhiệm khoa khác/CNBM không có quyền chốt. |
| 3 | Sinh viên và giảng viên liên quan | Mở Lịch bảo vệ. | Chỉ lịch chính thức được hiển thị; thông tin đồ án, thời gian, phòng và vai trò giảng viên đúng. |
| 4 | GVHD, GV phản biện, thành viên hội đồng | Mở phiếu chấm tương ứng, nhập điểm hợp lệ và gửi. | Mỗi người chỉ chấm đúng vai trò; điểm ngoài khoảng cho phép hoặc người không có quyền bị chặn. |
| 5 | Chủ tịch hội đồng | Kiểm tra bảng điểm và chốt khi đủ các đầu điểm bắt buộc. | Điểm tổng hợp được tính đúng; hội đồng/đồ án chuyển trạng thái tương ứng và phiếu bị khóa. |
| 6 | Sinh viên | Mở Lịch bảo vệ/Tổng quan. | Sinh viên thấy điểm sau khi hội đồng chốt; chưa chốt thì không thấy điểm cuối. |

**Kết quả cần ghi:** hội đồng cùng khoa; kiểm tra lịch và quyền; đủ phiếu trước khi chốt; công thức/trạng thái điểm; khả năng hiển thị điểm cho sinh viên.

## 7. Ghi nhận kết quả chạy

Điền bảng sau sau khi thực hiện từng kịch bản. Không đánh dấu **Đạt** chỉ dựa trên kết quả của lần chạy trước hoặc dữ liệu ghi trong test case Sprint.

| Mã | Kết quả (Chưa chạy/Đạt/Không đạt) | Người chạy | Ngày chạy | Link ảnh/log | Mã lỗi (nếu có) |
|---|---|---|---|---|---|
| E2E-01 | Chưa chạy |  |  |  |  |
| E2E-02 | Chưa chạy |  |  |  |  |
| E2E-03 | Chưa chạy |  |  |  |  |
| E2E-04 | Chưa chạy |  |  |  |  |

## 8. Tài liệu liên quan

- [Test plan](test-plan.md)
- [Kết quả kiểm thử Sprint 2](sprint-2/ket-qua-kiem-thu.md)
- [Kết quả kiểm thử Sprint 3](sprint-3/ket-qua-kiem-thu.md)
- [Kết quả kiểm thử Sprint 4](sprint-4/ket-qua-kiem-thu.md)
- [Kết quả kiểm thử Sprint 5](sprint-5/ket-qua-kiem-thu.md)
- [Integration test trên MySQL thật](integration-test.md)
- [Hướng dẫn chạy script E2E theo Sprint](../../tests/e2e/README.md)
