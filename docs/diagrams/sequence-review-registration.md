# Sequence Diagram — Giảng viên xét duyệt nguyện vọng theo thứ tự ưu tiên (Sprint 3: US2.3 / S3.3)

Kịch bản mô tả luồng Giảng viên (`LECTURER`) chấp nhận hoặc từ chối nguyện vọng đăng ký của sinh viên vào đề tài mình phụ trách (`POST /api/registrations/{id}/decision`). Trong thời gian mở mốc đăng ký, hệ thống thực thi quy tắc *NV trên được xét trước*: giảng viên chỉ nhận được NV thứ $k$ khi các NV $1..k-1$ của sinh viên không còn `PENDING`; khi chấp nhận thành công, hệ thống tạo/gắn đồ án, tự hủy các NV khác của sinh viên và tự từ chối phần còn lại nếu đề tài vừa đủ người.

```mermaid
sequenceDiagram
  autonumber
  actor GV as Lecturer
  participant UI as ReviewRegistrationsPage
  participant RC as RegistrationController
  participant GUARD as RBACGuard
  participant RS as RegistrationService
  participant TR as TopicRepository
  participant RR as RegistrationRepository
  participant PR as ProjectRepository
  participant SR as SemesterRepository
  participant NS as NotificationService
  participant DB as MySQL

  GV->>UI: Chọn Nhận hoặc Từ chối (kèm lý do nếu từ chối)
  UI->>UI: submitDecision(registrationId, decision, note)
  UI->>RC: decideRegistration(registrationId, payload, user)
  RC->>GUARD: requireRoles(["LECTURER"], user)
  GUARD-->>RC: lecturer
  RC->>RS: decideRegistration(registrationId, payload, lecturer)

  RS->>RR: findByIdForUpdate(registrationId)
  RR->>DB: SELECT topic_registrations + topic FOR UPDATE
  DB-->>RR: reg / null

  alt Không tìm thấy hoặc đề tài không thuộc GV này
    RS-->>RC: 404 Không tìm thấy nguyện vọng trong các đề tài của bạn
    RC-->>UI: 404 Not Found
    UI->>UI: showError(message)
  else Nguyện vọng không còn trạng thái PENDING
    RS-->>RC: 409 Nguyện vọng này đã được xử lý hoặc sinh viên đã hủy
    RC-->>UI: 409 Conflict
    UI->>UI: showError(message)
  else Đúng chủ đề tài và đang PENDING
    alt decision == REJECTED
      RS->>RR: updateDecision(registrationId, "REJECTED", lecturer.id, payload.note, now)
      RR->>DB: UPDATE topic_registrations SET status = 'REJECTED'
      RS->>NS: notify(reg.student_id, "REGISTRATION_REJECTED", ...)
      NS->>DB: INSERT INTO notifications
      RS->>DB: COMMIT
      RS-->>RC: IncomingOut
      RC-->>UI: 200 OK (IncomingOut)
      UI->>UI: renderIncoming(data)
    else decision == APPROVED
      RS->>TR: findByIdForUpdate(reg.topic_id)
      TR->>DB: SELECT id, max_students, status FROM topics WHERE id = ? FOR UPDATE
      DB-->>TR: topic
      RS->>RR: countApprovedByTopic(reg.topic_id)
      RR->>DB: SELECT COUNT(*) FROM topic_registrations WHERE status = 'APPROVED'
      DB-->>RR: approvedCount

      alt Đề tài không còn APPROVED hoặc approvedCount >= max_students
        RS-->>RC: 400 / 409 Đề tài đã đủ số lượng hoặc đóng
        RC-->>UI: 400 / 409 Error
        UI->>UI: showError(message)
      else Đề tài còn chỗ
        RS->>PR: existsMemberInPeriod(reg.student_id, reg.period_id)
        PR->>DB: SELECT 1 FROM thesis_project_members
        DB-->>PR: exists / null
        alt Sinh viên đã thuộc đồ án khác trong đợt
          RS-->>RC: 409 Sinh viên đã được nhận vào đề tài khác
          RC-->>UI: 409 Conflict
        else Kiểm tra quy tắc NV trên xét trước
          RS->>SR: findCurrentPeriodWithMilestones()
          SR-->>RS: period
          opt Mốc TOPIC_REGISTRATION chưa đóng (state != closed)
            RS->>RR: findHigherPendingRank(reg.student_id, reg.period_id, reg.preference_rank)
            RR->>DB: SELECT MIN(preference_rank) ... FOR UPDATE
            DB-->>RR: higherRank / null
          end

          alt Còn NV thứ hạng cao hơn đang PENDING trong mốc ĐK
            RS-->>RC: 409 Chờ NV trên xét xong hoặc hết mốc đăng ký
            RC-->>UI: 409 Conflict
            UI->>UI: showError(message)
          else Hợp lệ để nhận sinh viên
            RS->>RR: updateDecision(registrationId, "APPROVED", lecturer.id, payload.note, now)
            RR->>DB: UPDATE topic_registrations SET status = 'APPROVED'
            Note right of DB: Trigger trg_topic_reg_bu xác minh lại slots & status
            RS->>NS: notify(reg.student_id, "REGISTRATION_APPROVED", ...)
            NS->>DB: INSERT INTO notifications
            RS->>RS: admitStudent(projectParams)

            RS->>PR: findIdByTopicId(reg.topic_id)
            PR->>DB: SELECT id FROM thesis_projects WHERE topic_id = ?
            DB-->>PR: projectId / null
            opt Chưa có đồ án cho đề tài
              RS->>PR: createProject(reg.topic_id, reg.period_id, lecturer.id)
              PR->>DB: INSERT INTO thesis_projects (status = 'IN_PROGRESS')
              DB-->>PR: projectId
            end
            RS->>PR: addMember(projectId, reg.student_id, reg.period_id)
            PR->>DB: INSERT INTO thesis_project_members

            RS->>RR: autoCancelOtherPending(reg.student_id, reg.period_id, registrationId, AUTO_CANCEL_NOTE, now)
            RR->>DB: UPDATE topic_registrations SET status = 'CANCELLED'

            opt approvedCount + 1 >= topic.max_students
              RS->>RR: findAndRejectRemainingPending(reg.topic_id, lecturer.id, FULL_NOTE, now)
              RR->>DB: UPDATE topic_registrations SET status = 'REJECTED'
              loop Với mỗi sinh viên bị từ chối do đề tài vừa đủ chỗ
                RS->>NS: notify(waiting.student_id, "REGISTRATION_REJECTED", ...)
                NS->>DB: INSERT INTO notifications
              end
            end

            RS->>DB: COMMIT
            RS-->>RC: IncomingOut
            RC-->>UI: 200 OK (IncomingOut)
            UI->>UI: renderIncoming(data)
          end
        end
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. **Mở khóa sau khi hết mốc đăng ký:** Quy tắc *NV trên được xét trước* chỉ có hiệu lực khi mốc `TOPIC_REGISTRATION` chưa đóng (`state != 'closed'`). Sau khi hết mốc đăng ký, mọi nguyện vọng còn `PENDING` đều được mở khóa để giảng viên có thể xét nhận ngay, tránh tình trạng giảng viên NV trên chậm xử lý làm treo sinh viên.
2. **Từ chối luôn được phép và bắt buộc lý do:** Khi `decision == 'REJECTED'`, `RegistrationDecisionRequest` bắt buộc `note` khác rỗng; thao tác từ chối không bị chặn bởi quy tắc NV trên và ngay lập tức giải phóng quyền xét duyệt cho NV kế tiếp của sinh viên.
3. **Đồng bộ khóa dòng kép (`FOR UPDATE` + DB Trigger):** Khi hai giảng viên hoặc hai thao tác duyệt chạy đồng thời trên cùng đề tài hoặc cùng sinh viên, `FOR UPDATE` kết hợp trigger `trg_topic_reg_bu` và khóa duy nhất `uq_member_one_project_per_period` đảm bảo không vượt `max_students` và mỗi sinh viên chỉ thuộc một đồ án.
