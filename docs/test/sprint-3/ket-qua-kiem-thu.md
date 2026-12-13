# Kết quả kiểm thử Sprint 3

| Mã TC | Kết quả thực tế | Trạng thái (Đạt/Không đạt/Chưa chạy) | Ngày test | Người test | Ghi chú |
|---|---|---|---|---|---|
| TC-S3-001 | HTTP 200; trả `access_token` và user `Lưu Minh Quân`, vai trò `STUDENT`. Chưa xác minh chuyển trang trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"quan.lm234906@sis.demo.edu.vn","password":"Password@123"}'` |
| TC-S3-002 | HTTP 422; Pydantic báo email/mật khẩu không hợp lệ. Chưa xác minh thông báo và focus trên giao diện. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"","password":""}'` |
| TC-S3-003 | HTTP 401; response `Email hoặc mật khẩu không đúng`. Sai mật khẩu thật được unit test kiểm tra; chưa xác minh giao diện. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"khong-ton-tai@demo.edu.vn","password":"Password@123"}'; docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-004 | HTTP 200; `/api/auth/me` trả vai trò `HEAD_OF_DEPT` và `LECTURER`. Chưa xác minh menu trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X GET http://127.0.0.1:8000/api/auth/me -H "Authorization: Bearer $head_token"` |
| TC-S3-005 | HTTP 403 cho `/api/topics/mine`, `/api/topics/review` và `/api/assignments`. Chưa xác minh redirect trang trực tiếp. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X GET http://127.0.0.1:8000/api/topics/mine -H "Authorization: Bearer $student_token"`; tương tự `/api/topics/review` và `/api/assignments` |
| TC-S3-006 | Unit test `test_topic_proposal_review_and_resubmit` đạt; POST hợp lệ trả 201 và trạng thái `PENDING_APPROVAL`, thông báo CNBM được tạo. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-007 | HTTP 422; response `Tên đề tài cần ít nhất 5 ký tự`. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/topics -H "Authorization: Bearer $lect_token" -H 'Content-Type: application/json' -d '{"title":"Test","description":"Mô tả hợp lệ dài hơn hai mươi ký tự","required_skills":"Python","max_students":2}'` |
| TC-S3-008 | HTTP 422 cho tên 256 ký tự; chưa chạy hai trường hợp tạo tên 5 và 255 do mốc đề xuất đang đóng. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/topics -H "Authorization: Bearer $lect_token" -H 'Content-Type: application/json' -d '{"title":"AAAAAAAA...256 ký tự...","description":"Mô tả hợp lệ dài hơn hai mươi ký tự","required_skills":"Python","max_students":2}'` |
| TC-S3-009 | HTTP 422 cho mô tả 19 và 5001 ký tự; chưa chạy hai trường hợp tạo 20 và 5000 do mốc đề xuất đang đóng. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -d '{"title":"Đề tài hợp lệ","description":"AAAAAAAAAAAAAAAAAAA","required_skills":"Python","max_students":2}'`; và payload mô tả 5001 ký tự |
| TC-S3-010 | HTTP 422 cho kỹ năng 501 ký tự; chưa chạy trường hợp 500 do mốc đề xuất đang đóng. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/topics -H "Authorization: Bearer $lect_token" -H 'Content-Type: application/json' -d '{"title":"Đề tài hợp lệ","description":"Mô tả hợp lệ dài hơn hai mươi ký tự","required_skills":"AAAAAAAA...501 ký tự...","max_students":2}'` |
| TC-S3-011 | HTTP 422 cho `max_students=0` và `6`; chưa chạy trường hợp tạo 1 và 5 do mốc đề xuất đang đóng. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -d '{"title":"Đề tài hợp lệ","description":"Mô tả hợp lệ dài hơn hai mươi ký tự","required_skills":"Python","max_students":0}'`; và `max_students:6` |
| TC-S3-012 | HTTP 400; response `Ngoài thời gian đề xuất đề tài. Đề xuất đề tài mở từ 23/11/2026 00:00 đến 05/12/2026 23:59.` | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/topics -H "Authorization: Bearer $lect_token" -H 'Content-Type: application/json' -d '{"title":"Hệ thống nhận dạng dấu hiệu bất thường","description":"Mô tả đề tài hợp lệ cho kiểm thử Sprint 3","required_skills":"Python, OpenCV","max_students":2}'` |
| TC-S3-013 | HTTP 403; response `Bạn không có quyền thực hiện thao tác này`. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/topics -H "Authorization: Bearer $student_token" -H 'Content-Type: application/json' -d '{"title":"Đề tài không được phép","description":"Mô tả hợp lệ dài hơn hai mươi ký tự","required_skills":"Python","max_students":2}'` |
| TC-S3-014 | Chưa chạy; cần dữ liệu đề tài chờ duyệt và mốc đề xuất mở để kiểm tra UI và thông báo. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-015 | Unit test `test_topic_proposal_review_and_resubmit` đạt; sửa đề tài cần chỉnh sửa trả 200, trạng thái `PENDING_APPROVAL`, thông báo CNBM được tạo. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-016 | TC-16A HTTP 403 cho đề tài khác chủ; TC-16B HTTP 400 cho đề tài đã duyệt. Đã tách thành hai tài khoản/tình huống kiểm thử. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X PUT http://127.0.0.1:8000/api/topics/4 ...` bằng Oanh; `curl ... -X PUT http://127.0.0.1:8000/api/topics/12 ...` bằng Trung |
| TC-S3-017 | Unit test `test_topic_proposal_review_and_resubmit` đạt; DELETE đề tài chờ duyệt chưa có đăng ký trả 204 và bản ghi bị xoá. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-018 | HTTP 400; response `Đề tài đã được duyệt, không xoá được`. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X DELETE http://127.0.0.1:8000/api/topics/12 -H "Authorization: Bearer $trung_token"` |
| TC-S3-019 | Unit test `test_topic_proposal_review_and_resubmit` đạt; CNBM duyệt đề tài trả 200, trạng thái `APPROVED`, giảng viên nhận thông báo. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-020 | HTTP 422 cho lý do rỗng; unit test duyệt/review hợp lệ đạt và tạo thông báo. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X POST http://127.0.0.1:8000/api/topics/4/review -d '{"decision":"REVISION_REQUESTED","note":" "}'`; `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-021 | HTTP 422 cho lý do 1001 ký tự; chưa kiểm tra lưu 1000 ký tự. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X POST http://127.0.0.1:8000/api/topics/4/review -d '{"decision":"REJECTED","note":"AAAAAAAA...1001 ký tự..."}'` |
| TC-S3-022 | HTTP 403 cho đề tài khác khoa; HTTP 409 cho đề tài đã duyệt. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X POST http://127.0.0.1:8000/api/topics/20/review -d '{"decision":"APPROVED"}'`; `curl ... /api/topics/2/review ...` |
| TC-S3-023 | HTTP 200; review overview trả thống kê khoa CS và 22 đề tài; unit test xác nhận `seats_total=5`, `seats_taken=0`, `students_unassigned=3`. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X GET http://127.0.0.1:8000/api/topics/review -H "Authorization: Bearer $head_token"`; `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-024 | HTTP 200; catalog trả 20 đề tài đã duyệt của đợt hiện tại. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X GET http://127.0.0.1:8000/api/topics -H "Authorization: Bearer $student_token"` |
| TC-S3-025 | Chưa chạy; cần kiểm tra tìm kiếm, tô từ khóa và xếp kết quả trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-026 | Chưa chạy; cần thao tác kéo/sắp thứ tự và local UI trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-027 | Chưa chạy; cần kiểm tra nút thêm và trạng thái đủ chỗ trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-028 | Chưa chạy; cần reload, điều hướng, đăng xuất/đăng nhập và kiểm tra localStorage trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-029 | Chưa chạy; cần kiểm tra bản nháp theo tài khoản trên cùng trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-030 | Chưa chạy; cần thao tác huỷ thay đổi trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-031 | Chưa chạy; chưa gửi một nguyện vọng mới để tránh thay đổi dữ liệu demo. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-032 | Unit test `test_student_preferences_rules` đạt; lưu 3 nguyện vọng theo thứ tự và thay thứ tự trả 200, thứ hạng đúng. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-033 | HTTP 422 cho danh sách rỗng và danh sách trùng; unit test cũng xác nhận. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X PUT http://127.0.0.1:8000/api/registrations/me -d '{"preferences":[]}'`; `... topic_id:3 twice` |
| TC-S3-034 | HTTP 422; response `Chỉ được đăng ký tối đa 3 nguyện vọng`; unit test cũng xác nhận. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X PUT http://127.0.0.1:8000/api/registrations/me -d '{"preferences":[{"topic_id":3},{"topic_id":9},{"topic_id":10},{"topic_id":11}]}'` |
| TC-S3-035 | HTTP 422 cho ghi chú 251 ký tự; chưa chạy trường hợp lưu 250 ký tự để tránh thay đổi dữ liệu. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X PUT http://127.0.0.1:8000/api/registrations/me -d '{"preferences":[{"topic_id":3,"message":"AAAAAAAA...251 ký tự..."}]}'` |
| TC-S3-036 | HTTP 400 cho đề tài chờ duyệt, kỳ cũ và đã đủ; HTTP 403 cho tài khoản giảng viên. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X PUT http://127.0.0.1:8000/api/registrations/me -d '{"preferences":[{"topic_id":4}]}'`; tương tự topic 1, 2 và token giảng viên |
| TC-S3-037 | Unit test `test_student_preferences_rules` đạt cho lưu ngoài mốc; chưa kiểm tra huỷ ngoài mốc và UI khóa thao tác. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v`; Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-038 | Chưa chạy; cần dữ liệu có NV đang chờ và NV đã từ chối để kiểm tra thay toàn bộ. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-039 | Unit test `test_student_preferences_rules` đạt; huỷ NV đang chờ trả 200 và trạng thái `CANCELLED` với lý do `Sinh viên tự huỷ`. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-040 | HTTP 404 khi sinh viên khác huỷ đăng ký 2; HTTP 400 khi chủ sở hữu huỷ đăng ký đã xử lý. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X POST http://127.0.0.1:8000/api/registrations/2/cancel -H "Authorization: Bearer $student_token"`; và token `ducsv_token` |
| TC-S3-041 | HTTP 200; response có `accepted.topic_id=18`, `accepted.advisor_name=Nguyễn Thị Hoàng Lan`, `can_edit=false`. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X GET http://127.0.0.1:8000/api/registrations/me -H "Authorization: Bearer $accepted_token"` |
| TC-S3-042 | HTTP 200; incoming trả các đề tài của giảng viên; unit test xác nhận NV1 trước, cùng thứ hạng theo thời gian gửi và `other_pending`. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X GET http://127.0.0.1:8000/api/registrations/incoming -H "Authorization: Bearer $lect_token"`; `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-043 | HTTP 409; response `Sinh viên xếp đề tài này là NV2, còn NV1 đang chờ xét.`; unit test xác nhận không tạo project. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/registrations/10/decision -H "Authorization: Bearer $ngoc_token" -H 'Content-Type: application/json' -d '{"decision":"APPROVED"}'` |
| TC-S3-044 | HTTP 422 cho lý do rỗng; unit test từ chối hợp lệ trả 200, trạng thái `REJECTED` và thông báo sinh viên. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X POST http://127.0.0.1:8000/api/registrations/8/decision -d '{"decision":"REJECTED","note":" "}'`; `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-045 | HTTP 422 cho lý do 1001 ký tự; chưa kiểm tra lưu 1000 ký tự. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X POST http://127.0.0.1:8000/api/registrations/8/decision -d '{"decision":"REJECTED","note":"AAAAAAAA...1001 ký tự..."}'` |
| TC-S3-046 | Unit test `test_lecturer_decisions_auto_cancel_and_full` đạt; nhận sinh viên tạo project, thêm member và tự huỷ NV khác. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-047 | Unit test `test_lecturer_decisions_auto_cancel_and_full` đạt; nhận vào đề tài 1 chỗ tự từ chối NV còn lại. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-048 | Unit test `test_higher_preference_reviewed_first` đạt; sau khi giảng viên xử lý NV1, NV2 được mở cho giảng viên hướng dẫn NV2. Vai trò xét nguyện vọng là Giảng viên, không phải CNBM. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-049 | Unit test `test_higher_preference_reviewed_first` đạt; sau hết mốc đăng ký, `waiting_for_rank=null` và NV2 được nhận. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-050 | HTTP 409; response `Nguyện vọng này đã được xử lý hoặc sinh viên đã huỷ`; unit test xác nhận không vượt số lượng. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/registrations/2/decision -H "Authorization: Bearer $thanh_token" -H 'Content-Type: application/json' -d '{"decision":"APPROVED"}'` |
| TC-S3-051 | HTTP 200; unit test sau khi hết mốc xác nhận sinh viên toàn trường và chỉ đề tài còn chỗ của khoa CNBM. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X GET http://127.0.0.1:8000/api/assignments -H "Authorization: Bearer $head_token"`; `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-052 | HTTP 200 cho GET; HTTP 403 cho POST; unit test xác nhận giáo vụ chỉ xem, đề tài toàn trường. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X GET http://127.0.0.1:8000/api/assignments -H "Authorization: Bearer $staff_token"`; `curl ... -X POST ... -d '{"student_id":27,"topic_id":3}'` |
| TC-S3-053 | HTTP 400; response `Phân công mở sau khi hết mốc đăng ký (20/12/2026 23:59)`. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl -sS -o /tmp/s3-body -w '%{http_code}' -X POST http://127.0.0.1:8000/api/assignments -H "Authorization: Bearer $head_token" -H 'Content-Type: application/json' -d '{"student_id":27,"topic_id":3,"note":"Kiểm thử"}'` |
| TC-S3-054 | Unit test `test_head_assigns_students_without_topic` đạt; phân công đề tài đợt hiện tại trả 200, tạo đăng ký APPROVED, tự huỷ NV khác và gửi thông báo. Dữ liệu demo đã đổi khỏi đề tài kỳ cũ 1 sang đề tài 14. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-055 | HTTP 422 cho ghi chú 501 ký tự; dữ liệu kiểm thử đã dùng đề tài 14 thuộc đợt hiện tại thay đề tài kỳ cũ. Chưa kiểm tra thiếu đề tài và đề tài khác khoa do mốc đăng ký đang mở. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `curl ... -X POST http://127.0.0.1:8000/api/assignments -d '{"student_id":27,"topic_id":14,"note":"AAAAAAAA...501 ký tự..."}'` |
| TC-S3-056 | Chưa chạy; cần kiểm tra bộ lọc và trạng thái rỗng trên giao diện. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-057 | Unit test `test_head_assigns_students_without_topic` đạt; sinh viên đã có đề tài và đề tài hiện tại 14 đủ chỗ thì trả 409. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-058 | Unit test `test_head_assigns_students_without_topic` đạt; CNBM CE chỉ được phân công vào đề tài khoa CE (đề tài 25), không phân công đề tài khoa CS. | Đạt | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | `docker exec thesis_backend python -m unittest discover -s tests -v` |
| TC-S3-059 | Chưa chạy; cần kiểm tra khối Tổng quan theo sinh viên trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-060 | Chưa chạy; cần kiểm tra số liệu và liên kết Tổng quan trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-061 | Chưa chạy; cần kiểm tra số liệu và liên kết Tổng quan trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-062 | Chưa chạy; cần tạo thông báo và kiểm tra khối thông báo/truy cập gần đây trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-063 | Chưa chạy; cần kiểm tra responsive mobile trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-064 | Chưa chạy; cần kiểm tra responsive tablet trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-065 | Chưa chạy; cần kiểm tra responsive desktop trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |
| TC-S3-066 | Chưa chạy; cần kiểm tra Tổng quan ở ba viewport trên trình duyệt. | Chưa chạy | 2026-12-11 | Anousone (Copilot hỗ trợ chạy API) | Cần kiểm thử thủ công trên trình duyệt |

