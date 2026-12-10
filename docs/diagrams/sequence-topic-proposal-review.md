# Sequence Diagram — Đề xuất, Sửa/Xóa và Duyệt Đề tài (Sprint 3: US2.1, US2.2, PB-04 & PB-05)

Kịch bản mô tả toàn bộ vòng đời xét duyệt đề tài: Giảng viên (`LECTURER`) tạo đề tài dưới dạng Nháp (`DRAFT`) hoặc gửi thẳng bộ môn duyệt (`PENDING_APPROVAL`), Chủ nhiệm bộ môn (`HEAD_OF_DEPT`) cùng khoa xem xét và ra quyết định (`APPROVED`, `REJECTED` hoặc `REVISION_REQUIRED`), cùng nhánh Giảng viên sửa/gửi lại khi `REVISION_REQUIRED` và kiểm tra ràng buộc bảo vệ đề tài đã duyệt (`PB-05`).

```mermaid
sequenceDiagram
  autonumber
  actor GV as Lecturer
  actor CNBM as HeadOfDept
  participant UI_GV as MyTopicsPage
  participant UI_HD as TopicReviewPage
  participant TC as TopicController
  participant GUARD as RBACGuard
  participant TS as TopicService
  participant SR as SemesterRepository
  participant TR as TopicRepository
  participant NS as NotificationService
  participant DB as MySQL

  Note over GV,DB: Pha 1 - Giảng viên tạo đề tài (DRAFT hoặc PENDING_APPROVAL: POST /api/topics)
  GV->>UI_GV: Nhập tên (Việt/Anh), mô tả, kỹ năng, max_students (1–5)
  alt GV chọn Lưu nháp
    UI_GV->>UI_GV: saveDraft(form)
  else GV chọn Gửi bộ môn duyệt
    UI_GV->>UI_GV: submitTopic(form)
  end
  UI_GV->>TC: createTopic(payload, user)
  TC->>GUARD: requireRoles(["LECTURER"], user)
  GUARD-->>TC: lecturer
  TC->>TS: createTopic(payload, lecturer)
  TS->>SR: findCurrentPeriodWithMilestones()
  SR->>DB: SELECT current thesis_period + period_milestones
  DB-->>SR: period

  alt Mốc TOPIC_PROPOSAL không mở (state != open)
    TS-->>TC: 400 Ngoài thời gian đề xuất đề tài
    TC-->>UI_GV: 400 Bad Request
    UI_GV->>UI_GV: showError(message)
  else Đang trong mốc đề xuất
    TS->>TR: getLecturerDepartmentId(lecturer.id)
    TR->>DB: SELECT department_id FROM lecturer_profiles
    DB-->>TR: deptId / null
    alt Chưa có hồ sơ giảng viên
      TS-->>TC: 403 Tài khoản chưa có hồ sơ giảng viên
      TC-->>UI_GV: 403 Forbidden
    else Có hồ sơ giảng viên
      alt Lưu nháp (DRAFT)
        TS->>TR: insertTopic(period.id, deptId, lecturer.id, payload, status='DRAFT')
        TR->>DB: INSERT INTO topics (status = 'DRAFT')
        DB-->>TR: topicId
      else Gửi bộ môn duyệt (PENDING_APPROVAL)
        TS->>TR: insertTopic(period.id, deptId, lecturer.id, payload, status='PENDING_APPROVAL')
        TR->>DB: INSERT INTO topics (status = 'PENDING_APPROVAL')
        DB-->>TR: topicId
        TS->>NS: notifyDepartmentHeads(deptId, lecturer, topicId, title, false)
        NS->>DB: INSERT INTO notifications (TOPIC_SUBMITTED)
      end
      TS->>DB: COMMIT
      TS-->>TC: TopicItemOut
      TC-->>UI_GV: 201 Created (TopicItemOut)
      UI_GV->>UI_GV: renderTopics(topics)
    end
  end

  Note over CNBM,DB: Pha 2 - Chủ nhiệm bộ môn duyệt đề tài (US2.2: POST /api/topics/{id}/review)
  CNBM->>UI_HD: Chọn quyết định (APPROVED / REVISION_REQUIRED / REJECTED) + ghi chú
  UI_HD->>UI_HD: submitReview(topicId, decision, note)
  UI_HD->>TC: reviewTopic(topicId, payload, user)
  TC->>GUARD: requireRoles(["HEAD_OF_DEPT"], user)
  GUARD-->>TC: head
  TC->>TS: reviewTopic(topicId, payload, head)
  TS->>TR: findByIdForUpdate(topicId)
  TR->>DB: SELECT ... FROM topics WHERE id = ? FOR UPDATE
  DB-->>TR: topic / null

  alt Không tìm thấy đề tài
    TS-->>TC: 404 Không tìm thấy đề tài
    TC-->>UI_HD: 404 Not Found
  else Đề tài không thuộc khoa của CNBM
    TS-->>TC: 403 Đề tài không thuộc bộ môn bạn phụ trách
    TC-->>UI_HD: 403 Forbidden
  else Trạng thái không còn PENDING_APPROVAL
    TS-->>TC: 409 Đề tài không còn ở trạng thái chờ duyệt
    TC-->>UI_HD: 409 Conflict
  else Hợp lệ để ra quyết định
    TS->>TR: insertReview(topicId, head.id, decision, note, now)
    TR->>DB: INSERT INTO topic_reviews
    TS->>TR: updateStatus(topicId, decision, now)
    TR->>DB: UPDATE topics SET status = decision
    opt lecturer_id != head.id
      TS->>NS: notify(lecturer_id, "TOPIC_REVIEWED", ...)
      NS->>DB: INSERT INTO notifications
    end
    TS->>DB: COMMIT
    TS-->>TC: TopicItemOut
    TC-->>UI_HD: 200 OK (TopicItemOut)
    UI_HD->>UI_HD: renderDepartmentTopics(data)
  end

  opt Pha 3 - GV sửa / gửi lại hoặc xóa đề tài (PB-05: PUT / DELETE /api/topics/{id})
    alt Sửa đề tài (DRAFT / REVISION_REQUIRED / cập nhật max_students sau duyệt)
      GV->>UI_GV: Chỉnh sửa đề tài và bấm Lưu / Gửi lại
      UI_GV->>UI_GV: submitRevision(topicId, form)
      UI_GV->>TC: updateTopic(topicId, payload, user)
      TC->>TS: updateTopic(topicId, payload, lecturer)
      TS->>TR: findByIdForUpdate(topicId)
      alt Đề tài đã APPROVED và new max_students < approved_count
        TS-->>TC: 400 Không thể giảm số SV tối đa dưới số đã đăng ký
        TC-->>UI_GV: 400 Bad Request
      else Hợp lệ cập nhật
        TS->>TR: updateTopic(topicId, data)
        TR->>DB: UPDATE topics (giữ DRAFT hoặc về PENDING_APPROVAL)
        opt Gửi lại từ REVISION_REQUIRED
          TS->>NS: notifyDepartmentHeads(deptId, lecturer, topicId, title, true)
          NS->>DB: INSERT INTO notifications (TOPIC_SUBMITTED)
        end
        TS->>DB: COMMIT
        TS-->>TC: TopicItemOut
        TC-->>UI_GV: 200 OK (TopicItemOut)
      end
    else Xóa đề tài
      GV->>UI_GV: Bấm Xóa đề tài
      UI_GV->>UI_GV: deleteTopic(topicId)
      UI_GV->>TC: deleteTopic(topicId, user)
      TC->>TS: deleteTopic(topicId, lecturer)
      TS->>TR: findByIdForUpdate(topicId)
      alt Đã APPROVED hoặc đã có SV đăng ký
        TS-->>TC: 400 Đề tài đã duyệt hoặc có SV đăng ký, không xóa được
        TC-->>UI_GV: 400 Bad Request
      else Thuộc DRAFT / REVISION_REQUIRED / REJECTED và chưa có đăng ký
        TS->>TR: deleteTopicWithReviews(topicId)
        TR->>DB: DELETE FROM topic_reviews + topics
        TS->>DB: COMMIT
        TS-->>TC: 204 No Content
        TC-->>UI_GV: 204 No Content
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. **Đồng bộ trạng thái `DRAFT` và `REVISION_REQUIRED` với CSDL & Backend hiện tại:** Theo quyết định theo `PB-04`/`PB-05`, vòng đời đề tài sử dụng trạng thái Nháp (`DRAFT`) và `REVISION_REQUIRED`, đồng thời chặn xóa hoặc giảm `max_students` thấp hơn số SV đã duyệt khi đề tài đã `APPROVED`. Hiện `01-schema.sql` và `topics.py` đang dùng `REVISION_REQUESTED` và chưa có giá trị `DRAFT` trong ENUM `topics.status`, nên cần cập nhật ENUM DB và endpoint tương ứng khi code phần mở rộng này.
2. **Quy định thời gian khi sửa đề tài:** Giảng viên được tạo và sửa đề tài `DRAFT`/`PENDING_APPROVAL` trong mốc `TOPIC_PROPOSAL`; đề tài bị `REVISION_REQUIRED` được phép chỉnh sửa và gửi lại tới hết mốc `TOPIC_REGISTRATION`.
3. **Bắt buộc lý do khi từ chối hoặc yêu cầu sửa:** Ràng buộc được kiểm tra đồng thời ở Pydantic (`TopicReviewRequest`) và ở tầng DB (`CHECK chk_topic_reviews_note`).
