# Sequence Diagram — Sinh viên đăng ký đề tài theo nguyện vọng 1–3 (Sprint 3: US2.3 / S3.2)

Kịch bản mô tả luồng Sinh viên (`STUDENT`) chọn 1–3 đề tài đã duyệt vào bản nháp, sắp xếp thứ tự NV1–NV3, nhập lời nhắn cho từng giảng viên và gửi đăng ký (`PUT /api/registrations/me`), cùng nhánh hủy một nguyện vọng đang chờ (`POST /api/registrations/{id}/cancel`). Hệ thống kiểm tra mốc đăng ký, trạng thái đã có đề tài, trùng lặp, sức chứa đề tài và bảo vệ bằng khóa dòng/trigger DB. Participant là file thật trong mã nguồn: `frontend/js/pages/topics.js`, `frontend/js/topic-ui.js`, `frontend/js/pages/registration.js`, `backend/app/api/routes/topics.py`, `backend/app/api/dependencies.py`.

```mermaid
sequenceDiagram
  autonumber
  actor SV as Student
  participant CAT as topics.js
  participant DRAFT as topic-ui.js (GPM.prefDraft)
  participant UI as registration.js
  participant R as topics.py
  participant DEP as dependencies.py
  participant DB as MySQL

  Note over SV,DRAFT: Chuẩn bị bản nháp NV1–NV3 trên trình duyệt (localStorage, chưa gửi)
  SV->>CAT: Bấm "Thêm vào nguyện vọng" ở 1–3 đề tài
  CAT->>CAT: onAction(e) → draft.push(topic)
  CAT->>DRAFT: persist() → GPM.prefDraft.save(email, periodId, draft)
  SV->>UI: Mở trang Đăng ký, sắp xếp thứ tự, nhập lời nhắn
  UI->>DRAFT: GPM.prefDraft.current(...) / saveDraft()

  Note over SV,DB: Gửi nguyện vọng (PUT /api/registrations/me)
  SV->>UI: Bấm Gửi nguyện vọng
  UI->>UI: save(e): kiểm tra có đề tài, problemOf(p) từng NV
  UI->>R: GPM.data.registrations.save(preferences) → PUT /api/registrations/me
  R->>DEP: Depends(require_roles("STUDENT"))
  DEP-->>R: user (không phải SV thì 403)
  alt Sai dữ liệu (0 hoặc > 3 NV, trùng đề tài, lời nhắn > 250 ký tự)
    R-->>UI: 422 (RegistrationSaveRequest)
    UI->>UI: GPM.formError(form, message)
  else Dữ liệu hợp lệ
    R->>R: _require_student_profile(db, user.id)
    R->>DB: SELECT 1 FROM student_profiles
    R->>R: _current_period(db) + _require_open(period["registration"], "đăng ký đề tài")
    alt Chưa có hồ sơ SV
      R-->>UI: 403 Tài khoản chưa có hồ sơ sinh viên
    else Ngoài mốc TOPIC_REGISTRATION
      R-->>UI: 400 Ngoài thời gian đăng ký đề tài
    else Trong mốc đăng ký
      R->>DB: SELECT nguyện vọng của SV trong đợt ... FOR UPDATE
      DB-->>R: current[]
      alt Đã có nguyện vọng APPROVED
        R-->>UI: 400 Bạn đã được nhận vào đề tài, không đăng ký thêm được
      else Chưa có đề tài
        R->>DB: SELECT topics + approved_count WHERE id IN (...) (_fetch_topics)
        DB-->>R: topics
        loop Mỗi nguyện vọng
          alt Không thuộc đợt hiện tại / chưa APPROVED / đã đủ chỗ / GV đã từ chối SV ở đề tài này
            R-->>UI: 400 lỗi tương ứng
            UI->>UI: GPM.formError(form, message), tải lại số chỗ nếu đề tài vừa đủ
          end
        end
        R->>DB: DELETE FROM topic_registrations WHERE student_id = ? AND status = 'PENDING'
        R->>DB: INSERT INTO topic_registrations (preference_rank 1..3, PENDING, giữ created_at cũ nếu đề tài đã chọn trước)
        R->>DB: COMMIT
        R->>R: _my_registration_state(db, sid, period)
        R-->>UI: 200 OK MyRegistrationsOut
        UI->>DRAFT: discardDraft() → GPM.prefDraft.clear(...)
        UI->>UI: render() + GPM.toast("Đã gửi n nguyện vọng cho giảng viên")
      end
    end
  end

  opt Hủy một nguyện vọng đang chờ (POST /api/registrations/{id}/cancel)
    SV->>UI: Bấm Huỷ ở một NV → GPM.confirm("Huỷ nguyện vọng?")
    UI->>R: GPM.data.registrations.cancel(id)
    R->>DEP: Depends(require_roles("STUDENT"))
    R->>R: _current_period(db) + _require_open(period["registration"], ...)
    R->>DB: SELECT ... FROM topic_registrations WHERE id = ? FOR UPDATE
    alt Ngoài mốc đăng ký
      R-->>UI: 400 Ngoài thời gian đăng ký đề tài
    else Không phải NV của SV
      R-->>UI: 404 Không tìm thấy nguyện vọng
    else Trạng thái khác PENDING
      R-->>UI: 400 Chỉ huỷ được nguyện vọng đang chờ giảng viên duyệt
    else Hợp lệ
      R->>DB: UPDATE topic_registrations SET status = 'CANCELLED'
      R->>DB: COMMIT
      R-->>UI: 200 OK MyRegistrationsOut
      UI->>DRAFT: saveDraft() (bỏ đề tài vừa huỷ khỏi bản nháp)
      UI->>UI: render() + GPM.toast("Đã huỷ nguyện vọng")
    end
  end
```

## Giả định / Câu hỏi mở

1. **Thay thế toàn bộ nguyện vọng đang chờ khi gửi lại:** Gọi `PUT /api/registrations/me` sẽ xóa các nguyện vọng `PENDING` cũ trong đợt hiện tại và ghi lại danh sách NV1–NV3 mới; các nguyện vọng đã có kết quả (`APPROVED`, `REJECTED`, `CANCELLED`) được giữ nguyên. Nếu đề tài cũ vẫn nằm trong danh sách mới, `created_at` được giữ lại để không làm mất thứ tự ưu tiên theo thời gian gửi ban đầu.
2. **Kiểm tra dữ liệu đầu vào bằng Pydantic:** Số lượng nguyện vọng (`1..3`), không chọn trùng đề tài trong cùng một lần gửi và độ dài lời nhắn (`≤ 250` ký tự) được `RegistrationSaveRequest` kiểm tra trước khi vào hàm `save_my_registrations()`.
3. **Không giới hạn khoa khi sinh viên chọn đề tài:** Sinh viên có thể chọn đề tài của bất kỳ khoa nào; trường `department_id` trong `student_profiles` chỉ mang tính tham khảo do nhiều chương trình đào tạo không gắn cố định với một khoa.
