# Sequence Diagram — Chủ nhiệm bộ môn phân công sinh viên chưa có đề tài (Sprint 3: PB-09)

Kịch bản mô tả luồng sau khi hết mốc đăng ký đề tài, Chủ nhiệm bộ môn (`HEAD_OF_DEPT`) xem danh sách sinh viên toàn trường chưa có đề tài và phân công sinh viên vào một đề tài đã duyệt, còn chỗ thuộc khoa mình (`POST /api/assignments`). Quy trình dùng chung hàm nghiệp vụ `admitStudent()`, xử lý tranh chấp đồng thời giữa hai Chủ nhiệm bộ môn và gửi thông báo cho cả sinh viên lẫn giảng viên hướng dẫn.

```mermaid
sequenceDiagram
  autonumber
  actor CNBM as HeadOfDept
  participant UI as AssignPage
  participant AC as AssignmentController
  participant GUARD as RBACGuard
  participant AS as AssignmentService
  participant RS as RegistrationService
  participant SR as SemesterRepository
  participant TR as TopicRepository
  participant RR as RegistrationRepository
  participant PR as ProjectRepository
  participant NS as NotificationService
  participant DB as MySQL

  Note over CNBM,DB: Pha 1 - Tải danh sách SV chưa có đề tài & đề tài còn chỗ (GET /api/assignments)
  CNBM->>UI: Mở trang Phân công đề tài
  UI->>UI: loadOverview()
  UI->>AC: getAssignmentOverview(user)
  AC->>GUARD: requireRoles(["HEAD_OF_DEPT", "ACADEMIC_STAFF"], user)
  GUARD-->>AC: user
  AC->>AS: getOverview(user)
  AS->>PR: findUnassignedStudents(period.id)
  PR->>DB: SELECT active students NOT IN thesis_project_members
  DB-->>PR: unassignedStudents[]
  AS-->>AC: AssignmentOverviewOut
  AC-->>UI: 200 OK (AssignmentOverviewOut)
  UI->>UI: renderOverview(data)

  Note over CNBM,DB: Pha 2 - Phân công sinh viên vào đề tài của khoa (POST /api/assignments)
  CNBM->>UI: Chọn sinh viên, đề tài còn chỗ của khoa và bấm Phân công
  UI->>UI: submitAssignment(studentId, topicId, note)
  UI->>AC: assignStudent(payload, user)
  AC->>GUARD: requireRoles(["HEAD_OF_DEPT"], user)
  alt Không phải vai trò HEAD_OF_DEPT (vd Giáo vụ chỉ xem)
    GUARD-->>AC: 403 Forbidden
    AC-->>UI: 403 Bạn không có quyền thực hiện thao tác này
    UI->>UI: showError(message)
  else Đủ quyền HEAD_OF_DEPT
    GUARD-->>AC: head
    AC->>AS: assignUnassignedStudent(payload, head)
    AS->>SR: findCurrentPeriodWithMilestones()
    SR-->>AS: period

    alt Mốc TOPIC_REGISTRATION chưa đóng (state != closed)
      AS-->>AC: 400 Chưa phân công được trong thời gian mở đăng ký
      AC-->>UI: 400 Bad Request
      UI->>UI: showError(message)
    else Đã hết mốc đăng ký
      AS->>TR: getLecturerDepartmentId(head.id)
      TR-->>AS: headDeptId
      AS->>TR: findByIdForUpdate(payload.topic_id)
      TR->>DB: SELECT ... FROM topics WHERE id = ? FOR UPDATE
      DB-->>TR: topic / null

      alt Đề tài không thuộc khoa của CNBM / chưa duyệt / đã đủ chỗ
        AS-->>AC: 403 / 400 / 409 Lỗi điều kiện đề tài
        AC-->>UI: 403 / 400 / 409 Error
        UI->>UI: showError(message)
      else Đề tài hợp lệ và còn chỗ
        AS->>PR: findAssignmentDetail(payload.student_id, period.id)
        PR->>DB: SELECT topic + decider FROM thesis_project_members
        DB-->>PR: detailMsg / null

        alt Sinh viên đã được phân công trước đó
          AS-->>AC: 409 Sinh viên đã được phân công bởi CNBM khác
          AC-->>UI: 409 Conflict
          UI->>UI: showError(message)
        else Sinh viên chưa có đề tài
          AS->>RR: insertApprovedByAssignment(topic.id, student.id, head.id, note, now)
          RR->>DB: INSERT INTO topic_registrations (status = 'APPROVED')
          DB-->>RR: regId
          AS->>RS: admitStudent(projectParams)
          RS->>PR: createProject / addMember
          PR->>DB: INSERT thesis_projects + thesis_project_members

          alt Hai CNBM phân công cùng lúc (vi phạm uq_member_one_project_per_period)
            DB-->>PR: Duplicate key error (409)
            AS->>DB: ROLLBACK
            AS->>PR: findAssignmentDetail(payload.student_id, period.id)
            AS-->>AC: 409 Báo rõ đề tài, người và thời điểm đã phân công
            AC-->>UI: 409 Conflict
            UI->>UI: showError(message)
          else Phân công thành công
            RS->>RR: autoCancelOtherPending(...)
            opt Đề tài vừa đủ max_students
              RS->>RR: findAndRejectRemainingPending(...)
              RS->>NS: notify(...) tới các SV chờ còn lại
            end
            AS->>NS: notify(student.id, "TOPIC_ASSIGNED", ...)
            AS->>NS: notify(topic.lecturer_id, "TOPIC_ASSIGNED", ...)
            NS->>DB: INSERT INTO notifications
            AS->>DB: COMMIT
            AS-->>AC: AssignmentOverviewOut
            AC-->>UI: 200 OK (AssignmentOverviewOut)
            UI->>UI: renderOverview(data)
          end
        end
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. **Quyền xem của Giáo vụ Khoa (`ACADEMIC_STAFF`):** Giáo vụ được gọi `GET /api/assignments` để theo dõi danh sách sinh viên chưa có đề tài toàn trường và đôn đốc các khoa, nhưng không có quyền gọi `POST /api/assignments` (khóa ở `RBACGuard`).
2. **Ghi nhận bản ghi `topic_registrations` khi phân công:** Để số chỗ đã nhận (`approved_count`) và lịch sử nguyện vọng của sinh viên đồng nhất với luồng đăng ký thông thường, thao tác phân công chèn thêm một dòng `topic_registrations` có `status = 'APPROVED'` và ghi chú `"Chủ nhiệm bộ môn phân công"`.
3. **Không cần giảng viên xác nhận lại:** Sau khi hết mốc đăng ký, Chủ nhiệm bộ môn phân công trực tiếp sinh viên vào đề tài còn chỗ của khoa mình và hệ thống tự động thông báo (`TOPIC_ASSIGNED`) cho giảng viên hướng dẫn.
