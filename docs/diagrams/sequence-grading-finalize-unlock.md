# Sequence Diagram — Chấm 3 đầu điểm, Chủ tịch chốt điểm & Chủ nhiệm khoa mở khóa điểm (Sprint 5: S5.2, S5.3)

Kịch bản mô tả toàn bộ luồng chấm điểm và công bố kết quả bảo vệ: (1) Giảng viên (GVHD, GV phản biện, thành viên hội đồng) xem danh sách phiếu cần chấm (`GET /api/grading`) và lưu nháp / gửi điểm (`PUT /api/grading`), (2) Chủ tịch hội đồng xem bảng điểm tổng hợp (`GET /api/councils/{id}/scores`) và chốt điểm khi mọi sinh viên đủ 3 đầu điểm (`POST /api/councils/{id}/finalize`), (3) Sinh viên xem lịch bảo vệ kèm kết quả điểm sau khi chốt (`GET /api/defense/me?as_role=STUDENT`), và (4) Chủ nhiệm khoa phụ trách mở khóa điểm để điều chỉnh (`POST /api/councils/{id}/unlock`). Participant là file thật trong mã nguồn: `frontend/js/pages/grading.js`, `frontend/js/defense-ui.js`, `frontend/js/pages/defense.js`, `backend/app/api/routes/defense.py`, `backend/app/core/events.py`.

```mermaid
sequenceDiagram
  autonumber
  actor GV as Lecturer (GVHD / GVPB / TV HĐ)
  actor CT as Council Chair (Chủ tịch HĐ)
  actor SV as Student
  actor CNK as Head of Faculty (Chủ nhiệm khoa)
  participant UI as grading.js / defense-ui.js / defense.js
  participant R as defense.py
  participant BUS as events.py (DomainEventBus)
  participant DB as MySQL

  %% 1. Giảng viên lưu nháp hoặc gửi phiếu điểm (R14, R15, R16)
  GV->>UI: Mở trang "Chấm điểm" → chọn phiếu (Hướng dẫn / Phản biện / Bảo vệ) → nhập điểm 0–10 & nhận xét
  UI->>R: GPM.data.grading.save(body) → PUT /api/grading (GradeSaveRequest)
  R->>DB: _grading_items(user_id, period_id) → xác thực đúng vai trò chấm (R16: GVPB không chấm COUNCIL cùng đồ án)
  alt Không có quyền chấm vai trò này cho sinh viên
    R-->>UI: 403 Bạn không chấm điểm ... cho sinh viên này
  else Hợp lệ quyền chấm
    R->>DB: _council_row(council_id, lock=True) → SELECT defense_councils ... FOR UPDATE
    alt Hội đồng đã COMPLETED hoặc không ở trạng thái APPROVED
      R-->>UI: 409 Điểm của hội đồng đã được chốt / Hội đồng không còn ở trạng thái đã chốt lịch
    else Hội đồng đang APPROVED
      R->>DB: _rubric_id(period_id, role) → lấy hoặc tạo grade_rubrics (weight = 1)
      R->>DB: INSERT hoặc UPDATE grades (total_score, comment, status = 'DRAFT' | 'SUBMITTED', submitted_at)
      Note over DB: Trigger trg_grades_bi / trg_grades_bu kiểm tra barem cùng đợt và đang kích hoạt
      DB-->>R: COMMIT
      R-->>UI: 200 OK GradingItem (cập nhật bảng phiếu điểm)
    end
  end

  %% 2. Chủ tịch hội đồng xem bảng điểm & chốt điểm (R17, R18, R19)
  CT->>UI: Bấm "Bảng điểm <MÃ HĐ>" (openScores)
  UI->>R: GPM.data.councils.scores(id) → GET /api/councils/{id}/scores
  R->>DB: _council_scores(db, c) → tải phiếu đã gửi và được duyệt
  R->>R: grade_calculator → Decimal, HALF_UP điểm bảo vệ 2 chữ số rồi tổng kết 1 chữ số
  R-->>UI: 200 OK {council (can_finalize = is_chair && complete), rows, complete, missing}

  opt Mọi sinh viên đã đủ 3 đầu điểm (complete == true)
    CT->>UI: Bấm "Chốt điểm" → xác nhận
    UI->>R: GPM.data.councils.finalize(id) → POST /api/councils/{id}/finalize
    R->>DB: _council_row(council_id, lock=True) → SELECT defense_councils ... FOR UPDATE
    alt Không phải Chủ tịch hội đồng (role CHAIR + LECTURER)
      R-->>UI: 403 Chỉ Chủ tịch hội đồng được chốt điểm
    else Hội đồng đã COMPLETED hoặc chưa APPROVED
      R-->>UI: 409 Trạng thái hội đồng không hợp lệ
    else Còn sinh viên thiếu đầu điểm (_council_scores)
      R-->>UI: 400 Còn N sinh viên chưa đủ 3 đầu điểm
    else Đủ điều kiện chốt
      R->>DB: UPDATE grades SET status = 'APPROVED', approved_by = chair_id, approved_at = now WHERE status = 'SUBMITTED'
      R->>DB: UPDATE thesis_projects SET status = 'DEFENDED' WHERE id IN project_ids
      R->>DB: UPDATE defense_councils SET status = 'COMPLETED' WHERE id = council_id
      R->>BUS: _notify() → publish(GRADE_PUBLISHED tới từng SV và từng GVHD, không kèm điểm)
      BUS->>DB: INSERT INTO notifications + COMMIT
      R-->>UI: 200 OK CouncilScores (status = 'COMPLETED')
    end
  end

  %% 3. Sinh viên xem kết quả bảo vệ (R19)
  SV->>UI: Mở trang "Lịch bảo vệ" (defense.js)
  UI->>R: GPM.data.defense.mine() → GET /api/defense/me?as_role=STUDENT
  R->>DB: Đọc defense_sessions, defense_councils (status IN APPROVED, COMPLETED)
  alt council.status == 'COMPLETED'
    R->>DB: _council_scores() → trả về advisor_score, reviewer_score, council_score, final_score & nhận xét
    R-->>UI: 200 OK {item (có result)}
  else council.status == 'APPROVED' (chưa chốt điểm)
    R-->>UI: 200 OK {item (result = null)} — UI báo "Điểm hiện ở đây sau khi Chủ tịch hội đồng chốt điểm"
  end

  %% 4. Chủ nhiệm khoa mở khóa điểm đã chốt (R1, R19)
  CNK->>UI: Mở "Hội đồng bảo vệ" → tab "Đã chốt điểm" → "Bảng điểm" → bấm "Mở khóa điểm" → xác nhận
  UI->>R: GPM.data.councils.unlock(id) → POST /api/councils/{id}/unlock
  R->>DB: _council_row(council_id, lock=True)
  alt Hội đồng chưa ở trạng thái COMPLETED
    R-->>UI: 409 Hội đồng chưa chốt điểm
  else Kiểm tra quyền khoa phụ trách (_require_head_of)
    alt Không thuộc khoa phụ trách
      R-->>UI: 403 Hội đồng không thuộc khoa bạn phụ trách
    else Đúng Chủ nhiệm khoa nhưng học kỳ đã lưu trữ
      R-->>UI: 409 Giữ nguyên điểm, trạng thái và thông báo
    else Đúng Chủ nhiệm khoa và học kỳ chưa lưu trữ
      R->>DB: UPDATE grades SET status = 'SUBMITTED', approved_by = NULL, approved_at = NULL WHERE status = 'APPROVED'
      R->>DB: UPDATE thesis_projects SET status = 'ELIGIBLE_FOR_DEFENSE' WHERE status = 'DEFENDED'
      R->>DB: UPDATE defense_councils SET status = 'APPROVED' WHERE id = council_id
      R->>DB: Đánh dấu GRADE_PUBLISHED cũ của SV thuộc hội đồng đã hết hiệu lực, giữ is_read
      R->>BUS: _notify() → publish(GRADE_UNLOCKED tới từng SV và Chủ tịch hội đồng)
      BUS->>DB: INSERT INTO notifications + COMMIT
      R-->>UI: 200 OK CouncilScores (status = 'APPROVED', SV tạm không thấy điểm)
    end
  end
```