## Tổng hợp

| Tổng số test case | Đạt | Không đạt | Chưa chạy |
|---|---|---|---|
| 66 | 34 | 0 | 32 |
**Nhánh:** `feature/sprint-3`
**Test case:** [test-cases.md](test-cases.md) · **Ảnh:** [anh-chup/](../anh-chup/)

## Tổng hợp

| | Tổng | Đạt | Không đạt |
|---|---:|---:|---:|
| Test case | 39 | 39 | 0 |
| Kịch bản đầu cuối | 5 | 5 | 0 |
| Unit test backend | 11 | 11 | 0 |

**Lỗi phát hiện:** không có.

## Kết quả từng test case

### Danh sách đề tài, nguyện vọng

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S3-01 | Xem danh sách đề tài | Đạt | [1](../anh-chup/TC-S3-01.jpg) |
| TC-S3-02 | Tìm đề tài | Đạt | [1](../anh-chup/TC-S3-02.jpg) |
| TC-S3-03 | Tìm không có kết quả | Đạt | [1](../anh-chup/TC-S3-03.jpg) |
| TC-S3-04 | Chọn, sắp xếp NV | Đạt | [1](../anh-chup/TC-S3-04.jpg) |
| TC-S3-05 | Chọn quá 3 NV | Đạt | [1](../anh-chup/TC-S3-05.jpg) |
| TC-S3-06 | Nhắc NV chưa gửi | Đạt | [1](../anh-chup/TC-S3-06.jpg) |
| TC-S3-07 | Ghi chú quá dài | Đạt | [1](../anh-chup/TC-S3-07.jpg) |
| TC-S3-08 | Gửi nguyện vọng | Đạt | [1](../anh-chup/TC-S3-08.jpg) |
| TC-S3-09 | GV thấy nguyện vọng | Đạt | [1](../anh-chup/TC-S3-09.jpg) |
| TC-S3-10 | Huỷ nguyện vọng | Đạt | [1](../anh-chup/TC-S3-10.jpg) |
| TC-S3-11 | SV đã được nhận | Đạt | [1](../anh-chup/TC-S3-11.jpg) |

