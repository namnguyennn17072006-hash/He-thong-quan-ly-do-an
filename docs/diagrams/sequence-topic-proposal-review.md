# Sequence Diagram — Đề xuất và Duyệt Đề tài (Sprint 3: US2.1 & US2.2)

Kịch bản mô tả toàn bộ vòng đời xét duyệt đề tài: Giảng viên (`LECTURER`) tạo đề xuất đề tài trong mốc đề xuất (trạng thái `PENDING_APPROVAL`), Chủ nhiệm bộ môn (`HEAD_OF_DEPT`) cùng khoa xem xét và ra quyết định (`APPROVED`, `REJECTED` hoặc `REVISION_REQUESTED`), và nhánh tùy chọn Giảng viên chỉnh sửa gửi lại khi được yêu cầu sửa.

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

  Note over GV,DB: Pha 1 - Giảng viên đề xuất đề tài (US2.1: POST /api/topics)
  GV->>UI_GV: Nhập tên, mô tả, kỹ năng, max_students (1–5)
  UI_GV->>UI_GV: submitTopic(form)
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
      TS->>TR: insertTopic(period.id, deptId, lecturer.id, payload)
      TR->>DB: INSERT INTO topics (status = 'PENDING_APPROVAL')
      DB-->>TR: topicId
      TS->>NS: notifyDepartmentHeads(deptId, lecturer, topicId, title, false)
      NS->>DB: INSERT INTO notifications (TOPIC_SUBMITTED)
      TS->>DB: COMMIT
      TS-->>TC: TopicItemOut
      TC-->>UI_GV: 201 Created (TopicItemOut)
      UI_GV->>UI_GV: renderTopics(topics)
    end
  end

  Note over CNBM,DB: Pha 2 - Chủ nhiệm bộ môn duyệt đề tài (US2.2: POST /api/topics/{id}/review)
  CNBM->>UI_HD: Chọn quyết định (APPROVED / REVISION_REQUESTED / REJECTED) + ghi chú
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

  opt Đề tài bị REVISION_REQUESTED -> GV sửa và gửi lại (PUT /api/topics/{id})
    GV->>UI_GV: Sửa nội dung và bấm Lưu và gửi lại
    UI_GV->>UI_GV: submitRevision(topicId, form)
    UI_GV->>TC: updateTopic(topicId, payload, user)
    TC->>TS: updateTopic(topicId, payload, lecturer)
    TS->>TR: updateTopic(topicId, data)
    TR->>DB: UPDATE topics SET status = 'PENDING_APPROVAL'
    TS->>NS: notifyDepartmentHeads(deptId, lecturer, topicId, title, true)
    NS->>DB: INSERT INTO notifications (TOPIC_SUBMITTED)
    TS->>DB: COMMIT
    TS-->>TC: TopicItemOut
    TC-->>UI_GV: 200 OK (TopicItemOut)
  end
```

## Giả định / Câu hỏi mở

1. **Không tách trạng thái Nháp (`DRAFT`) cho đề tài:** Theo thiết kế hiện tại (`01-schema.sql` và `topics.py`), đề tài khi tạo mới đi thẳng vào `PENDING_APPROVAL` để tránh đề tài bị giữ ở trạng thái nháp không ai duyệt.
2. **Quy định thời gian khi sửa đề tài:** Giảng viên được tạo và sửa đề tài `PENDING_APPROVAL` trong mốc `TOPIC_PROPOSAL`; riêng đề tài đang ở trạng thái `REVISION_REQUESTED` được phép chỉnh sửa và gửi lại cho tới hết mốc `TOPIC_REGISTRATION`.
3. **Bắt buộc lý do khi từ chối hoặc yêu cầu sửa:** Ràng buộc được kiểm tra đồng thời ở Pydantic (`TopicReviewRequest`) và ở tầng DB (`CHECK chk_topic_reviews_note`).
