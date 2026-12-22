# Sequence Diagram — Đề xuất, Sửa/Xóa và Duyệt Đề tài (Sprint 3: US2.1, US2.2)

Kịch bản mô tả toàn bộ vòng đời xét duyệt đề tài: Giảng viên (`LECTURER`) tạo đề tài và gửi thẳng bộ môn duyệt (`PENDING_APPROVAL`, không có bước lưu nháp), Chủ nhiệm bộ môn (`HEAD_OF_DEPT`) cùng bộ môn xem xét và ra quyết định (`APPROVED`, `REJECTED` hoặc `REVISION_REQUESTED`), cùng nhánh Giảng viên sửa/gửi lại khi `PENDING_APPROVAL` hoặc `REVISION_REQUESTED` và xóa đề tài chưa duyệt, chưa có SV đăng ký. Participant là file thật trong mã nguồn: `frontend/js/pages/my-topics.js`, `frontend/js/pages/topic-review.js`, `backend/app/api/routes/topics.py`, `backend/app/api/dependencies.py`.

```mermaid
sequenceDiagram
  autonumber
  actor GV as Lecturer
  actor CNBM as HeadOfDept
  participant UI_GV as my-topics.js
  participant UI_HD as topic-review.js
  participant R as topics.py
  participant DEP as dependencies.py
  participant DB as MySQL

  Note over GV,DB: Pha 1 - Giảng viên tạo đề tài và gửi duyệt (POST /api/topics)
  GV->>UI_GV: Mở form đề xuất
  UI_GV->>R: GET /api/topics/themes
  R-->>UI_GV: Chủ đề đang hoạt động có khoa phụ trách
  GV->>UI_GV: Chọn chủ đề, nhập tên, mô tả, kỹ năng, max_students (1–5), bấm "Gửi đề tài"
  Note over UI_GV,R: POST và PUT yêu cầu theme_id là số nguyên dương (sai → 422)
  UI_GV->>R: GPM.data.topics.save(null, body) → POST /api/topics
  R->>DEP: Depends(require_roles("LECTURER"))
  DEP-->>R: user (không phải GV thì 403)
  R->>R: _current_period(db)
  R->>DB: SELECT đợt của học kỳ hiện tại + period_milestones
  DB-->>R: period (proposal, registration)
  R->>R: _require_open(period["proposal"], "đề xuất đề tài")
  alt Mốc TOPIC_PROPOSAL không mở
    R-->>UI_GV: 400 Ngoài thời gian đề xuất đề tài
    UI_GV->>UI_GV: GPM.formError(form, message)
  else Đang trong mốc đề xuất
    R->>R: _lecturer_department(db, user.id)
    R->>DB: SELECT department_id FROM lecturer_profiles
    alt Chưa có hồ sơ giảng viên
      R-->>UI_GV: 403 Tài khoản chưa có hồ sơ giảng viên
    else Chủ đề không tồn tại, ngừng hoạt động hoặc thiếu khoa
      R-->>UI_GV: 400 Chọn chủ đề hợp lệ
    else Có hồ sơ giảng viên và chủ đề hợp lệ
      R->>DB: INSERT INTO topics (status = 'PENDING_APPROVAL')
      R->>R: _notify_heads(db, dept, user, topic_id, title, resubmitted=False)
      R->>DB: INSERT INTO notifications (TOPIC_SUBMITTED) cho CNBM cùng bộ môn
      R->>DB: COMMIT
      R-->>UI_GV: 201 Created TopicItemOut
      UI_GV->>UI_GV: GPM.toast("Đã gửi đề tài lên bộ môn") + load()
    end
  end

  Note over CNBM,DB: Pha 2 - Chủ nhiệm bộ môn duyệt đề tài (POST /api/topics/{id}/review)
  CNBM->>UI_HD: decide(decision, topic): APPROVED / REVISION_REQUESTED / REJECTED + ghi chú
  UI_HD->>R: GPM.data.topics.decide(id, {decision, note}) → POST /api/topics/{id}/review
  R->>DEP: Depends(require_roles("HEAD_OF_DEPT"))
  DEP-->>R: user
  alt Từ chối / yêu cầu sửa mà không có ghi chú
    R-->>UI_HD: 422 Nhập lý do khi từ chối hoặc yêu cầu chỉnh sửa (TopicReviewRequest)
  else Dữ liệu hợp lệ
    R->>DB: SELECT ... FROM topics WHERE id = ? FOR UPDATE
    DB-->>R: topic / null
    alt Không tìm thấy đề tài
      R-->>UI_HD: 404 Không tìm thấy đề tài
    else Đề tài không thuộc bộ môn của CNBM (_lecturer_department)
      R-->>UI_HD: 403 Đề tài không thuộc bộ môn bạn phụ trách
    else Trạng thái không còn PENDING_APPROVAL
      R-->>UI_HD: 409 Đề tài không còn ở trạng thái chờ duyệt
    else APPROVED nhưng chủ đề không còn hợp lệ hoặc bị thiếu
      R-->>UI_HD: 400 Yêu cầu giảng viên cập nhật chủ đề, giữ nguyên trạng thái
    else Hợp lệ để ra quyết định
      R->>DB: INSERT INTO topic_reviews (decision, note)
      R->>DB: UPDATE topics SET status = decision
      opt lecturer_id != CNBM
        R->>R: _notify(db, lecturer_id, "TOPIC_REVIEWED", ...)
        R->>DB: INSERT INTO notifications
      end
      R->>DB: COMMIT
      R-->>UI_HD: 200 OK TopicItemOut
      UI_HD->>UI_HD: GPM.toast(...) + render()
    end
  end

  opt Pha 3 - GV sửa / gửi lại hoặc xóa đề tài (PUT / DELETE /api/topics/{id})
    alt Sửa đề tài (PENDING_APPROVAL / REVISION_REQUESTED)
      GV->>UI_GV: openForm(topic) → sửa và bấm "Lưu thay đổi" / "Lưu và gửi lại"
      UI_GV->>R: GPM.data.topics.save(id, body) → PUT /api/topics/{id}
      R->>R: _own_topic_for_update(db, topic_id, user)
      R->>DB: SELECT ... FROM topics WHERE id = ? FOR UPDATE
      alt Không tìm thấy / không phải đề tài của GV
        R-->>UI_GV: 404 Không tìm thấy đề tài / 403 Bạn chỉ sửa được đề tài của mình
      else Trạng thái là APPROVED / REJECTED
        R-->>UI_GV: 400 Chỉ sửa được đề tài đang chờ duyệt hoặc cần chỉnh sửa
      else Hết thời gian sửa (ngoài mốc đề xuất, riêng REVISION_REQUESTED được sửa đến hết mốc đăng ký)
        R-->>UI_GV: 400 Ngoài thời gian đề xuất đề tài
      else Chủ đề không hợp lệ
        R-->>UI_GV: 400 Chọn chủ đề hợp lệ
      else Hợp lệ cập nhật
        R->>DB: UPDATE topics SET ..., status = 'PENDING_APPROVAL'
        opt Gửi lại từ REVISION_REQUESTED
          R->>R: _notify_heads(db, dept, user, topic_id, title, resubmitted=True)
          R->>DB: INSERT INTO notifications (TOPIC_SUBMITTED)
        end
        R->>DB: COMMIT
        R-->>UI_GV: 200 OK TopicItemOut
        UI_GV->>UI_GV: GPM.toast(...) + load()
      end
    else Xóa đề tài
      GV->>UI_GV: remove(topic) → GPM.confirm("Xoá đề tài?")
      UI_GV->>R: GPM.data.topics.remove(id) → DELETE /api/topics/{id}
      R->>R: _own_topic_for_update(db, topic_id, user)
      alt Đã APPROVED
        R-->>UI_GV: 400 Đề tài đã được duyệt, không xoá được
      else Đã có SV đăng ký (SELECT 1 FROM topic_registrations)
        R-->>UI_GV: 400 Đề tài đã có sinh viên đăng ký, không xoá được
      else PENDING_APPROVAL / REVISION_REQUESTED / REJECTED và chưa có đăng ký
        R->>DB: DELETE FROM topic_reviews, DELETE FROM topics
        R->>DB: COMMIT
        R-->>UI_GV: 204 No Content
        UI_GV->>UI_GV: GPM.toast("Đã xoá đề tài")
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. **Trạng thái đề tài theo CSDL:** Sơ đồ dùng đúng ENUM `topics.status` trong `01-schema.sql` (`PENDING_APPROVAL`, `APPROVED`, `REJECTED`, `REVISION_REQUESTED`, `CLOSED`). Theo chốt Sprint 3 (Q6, Q12 trong `docs/sprint3_bao_cao_cong_viec.md`), không có trạng thái Nháp (`DRAFT`); đề tài đã `APPROVED` không cho GV sửa hoặc xóa.
2. **Quy định thời gian khi sửa đề tài:** Giảng viên được tạo và sửa đề tài `PENDING_APPROVAL` trong mốc `TOPIC_PROPOSAL`; đề tài bị `REVISION_REQUESTED` được phép chỉnh sửa và gửi lại tới hết mốc `TOPIC_REGISTRATION`.
3. **Bắt buộc lý do khi từ chối hoặc yêu cầu sửa:** Ràng buộc được kiểm tra đồng thời ở Pydantic (`TopicReviewRequest`) và ở tầng DB (`CHECK chk_topic_reviews_note`).