### Đề xuất và duyệt đề tài

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S3-12 | Đề xuất ngoài mốc | Đạt | [1](../anh-chup/TC-S3-12.jpg) |
| TC-S3-13 | Chặn trang CNBM | Đạt | [1](../anh-chup/TC-S3-13a.jpg), [2](../anh-chup/TC-S3-13b.jpg) |
| TC-S3-14 | Đề tài nhập sai | Đạt | [1](../anh-chup/TC-S3-14.jpg) |
| TC-S3-15 | Sửa và gửi lại | Đạt | [1](../anh-chup/TC-S3-15.jpg) |
| TC-S3-16 | CNBM thấy đề tài gửi lại | Đạt | [1](../anh-chup/TC-S3-16.jpg) |
| TC-S3-17 | Từ chối thiếu lý do | Đạt | [1](../anh-chup/TC-S3-17.jpg) |
| TC-S3-18 | Duyệt đề tài | Đạt | [1](../anh-chup/TC-S3-18.jpg) |
| TC-S3-19 | SV thấy đề tài mới | Đạt | [1](../anh-chup/TC-S3-19.jpg) |
| TC-S3-20 | GV thấy yêu cầu sửa | Đạt | [1](../anh-chup/TC-S3-20.jpg) |
| TC-S3-21 | Thông báo được duyệt | Đạt | [1](../anh-chup/TC-S3-21.jpg) |
| TC-S3-22 | CNBM chỉ thấy khoa mình | Đạt | [1](../anh-chup/TC-S3-22.jpg) |

