# Sequence Diagram — Giảng viên xét duyệt nguyện vọng theo thứ tự ưu tiên (Sprint 3: US2.3 / S3.3)

Kịch bản mô tả luồng Giảng viên (`LECTURER`) chấp nhận hoặc từ chối nguyện vọng đăng ký của sinh viên vào đề tài mình phụ trách (`POST /api/registrations/{id}/decision`). Trong thời gian mở mốc đăng ký, hệ thống thực thi quy tắc *NV trên được xét trước*: giảng viên chỉ nhận được NV thứ $k$ khi các NV $1..k-1$ của sinh viên không còn `PENDING`; khi chấp nhận thành công, hệ thống tạo/gắn đồ án, tự hủy các NV khác của sinh viên và tự từ chối phần còn lại nếu đề tài vừa đủ người. Participant là file thật trong mã nguồn: `frontend/js/pages/review-registrations.js`, `backend/app/api/routes/topics.py`, `backend/app/api/dependencies.py`.

```mermaid
sequenceDiagram
  autonumber
  actor GV as Lecturer
  participant UI as review-registrations.js
  participant R as topics.py
  participant DEP as dependencies.py
  participant DB as MySQL

  GV->>UI: load() → xem nguyện vọng gửi vào đề tài của mình
  UI->>R: GPM.data.registrations.incoming() → GET /api/registrations/incoming
  R-->>UI: IncomingOut (sắp xếp: nhận được ngay, chờ NV trên, đã nhận, đã xử lý)

  alt GV bấm Nhận
    GV->>UI: accept(btn, item) → GPM.confirm("Nhận sinh viên?")
    UI->>R: GPM.data.registrations.decide(id, {decision: "APPROVED"})
  else GV bấm Từ chối
    GV->>UI: reject(item) → nhập lý do
    UI->>R: GPM.data.registrations.decide(id, {decision: "REJECTED", note})
  end
  Note over UI,R: POST /api/registrations/{id}/decision
  R->>DEP: Depends(require_roles("LECTURER"))
  DEP-->>R: user
  alt Từ chối mà không có lý do
    R-->>UI: 422 Nhập lý do từ chối để sinh viên biết (RegistrationDecisionRequest)
  else Dữ liệu hợp lệ
    R->>DB: SELECT nguyện vọng JOIN topics WHERE r.id = ?
    DB-->>R: reg / null
    alt Không có hoặc không thuộc đề tài của GV
      R-->>UI: 404 Không tìm thấy nguyện vọng trong các đề tài của bạn
    else Thuộc đề tài của GV
      R->>DB: SELECT topics ... FOR UPDATE và SELECT status FROM topic_registrations ... FOR UPDATE
      alt Nguyện vọng không còn PENDING
        R-->>UI: 409 Nguyện vọng này đã được xử lý hoặc sinh viên đã huỷ
      else decision = REJECTED
        R->>DB: UPDATE topic_registrations SET status = 'REJECTED', decision_note
        R->>R: _notify(db, student_id, "REGISTRATION_REJECTED", ...)
        R->>DB: INSERT INTO notifications + COMMIT
        R-->>UI: 200 OK IncomingOut
      else decision = APPROVED
        R->>DB: SELECT COUNT(*) APPROVED của đề tài
        R->>DB: SELECT 1 FROM thesis_project_members WHERE student_id = ? AND period_id = ?
        alt Đề tài không còn APPROVED
          R-->>UI: 400 Đề tài không còn mở nhận sinh viên
        else Đề tài đã đủ số lượng
          R-->>UI: 409 Đề tài đã đủ số lượng sinh viên
        else SV đã được nhận ở đề tài khác
          R-->>UI: 409 Sinh viên đã được nhận vào đề tài khác trong đợt này
        else Còn chỗ
          R->>R: _current_period(db) + _rank_rule_active(period)
          opt Chưa hết mốc đăng ký (quy tắc NV trên xét trước)
            R->>DB: SELECT preference_rank các NV cao hơn đang PENDING ... FOR UPDATE
            alt Còn NV trên đang chờ
              R-->>UI: 409 SV xếp đề tài này là NVk, còn NVj đang chờ xét
            end
          end
          R->>DB: UPDATE topic_registrations SET status = 'APPROVED'
          R->>R: _notify(db, student_id, "REGISTRATION_APPROVED", ...)
          R->>R: _admit_student(...)
          R->>DB: SELECT / INSERT thesis_projects (tạo đồ án nếu đề tài chưa có)
          R->>DB: INSERT INTO thesis_project_members
          R->>DB: UPDATE các NV PENDING khác của SV → CANCELLED
          opt Đề tài vừa đủ người
            R->>DB: UPDATE các NV PENDING còn lại của đề tài → REJECTED + INSERT notifications
          end
          R->>DB: COMMIT
          R-->>UI: 200 OK IncomingOut
        end
      end
    end
  end
  UI->>UI: render() + GPM.toast(...) (lỗi thì GPM.toast(err.message, "danger"))
```

## Giả định / Câu hỏi mở

1. **Mở khóa sau khi hết mốc đăng ký:** Quy tắc *NV trên được xét trước* chỉ có hiệu lực khi mốc `TOPIC_REGISTRATION` chưa đóng (`state != 'closed'`). Sau khi hết mốc đăng ký, mọi nguyện vọng còn `PENDING` đều được mở khóa để giảng viên có thể xét nhận ngay, tránh tình trạng giảng viên NV trên chậm xử lý làm treo sinh viên.
2. **Từ chối luôn được phép và bắt buộc lý do:** Khi `decision == 'REJECTED'`, `RegistrationDecisionRequest` bắt buộc `note` khác rỗng; thao tác từ chối không bị chặn bởi quy tắc NV trên và ngay lập tức giải phóng quyền xét duyệt cho NV kế tiếp của sinh viên.
3. **Đồng bộ khóa dòng kép (`FOR UPDATE` + DB Trigger):** Khi hai giảng viên hoặc hai thao tác duyệt chạy đồng thời trên cùng đề tài hoặc cùng sinh viên, `FOR UPDATE` kết hợp trigger `trg_topic_reg_bu` và khóa duy nhất `uq_member_one_project_per_period` đảm bảo không vượt `max_students` và mỗi sinh viên chỉ thuộc một đồ án.
