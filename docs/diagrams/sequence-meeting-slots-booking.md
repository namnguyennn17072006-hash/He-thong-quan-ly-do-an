# Sequence Diagram — Mở khung giờ họp 30 phút, Đặt lịch & Hủy lịch 1-1 trước 24h (Sprint 4: US-5.5, US-5.6 / S4.3)

Kịch bản mô tả 3 luồng cốt lõi trên trang **Lịch họp 1-1**: (1) Giảng viên mở khung giờ rảnh tự tách thành các slot 30 phút, kiểm tra xung đột giờ/phòng và tái sử dụng dòng `CANCELLED` theo Q13 (`POST /api/meeting-slots`), (2) Sinh viên xem lịch tuần (ẩn thông tin nhóm khác) và đặt lịch có khóa dòng `FOR UPDATE` + giới hạn tối đa 1 lịch sắp tới theo Q14 (`POST /api/meeting-slots/{id}/book`), và (3) Hủy lịch họp bởi Sinh viên với quy tắc trước `MEETING_CANCEL_MIN_HOURS` = 24 giờ (`POST /api/meeting-slots/{id}/cancel-booking`) hoặc bởi Giảng viên bất kỳ lúc nào (`DELETE /api/meeting-slots/{id}`). Participant là file thật trong mã nguồn: `frontend/js/pages/meetings.js`, `backend/app/api/routes/meetings.py`, `backend/app/api/dependencies.py`, `backend/app/core/config.py`, `backend/app/core/events.py`.