## Giả định / Lưu ý kỹ thuật

1. **Quy tắc không chấm kép (R16):** Trong `_grading_items()` và `_council_scores()`, thành viên hội đồng đồng thời là GV phản biện của một đồ án nào đó chỉ chấm phiếu `REVIEWER` cho đồ án đó và **không** chấm phiếu `COUNCIL` của chính đồ án đó.
2. **Công thức tính điểm đồ án (R17, R18)** dùng `Decimal` và `ROUND_HALF_UP`. Khi đủ phiếu `COUNCIL` hợp lệ, tính trung bình cộng và làm tròn đến 2 chữ số thập phân. Cộng điểm bảo vệ đã làm tròn với điểm hướng dẫn và phản biện, chia 3 rồi làm tròn đến 1 chữ số. Ví dụ, các phiếu 7,44, 7,45 và 7,45 cho điểm bảo vệ 7,45. Nếu hướng dẫn và phản biện đều là 7, điểm tổng kết là 7,2. Kết quả được tính lại khi đọc, kể cả trong kho lưu trữ.
3. **Ẩn/hiện kết quả với sinh viên (R19):** Sinh viên chỉ nhìn thấy 3 đầu điểm, nhận xét và `final_score` khi `defense_councils.status = 'COMPLETED'`. Khi Chủ nhiệm khoa mở khóa (`unlock`), hội đồng trở về `APPROVED` nên kết quả tạm ẩn cho tới khi Chủ tịch chốt điểm lại.
