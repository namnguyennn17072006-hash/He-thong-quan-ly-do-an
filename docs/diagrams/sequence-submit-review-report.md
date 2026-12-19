# Sequence Diagram — Nộp báo cáo phiên bản & GVHD duyệt nhận xét (Sprint 4: US-5.3, US-5.4 / S4.2)

Kịch bản mô tả toàn bộ vòng đời báo cáo trên trang **Báo cáo tiến độ**: (1) Sinh viên nộp mới hoặc nộp lại báo cáo phiên bản `version_no + 1` kèm tệp PDF/DOCX ≤ 20 MB (kiểm tra nội dung thực qua Strategy) hoặc liên kết ngoài (`POST /api/projects/{id}/reports`), (2) Giảng viên tải tệp đính kèm có kiểm tra phân quyền và chống path traversal (`GET /api/attachments/{id}/download`), và (3) Giảng viên duyệt hoặc yêu cầu chỉnh sửa kèm nhận xét bắt buộc, hỗ trợ đánh dấu đồ án đủ điều kiện bảo vệ khi duyệt báo cáo cuối kỳ `FINAL` (`POST /api/reports/{id}/review`, cập nhật giao diện ở PR #18). Participant là file thật trong mã nguồn: `frontend/js/pages/reports.js`, `backend/app/api/routes/projects.py`, `backend/app/core/strategies/attachment_validation.py`, `backend/app/core/events.py`.

```mermaid
sequenceDiagram
  autonumber
  actor SV as Student
  actor GV as Lecturer (GVHD)
  participant UI as reports.js
  participant R as projects.py
  participant VAL as attachment_validation.py
  participant BUS as events.py (DomainEventBus)
  participant FS as LocalUploads
  participant DB as MySQL

  %% 1. Sinh viên nộp / nộp lại báo cáo
  SV->>UI: openSubmitForm() → chọn mốc (hoặc FINAL), thêm file PDF/DOCX hoặc link
  UI->>R: GPM.data.reports.submit() → POST /api/projects/{id}/reports (multipart/form-data hoặc JSON)
  R->>R: _parse_report_submission() (đọc payload & danh sách tệp trước khi mở transaction)
  loop Mỗi tệp đính kèm loại FILE
    R->>VAL: attachment_validator.validate(file_name, mime, data)
    Note over VAL: PdfValidationStrategy (%PDF-) / DocxValidationStrategy ([Content_Types].xml + word/) / ≤ 20 MB
    alt Dung lượng tệp > 20 MB
      VAL-->>R: ValueError
      R-->>UI: 413 Dung lượng tệp vượt quá giới hạn tối đa 20 MB
    else Sai định dạng thực hoặc giả đuôi file
      VAL-->>R: ValueError
      R-->>UI: 422 Nội dung tệp không hợp lệ (không lưu DB hay đĩa)
    end
  end
  R->>DB: _require_project_member(lock=True) → xác thực thành viên & trạng thái đồ án
  alt Báo cáo FINAL ngoài mốc REPORT_SUBMISSION (Q15 / R11)
    R->>DB: SemesterRepository.get_milestone_by_type(period_id, "REPORT_SUBMISSION")
    R-->>UI: 400 Ngoài thời gian nộp báo cáo cuối kỳ
  else Kiểm tra phiên bản mới nhất của mốc / FINAL (Q11 / R8)
    R->>DB: SELECT version_no, status FROM progress_reports ... ORDER BY version_no DESC LIMIT 1
    alt Bản mới nhất đang SUBMITTED hoặc APPROVED
      R-->>UI: 409 Không thể nộp thêm khi bản mới nhất đang chờ duyệt hoặc đã được duyệt
    else Chưa có bản nào hoặc bản mới nhất là REVISION_REQUESTED
      R->>DB: INSERT INTO progress_reports (version_no = latest + 1, status = 'SUBMITTED')
      R->>FS: _save_report_file(report_id, safe_name, data) → ghi vào backend/uploads/reports/{id}/ (lưu vào saved_files)
      R->>DB: INSERT INTO report_attachments (FILE / LINK)
      alt Lỗi trong transaction ghi DB
        R->>DB: ROLLBACK
        R->>FS: _cleanup_files(saved_files)
        R-->>UI: 409 / 500 Hủy toàn bộ giao dịch nộp báo cáo
      else Thành công
        R->>BUS: publish(DomainEvent("REPORT_SUBMITTED", [advisor_id]))
        BUS->>DB: INSERT INTO notifications + COMMIT
        R-->>UI: 201 Created ReportOut (kèm nhãn is_late nếu nộp sau hạn)
      end
    end
  end

  %% 2. GVHD tải tệp đính kèm
  GV->>UI: download(att) → bấm tải tệp đính kèm
  UI->>R: GPM.data.reports.download() → GET /api/attachments/{id}/download
  R->>DB: SELECT attachment JOIN progress_reports + _require_project_view(user)
  alt Không có quyền xem đồ án
    R-->>UI: 403 Bạn không có quyền truy cập đồ án này
  else Hợp lệ
    R->>FS: _resolve_stored_file(storage_path) (kiểm tra is_relative_to(upload_root))
    FS-->>R: FileResponse (PDF / DOCX)
    R-->>UI: 200 OK Binary Stream
  end

  %% 3. GVHD duyệt hoặc yêu cầu chỉnh sửa (kèm tùy chọn mark_eligible cho FINAL)
  GV->>UI: openReviewForm(report) → chọn APPROVED / REVISION_REQUESTED, nhập feedback (+ tick Đủ ĐK bảo vệ nếu FINAL)
  UI->>R: GPM.data.reports.review() → POST /api/reports/{id}/review
  alt REVISION_REQUESTED nhưng feedback rỗng hoặc mark_eligible kèm REVISION_REQUESTED
    R-->>UI: 422 Dữ liệu nhận xét không hợp lệ (ReportReviewRequest chặn)
  else Dữ liệu hợp lệ
    R->>DB: SELECT progress_reports ... FOR UPDATE + _require_project_advisor()
    alt Báo cáo không còn SUBMITTED
      R-->>UI: 400 Báo cáo này đã được nhận xét trước đó
    else mark_eligible == true nhưng báo cáo không phải FINAL
      R-->>UI: 400 Chỉ báo cáo cuối kỳ (FINAL) mới được đánh dấu đủ điều kiện bảo vệ
    else Đang SUBMITTED và hợp lệ
      R->>DB: UPDATE progress_reports SET status, feedback, reviewed_by, reviewed_at
      opt decision == APPROVED và report_type == FINAL và mark_eligible == true
        R->>DB: UPDATE thesis_projects SET status = 'ELIGIBLE_FOR_DEFENSE'
        Note over R: Nối thêm " (Đồ án đã được xác nhận đủ điều kiện bảo vệ)" vào nội dung REPORT_REVIEWED
      end
      R->>BUS: publish(DomainEvent("REPORT_REVIEWED", member_ids))
      BUS->>DB: INSERT INTO notifications + COMMIT
      R-->>UI: 200 OK ReportOut
      UI->>UI: loadDetail({keepScroll: true}) + GPM.toast(...)
    end
  end
```

## Giả định / Câu hỏi mở

1. **Giao dịch nguyên tử giữa DB và hệ thống tệp (`_cleanup_files`):** Vì tệp nhị phân được lưu trên Docker volume `backend/uploads/`, hàm `submit_project_report()` theo dõi danh sách `saved_files` và tự xóa tệp rác nếu bước `INSERT` hoặc `COMMIT` gặp lỗi.
2. **Bảo vệ chống giả mạo định dạng tệp (Strategy Pattern):** Việc kiểm tra không dựa vào phần mở rộng tên tệp mà kiểm tra chữ ký nhị phân qua `PdfValidationStrategy` (`%PDF-`) và `DocxValidationStrategy` (giải nén ZIP xác nhận có `[Content_Types].xml` và mục trong `word/`).
3. **Liên thông sang Sprint 5 (`mark_eligible`):** Từ PR #18, khi GVHD duyệt báo cáo cuối kỳ (`FINAL`), giao diện `reports.js` hiển thị thêm ô xác nhận *Đủ điều kiện bảo vệ* gửi cờ `mark_eligible: true` để chuyển luôn `thesis_projects.status = 'ELIGIBLE_FOR_DEFENSE'` phục vụ xếp hội đồng bảo vệ ở Sprint 5.
4. Sau khi duyệt FINAL, GVHD có thể xác nhận hoặc thu hồi riêng qua `PATCH /api/projects/{id}/status`. Thu hồi giữ nguyên báo cáo đã duyệt và chỉ thực hiện được khi đồ án không thuộc hội đồng còn hiệu lực, kể cả hội đồng nháp. Hệ thống kiểm tra lại điều kiện khi ghi và thông báo cho các thành viên khi trạng thái thay đổi.
