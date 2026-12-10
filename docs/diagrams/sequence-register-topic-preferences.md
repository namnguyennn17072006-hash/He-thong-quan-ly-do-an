# Sequence Diagram — Sinh viên đăng ký đề tài theo nguyện vọng 1–3 (Sprint 3: US2.3 / S3.2)

Kịch bản mô tả luồng Sinh viên (`STUDENT`) chọn 1–3 đề tài đã duyệt vào bản nháp, sắp xếp thứ tự NV1–NV3, nhập lời nhắn cho từng giảng viên và gửi đăng ký (`PUT /api/registrations/me`), cùng nhánh hủy một nguyện vọng đang chờ (`POST /api/registrations/{id}/cancel`). Hệ thống kiểm tra mốc đăng ký, trạng thái đã có đề tài, trùng lặp, sức chứa đề tài và bảo vệ bằng khóa dòng/trigger DB.

```mermaid
sequenceDiagram
  autonumber
  actor SV as Student
  participant CAT as TopicsCatalogPage
  participant UI as RegistrationPage
  participant RC as RegistrationController
  participant GUARD as RBACGuard
  participant RS as RegistrationService
  participant SR as SemesterRepository
  participant TR as TopicRepository
  participant RR as RegistrationRepository
  participant DB as MySQL

  Note over SV,UI: Bước chuẩn bị bản nháp NV1–NV3 trên trình duyệt (localStorage)
  SV->>CAT: Chọn 1–3 đề tài vào bản nháp NV1–NV3
  CAT->>CAT: addDraftPreference(topicId)
  SV->>CAT: Bấm Xem lại và gửi
  CAT->>CAT: goToReviewPreferences()
  CAT-->>UI: Chuyển sang trang Đăng ký (nạp bản nháp NV1–NV3)
  SV->>UI: Đổi thứ tự / nhập ghi chú (≤ 250 ký tự) và bấm Gửi nguyện vọng
  UI->>UI: reorderAndEditNotes()
  UI->>UI: submitPreferences(preferences)

  Note over SV,DB: Pha 1 - Gửi danh sách nguyện vọng (PUT /api/registrations/me)
  UI->>RC: saveMyRegistrations(payload, user)
  RC->>GUARD: requireRoles(["STUDENT"], user)
  GUARD-->>RC: student
  RC->>RS: savePreferences(student.id, payload.preferences)
  RS->>RR: hasStudentProfile(student.id)
  RR->>DB: SELECT 1 FROM student_profiles WHERE user_id = ?
  DB-->>RR: exists / null

  alt Thiếu hồ sơ sinh viên
    RS-->>RC: 403 Tài khoản chưa có hồ sơ sinh viên
    RC-->>UI: 403 Forbidden
    UI->>UI: showError(message)
  else Có hồ sơ sinh viên
    RS->>SR: findCurrentPeriodWithMilestones()
    SR->>DB: SELECT current thesis_period + period_milestones
    DB-->>SR: period

    alt Ngoài mốc TOPIC_REGISTRATION (state != open)
      RS-->>RC: 400 Ngoài thời gian đăng ký đề tài
      RC-->>UI: 400 Bad Request
      UI->>UI: showError(message)
    else Đang mở mốc đăng ký
      RS->>RR: findByStudentPeriodForUpdate(student.id, period.id)
      RR->>DB: SELECT topic_registrations WHERE student_id = ? FOR UPDATE
      DB-->>RR: currentRegs[]

      alt Đã có nguyện vọng APPROVED trong đợt
        RS-->>RC: 400 Bạn đã được nhận vào đề tài, không đăng ký thêm được
        RC-->>UI: 400 Bad Request
        UI->>UI: showError(message)
      else Chưa được nhận vào đề tài nào
        RS->>TR: findApprovedByPeriod(period.id)
        TR->>DB: SELECT topics + approved_count
        DB-->>TR: topicsMap
        loop Kiểm tra từng nguyện vọng trong payload.preferences
          RS->>RS: Kiểm tra cùng đợt, status == APPROVED, chưa đủ chỗ, chưa từng REJECTED
        end

        alt Có đề tài chưa duyệt / đã đủ chỗ / từng từ chối SV
          RS-->>RC: 400 Lỗi điều kiện đề tài đăng ký
          RC-->>UI: 400 Bad Request
          UI->>UI: showError(message)
        else Tất cả nguyện vọng hợp lệ
          RS->>RR: replacePendingPreferences(student.id, period.id, items, now)
          RR->>DB: DELETE PENDING cũ + INSERT NV1..NV3 (status = PENDING)
          Note right of DB: Trigger trg_topic_reg_bi kiểm tra APPROVED & slots<br/>UNIQUE uq_reg_student_pending_rank & pending_topic
          DB-->>RR: ok
          RS->>DB: COMMIT
          RS->>RS: getStudentState(student.id, period)
          RS-->>RC: MyRegistrationsOut
          RC-->>UI: 200 OK (MyRegistrationsOut)
          UI->>UI: renderRegistrationState(state)
        end
      end
    end
  end

  opt Pha 2 - Sinh viên hủy một nguyện vọng đang chờ (POST /api/registrations/{id}/cancel)
    SV->>UI: Bấm Hủy tại một dòng nguyện vọng PENDING
    UI->>UI: cancelPreference(registrationId)
    UI->>RC: cancelRegistration(registrationId, user)
    RC->>GUARD: requireRoles(["STUDENT"], user)
    GUARD-->>RC: student
    RC->>RS: cancelPreference(registrationId, student.id)
    RS->>SR: findCurrentPeriodWithMilestones()
    alt Ngoài mốc đăng ký
      RS-->>RC: 400 Ngoài thời gian đăng ký đề tài
      RC-->>UI: 400 Bad Request
    else Trong mốc đăng ký
      RS->>RR: findByIdForUpdate(registrationId)
      RR->>DB: SELECT ... FROM topic_registrations WHERE id = ? FOR UPDATE
      DB-->>RR: reg / null
      alt Không tìm thấy / không thuộc SV / không còn PENDING
        RS-->>RC: 404 hoặc 400 Không hủy được nguyện vọng
        RC-->>UI: 404 / 400 Error
      else Hợp lệ để hủy
        RS->>RR: cancelById(registrationId, "Sinh viên tự huỷ", now)
        RR->>DB: UPDATE topic_registrations SET status = 'CANCELLED'
        RS->>DB: COMMIT
        RS-->>RC: MyRegistrationsOut
        RC-->>UI: 200 OK (MyRegistrationsOut)
        UI->>UI: renderRegistrationState(state)
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. **Thay thế toàn bộ nguyện vọng đang chờ khi gửi lại:** Gọi `PUT /api/registrations/me` sẽ xóa các nguyện vọng `PENDING` cũ trong đợt hiện tại và ghi lại danh sách NV1–NV3 mới; các nguyện vọng đã có kết quả (`APPROVED`, `REJECTED`, `CANCELLED`) được giữ nguyên. Nếu đề tài cũ vẫn nằm trong danh sách mới, `created_at` được giữ lại để không làm mất thứ tự ưu tiên theo thời gian gửi ban đầu.
2. **Kiểm tra dữ liệu đầu vào bằng Pydantic:** Số lượng nguyện vọng (`1..3`), không chọn trùng đề tài trong cùng một lần gửi và độ dài lời nhắn (`≤ 250` ký tự) được `RegistrationSaveRequest` kiểm tra trước khi vào `RegistrationService`.
3. **Không giới hạn khoa khi sinh viên chọn đề tài:** Sinh viên có thể chọn đề tài của bất kỳ khoa nào; trường `department_id` trong `student_profiles` chỉ mang tính tham khảo do nhiều chương trình đào tạo không gắn cố định với một khoa.