### Xét nguyện vọng

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S3-23 | NV2 chờ NV1 | Đạt | [1](../anh-chup/TC-S3-23.jpg) |
| TC-S3-24 | Từ chối thiếu lý do | Đạt | [1](../anh-chup/TC-S3-24.jpg) |
| TC-S3-25 | SV thấy NV2 đang chờ | Đạt | [1](../anh-chup/TC-S3-25.jpg) |
| TC-S3-26 | NV1 bị từ chối, NV2 được xét | Đạt | [1](../anh-chup/TC-S3-26a.jpg), [2](../anh-chup/TC-S3-26b.jpg) |
| TC-S3-27 | SV thấy kết quả | Đạt | [1](../anh-chup/TC-S3-27.jpg) |
| TC-S3-28 | Nhận vào đề tài 1 chỗ | Đạt | [1](../anh-chup/TC-S3-28a.jpg), [2](../anh-chup/TC-S3-28b.jpg) |
| TC-S3-29 | SV bị từ chối vì đủ | Đạt | [1](../anh-chup/TC-S3-29.jpg) |

### Phân công đề tài

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S3-30 | Phân công khi đang đăng ký | Đạt | [1](../anh-chup/TC-S3-30.jpg) |
| TC-S3-31 | Lọc chương trình | Đạt | [1](../anh-chup/TC-S3-31.jpg) |
| TC-S3-32 | Giáo vụ chỉ xem | Đạt | [1](../anh-chup/TC-S3-32.jpg) |
| TC-S3-33 | Hết mốc đăng ký | Đạt | [1](../anh-chup/TC-S3-33a.jpg), [2](../anh-chup/TC-S3-33.jpg) |
| TC-S3-34 | Cảnh báo NV đang chờ | Đạt | [1](../anh-chup/TC-S3-34.jpg) |
| TC-S3-35 | Phân công thiếu đề tài | Đạt | [1](../anh-chup/TC-S3-35.jpg) |
| TC-S3-36 | Phân công thành công | Đạt | [1](../anh-chup/TC-S3-36.jpg) |
| TC-S3-37 | Hai CNBM chọn trùng | Đạt | [1](../anh-chup/TC-S3-37.jpg) |
| TC-S3-38 | Kết quả phân công | Đạt | [1](../anh-chup/TC-S3-38.jpg), [2](../anh-chup/TC-S3-38b.jpg) |