```mermaid
sequenceDiagram
  autonumber
  actor GV as Lecturer (GVHD)
  actor SV as Student
  participant UI as meetings.js
  participant R as meetings.py
  participant DEP as dependencies.py
  participant CFG as config.py (settings)
  participant BUS as events.py (DomainEventBus)
  participant DB as MySQL

  %% 1. GVHD mở khung giờ rảnh (tự tách slot 30 phút)
  GV->>UI: openSlotsForm() → nhập ngày, giờ bắt đầu/kết thúc, mode (ONLINE + link / OFFLINE + room), agenda
  UI->>R: GPM.data.meetings.open() → POST /api/meeting-slots
  R->>DEP: Depends(require_roles("LECTURER"))
  DEP-->>R: user
  R->>DB: Kiểm tra lecturer_profiles + phòng họp đang hoạt động (nếu OFFLINE)
  loop Mỗi khung 30 phút liên tiếp trong khoảng [start, end]
    R->>DB: _check_interval_conflict(lecturer_id, start_at, end_at, mode, room_id)
    alt Trùng slot chưa hủy của GV hoặc trùng phòng OFFLINE
      R->>R: Thêm vào danh sách skipped ("Đã có slot lúc HH:MM" / "Phòng đã có lịch")
    else Có dòng CANCELLED cũ cùng (lecturer_id, start_at) (Q13)
      R->>DB: UPDATE meeting_slots SET status = 'AVAILABLE', project_id = NULL, ...
    else Không trùng
      R->>DB: INSERT INTO meeting_slots (status = 'AVAILABLE')
    end
  end
  R->>DB: COMMIT
  R-->>UI: 201 Created MeetingSlotBulkCreateOut ({created, skipped})

  %% 2. Sinh viên xem lịch tuần & đặt slot 1-1
  SV->>UI: load() → xem lịch tuần của GVHD nhóm mình
  UI->>R: GPM.data.meetings.week(from, to) → GET /api/meeting-slots
  R->>DB: SELECT meeting_slots của GVHD (ẩn project_id, topic_title, meeting_link, agenda của nhóm khác)
  R-->>UI: 200 OK list[MeetingSlotOut]

  SV->>UI: openSlot(s) → book(s) → bấm Đặt lịch
  UI->>R: GPM.data.meetings.book(slot.id) → POST /api/meeting-slots/{id}/book
  R->>DEP: Depends(require_roles("STUDENT"))
  DEP-->>R: user
  R->>DB: SELECT meeting_slots WHERE id = ? FOR UPDATE
  alt Slot đang BOOKED
    R-->>UI: 409 Slot vừa có nhóm khác đặt, chọn slot khác
  else Slot đang CANCELLED
    R-->>UI: 400 Khung lịch họp đã bị hủy
  else Slot đã qua giờ bắt đầu
    R-->>UI: 400 Không thể đặt khung lịch họp đã qua
  else Slot còn AVAILABLE và hợp lệ
    R->>DB: _resolve_booking_project(student_id, lecturer_id) + đếm lịch BOOKED sắp tới của nhóm
    alt Nhóm đã có >= 1 lịch họp sắp diễn ra (Q14 / R12)
      R-->>UI: 409 Nhóm đã có lịch họp sắp diễn ra, vui lòng hoàn thành hoặc hủy lịch cũ trước
    else Hợp lệ
      R->>DB: UPDATE meeting_slots SET status = 'BOOKED', project_id, booked_by, booked_at
      R->>BUS: publish(DomainEvent("MEETING_BOOKED", [lecturer_id]))
      R->>BUS: publish(DomainEvent("MEETING_BOOKED", các thành viên khác trong nhóm))
      BUS->>DB: INSERT INTO notifications + COMMIT
      R-->>UI: 200 OK MeetingSlotOut
    end
  end

  %% 3. Hủy lịch họp (SV ≥ 24 giờ / GV bất kỳ lúc nào)
  alt Sinh viên hủy lịch nhóm mình đã đặt
    SV->>UI: cancel(s) → xác nhận hủy lịch họp
    UI->>R: GPM.data.meetings.cancel(s.id) → POST /api/meeting-slots/{id}/cancel-booking
    R->>DB: SELECT meeting_slots WHERE id = ? FOR UPDATE + kiểm tra thành viên nhóm
    R->>CFG: Đọc settings.meeting_cancel_min_hours (mặc định 24 giờ)
    alt Còn dưới 24 giờ trước giờ họp (Q3 / R13)
      R-->>UI: 409 Còn dưới 24 giờ trước giờ họp, vui lòng liên hệ giảng viên để hủy
    else Còn >= 24 giờ
      R->>DB: UPDATE meeting_slots SET status = 'AVAILABLE', project_id = NULL, booked_by = NULL, booked_at = NULL
      R->>BUS: publish(DomainEvent("MEETING_CANCELLED", [lecturer_id]))
      BUS->>DB: INSERT INTO notifications + COMMIT
      R-->>UI: 200 OK MeetingSlotOut
    end
  else Giảng viên hủy / xóa slot bất kỳ lúc nào (Q13)
    GV->>UI: remove(s) → xác nhận xóa / hủy slot
    UI->>R: GPM.data.meetings.remove(s.id) → DELETE /api/meeting-slots/{id}
    R->>DB: SELECT meeting_slots WHERE id = ? FOR UPDATE
    alt Slot đang AVAILABLE (trống)
      R->>DB: DELETE FROM meeting_slots WHERE id = ? + COMMIT
      R-->>UI: 204 No Content
    else Slot đang BOOKED (đã có nhóm đặt)
      R->>DB: UPDATE meeting_slots SET status = 'CANCELLED'
      R->>BUS: publish(DomainEvent("MEETING_CANCELLED", member_ids))
      BUS->>DB: INSERT INTO notifications + COMMIT
      R-->>UI: 200 OK MeetingSlotOut
    end
  end
  UI->>UI: load({keepScroll: true}) + GPM.toast(...)
```

## Giả định / Câu hỏi mở

1. **Chống đặt trùng đồng thời (`SELECT ... FOR UPDATE`):** Khi hai nhóm bấm đặt cùng một slot `AVAILABLE` tại cùng thời điểm, khóa dòng trên `meeting_slots` kết hợp với khóa duy nhất `(lecturer_id, start_at)` đảm bảo chỉ một giao dịch thành công; nhóm còn lại nhận `409` và giao diện tự tải lại lịch tuần.
2. **Bảo vệ quyền riêng tư giữa các nhóm:** Với người dùng vai trò `STUDENT`, endpoint `GET /api/meeting-slots` xóa trắng các trường nhạy cảm (`project_id`, `topic_title`, `booked_by`, `booked_by_name`, `meeting_link`, `agenda`) đối với mọi slot do nhóm khác đặt, chỉ hiển thị trạng thái *"Nhóm khác đã đặt"*.
3. **Tái sử dụng dòng `CANCELLED` (Q13):** Vì bảng `meeting_slots` có ràng buộc `UNIQUE uq_slots_lecturer_start (lecturer_id, start_at)`, khi giảng viên mở lại đúng khung giờ đã từng hủy (`CANCELLED`), `_upsert_available_slot()` cập nhật tái sử dụng bản ghi cũ thay vì `INSERT` gây lỗi trùng khóa.