### Tổng quan

| Mã | Chức năng | Kết quả | Ảnh |
|---|---|---|---|
| TC-S3-39 | Tổng quan dữ liệu thật | Đạt | [1](../anh-chup/TC-S3-39a.jpg), [2](../anh-chup/TC-S3-39b.jpg), [3](../anh-chup/TC-S3-39c.jpg) |

## Kịch bản đầu cuối

| Mã | Kịch bản | Kết quả | Ảnh |
|---|---|---|---|
| KB-S3-01 | Gửi nguyện vọng | Đạt | [1](../anh-chup/TC-S3-01.jpg), [2](../anh-chup/TC-S3-02.jpg), [3](../anh-chup/TC-S3-04.jpg), [4](../anh-chup/TC-S3-06.jpg), [5](../anh-chup/TC-S3-08.jpg), [6](../anh-chup/TC-S3-09.jpg) |
| KB-S3-02 | Đề tài 1 chỗ | Đạt | [1](../anh-chup/TC-S3-28a.jpg), [2](../anh-chup/TC-S3-28b.jpg), [3](../anh-chup/TC-S3-29.jpg) |
| KB-S3-03 | Sửa đề tài | Đạt | [1](../anh-chup/TC-S3-15.jpg), [2](../anh-chup/TC-S3-16.jpg), [3](../anh-chup/TC-S3-18.jpg), [4](../anh-chup/TC-S3-19.jpg), [5](../anh-chup/TC-S3-21.jpg) |
| KB-S3-04 | NV2 chờ NV1 | Đạt | [1](../anh-chup/TC-S3-23.jpg), [2](../anh-chup/TC-S3-25.jpg), [3](../anh-chup/TC-S3-26a.jpg), [4](../anh-chup/TC-S3-26b.jpg), [5](../anh-chup/TC-S3-27.jpg) |
| KB-S3-05 | Phân công | Đạt | [1](../anh-chup/TC-S3-30.jpg), [2](../anh-chup/TC-S3-33a.jpg), [3](../anh-chup/TC-S3-33.jpg), [4](../anh-chup/TC-S3-35.jpg), [5](../anh-chup/TC-S3-36.jpg), [6](../anh-chup/TC-S3-37.jpg) |
