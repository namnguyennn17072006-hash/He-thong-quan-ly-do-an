/*
  S4.3 — Lịch họp với GVHD
  - GVHD (vai trò Giảng viên): mở khung giờ (hệ thống chia slot 30 phút), xem ai đã đặt, huỷ lịch / xoá slot trống
  - Sinh viên: xem slot của GVHD nhóm mình theo tuần, đặt 1 slot (tối đa 1 lịch sắp diễn ra — Q14),
    huỷ khi còn ≥ 24 giờ (Q3)
  Địa chỉ #w=YYYY-MM-DD mở thẳng tuần chứa ngày đó (dùng cho link từ thông báo).
*/
(function () {
    const me = GPM.mountShell({ active: "meetings", title: "Lịch họp" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;
    const role = me.roles[0];
    const isLecturer = role === "LECTURER";

    const content = document.getElementById("content");
    const DAY = 24 * 60 * 60 * 1000;
    const DAY_NAMES = ["Chủ nhật", "Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy"];

    let weekStart = mondayOf(fromHash() || new Date());
    let data = null;    // {me_id, cancel_min_hours, lecturer, project, upcoming, slots}
    let rooms = null;   // tải khi mở form lần đầu

    /* ---------- Ngày giờ ---------- */
    const pad = (n) => String(n).padStart(2, "0");
    const ymd = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
    const hm = (value) => { const d = GPM.toDate(value); return `${pad(d.getHours())}:${pad(d.getMinutes())}`; };
    const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };

    function mondayOf(date) {
        const d = new Date(date);
        d.setHours(0, 0, 0, 0);
        d.setDate(d.getDate() - ((d.getDay() + 6) % 7));
        return d;
    }

    function fromHash() {
        const m = location.hash.match(/w=(\d{4}-\d{2}-\d{2})/);
        return m ? GPM.toDate(m[1]) : null;
    }

    /** "Thứ năm, 14/12 · 15:00–15:30" */
    function whenText(s) {
        const d = GPM.toDate(s.start_at);
        return `${DAY_NAMES[d.getDay()]}, ${pad(d.getDate())}/${pad(d.getMonth() + 1)} · ${hm(s.start_at)}–${hm(s.end_at)}`;
    }

    /** "còn 3 ngày", "còn 5 giờ" */
    function untilText(value) {
        const ms = GPM.toDate(value) - new Date();
        if (ms <= 0) return "";
        const hours = Math.floor(ms / 3600000);
        if (hours < 1) return `còn ${Math.max(1, Math.round(ms / 60000))} phút`;
        if (hours < 24) return `còn ${hours} giờ`;
        return `còn ${Math.floor(hours / 24)} ngày`;
    }

    /* ---------- Tải dữ liệu ---------- */
    async function load({ keepScroll = false } = {}) {
        const y = window.scrollY;
        if (!keepScroll) content.innerHTML = ui.loading(6);
        try {
            data = await GPM.data.meetings.week(ymd(weekStart), ymd(addDays(weekStart, 6)));
        } catch (err) {
            content.innerHTML = ui.errorBox(err);
            return;
        }
        render();
        if (keepScroll) window.scrollTo(0, y);
    }

    function goWeek(date) {
        weekStart = mondayOf(date);
        history.replaceState(null, "", `${location.pathname}${location.search}#w=${ymd(weekStart)}`);
        load({ keepScroll: true });
    }

    /* ---------- Vẽ ---------- */
    function render() {
        const sub = document.getElementById("subtitle");
        if (isLecturer) {
            sub.textContent = "Mở khung giờ rảnh, hệ thống chia thành các slot 30 phút để các nhóm bạn hướng dẫn tự đặt.";
        } else if (data.lecturer) {
            sub.textContent = `Đặt lịch họp với giảng viên hướng dẫn ${data.lecturer.full_name}.`;
        }
        if (!isLecturer && !data.project) {
            content.innerHTML = `<section class="empty">${icon("calendarClock")}<h3>Bạn chưa có nhóm đồ án</h3>
                <p>Khi được giảng viên nhận vào đề tài, bạn đặt lịch họp với giảng viên hướng dẫn ở đây. <a class="link" href="${GPM.pageHref("registration")}">Xem nguyện vọng của bạn</a>.</p></section>`;
            return;
        }
        content.innerHTML = `
            ${upcomingHtml()}
            ${noticeHtml()}
            ${weekBarHtml()}
            ${legendHtml()}
            ${weekHtml()}`;
    }

    function noticeHtml() {
        if (isLecturer) return "";
        const h = data.cancel_min_hours;
        return `<div class="callout callout-info">${icon("info")}<div class="callout-body"><p>Mỗi nhóm giữ tối đa 1 lịch họp sắp diễn ra. Huỷ được khi còn ít nhất ${h} giờ trước giờ họp; sát giờ hơn thì liên hệ giảng viên.</p></div></div>`;
    }

    function upcomingHtml() {
        const list = data.upcoming;
        if (isLecturer) {
            if (!list.length) return "";
            const shown = list.slice(0, 5);
            return `<section class="upcoming" aria-labelledby="up-title">
                <h2 class="upcoming-title" id="up-title">Lịch đã đặt sắp tới</h2>
                <div class="upcoming-list">${shown.map(meetCardHtml).join("")}</div>
                ${list.length > shown.length ? `<p class="hint">Và ${list.length - shown.length} lịch khác.</p>` : ""}
            </section>`;
        }
        return `<section class="upcoming" aria-labelledby="up-title">
            <h2 class="upcoming-title" id="up-title">Lịch họp sắp tới của nhóm</h2>
            ${list.length ? `<div class="upcoming-list">${list.map(meetCardHtml).join("")}</div>`
                : `<p class="muted">Nhóm chưa đặt lịch nào. Chọn một slot <strong>trống</strong> trong lịch tuần bên dưới.</p>`}
        </section>`;
    }

    function placeHtml(s, { withLink = true } = {}) {
        if (s.mode === "OFFLINE") return `<span>${icon("users")}Trực tiếp · ${esc(s.room ? s.room.name || s.room.code : "chưa chọn phòng")}</span>`;
        if (withLink && s.meeting_link) {
            return `<a class="link" href="${esc(s.meeting_link)}" target="_blank" rel="noopener noreferrer">${icon("link")}Online · Vào phòng họp</a>`;
        }
        return `<span>${icon("link")}Online</span>`;
    }

    function meetCardHtml(s) {
        const who = isLecturer && s.project
            ? `<span>${icon("users")}${esc(s.project.topic_title)}</span>`
            : (s.booked_by ? `<span>${icon("user")}Đặt bởi ${esc(s.booked_by.full_name)}</span>` : "");
        return `<article class="meet-card">
            <div>
                <p class="meet-when">${esc(whenText(s))} <span class="muted text-sm">· ${esc(untilText(s.start_at))}</span></p>
                <div class="meet-meta">
                    ${placeHtml(s)}
                    ${who}
                    ${s.agenda ? `<span>${icon("fileText")}${esc(s.agenda)}</span>` : ""}
                </div>
            </div>
            <div class="meet-side">${cancelControl(s)}</div>
        </article>`;
    }

    /** Nút huỷ (GV, hoặc SV còn ≥ 24 giờ); mờ kèm lý do nếu SV không huỷ được (C8) */
    function cancelControl(s) {
        if (s.can_cancel) return `<button type="button" class="btn btn-secondary btn-sm" data-cancel="${s.id}">${icon("x", "icon-sm")}Huỷ lịch</button>`;
        if (s.block_reason && s.status === "BOOKED") {
            return `<button type="button" class="btn btn-secondary btn-sm" disabled aria-describedby="why-${s.id}">${icon("x", "icon-sm")}Huỷ lịch</button>
                <p class="hint" id="why-${s.id}">${esc(s.block_reason)}</p>`;
        }
        return "";
    }

    function weekBarHtml() {
        const end = addDays(weekStart, 6);
        const thisWeek = ymd(mondayOf(new Date())) === ymd(weekStart);
        return `<div class="week-bar">
            <div class="week-nav" role="group" aria-label="Chọn tuần">
                <button type="button" class="btn btn-ghost btn-icon btn-sm" id="prev-week" aria-label="Tuần trước">${icon("chevronRight", "icon-sm flip")}</button>
                <span class="week-label" aria-live="polite">${GPM.fmtRange(weekStart, end)}</span>
                <button type="button" class="btn btn-ghost btn-icon btn-sm" id="next-week" aria-label="Tuần sau">${icon("chevronRight", "icon-sm")}</button>
            </div>
            ${thisWeek ? "" : '<button type="button" class="btn btn-secondary btn-sm" id="this-week">Tuần này</button>'}
            ${isLecturer ? `<div class="toolbar-end"><button type="button" class="btn btn-sm" id="open-slots">${icon("plus", "icon-sm")}Mở khung giờ</button></div>` : ""}
        </div>`;
    }

    function legendHtml() {
        const items = isLecturer
            ? [["is-free", "Trống"], ["is-mine", "Đã có nhóm đặt"], ["is-cancelled", "Đã huỷ"]]
            : [["is-free", "Trống"], ["is-mine", "Nhóm bạn đã đặt"], ["is-taken", "Nhóm khác đã đặt"], ["is-cancelled", "Đã huỷ"]];
        return `<div class="legend" aria-label="Chú thích màu">${items.map(([c, l]) => `<span><i class="${c}"></i>${l}</span>`).join("")}</div>`;
    }

    function slotClass(s) {
        if (s.status === "AVAILABLE") return "is-free";
        if (s.status === "CANCELLED") return "is-cancelled";
        return s.is_mine ? "is-mine" : "is-taken";
    }

    function slotSub(s) {
        if (s.status === "CANCELLED") return "Đã huỷ";
        if (s.status === "BOOKED") {
            if (isLecturer) return s.project ? s.project.topic_title : "Đã có nhóm đặt";
            return s.is_mine ? "Nhóm bạn" : "Nhóm khác đã đặt";
        }
        return s.mode === "OFFLINE" ? (s.room ? s.room.code : "Trực tiếp") : "Online";
    }

    function weekHtml() {
        const today = ymd(new Date());
        const days = [];
        for (let i = 0; i < 7; i += 1) {
            const d = addDays(weekStart, i);
            const key = ymd(d);
            const list = data.slots.filter((s) => s.start_at.slice(0, 10) === key);
            const past = key < today;
            days.push(`<section class="day${key === today ? " is-today" : ""}${past ? " is-past" : ""}" aria-label="${DAY_NAMES[d.getDay()]} ${GPM.fmtDate(d)}">
                <header class="day-head"><span class="day-name">${DAY_NAMES[d.getDay()]}</span><span class="day-date num">${pad(d.getDate())}/${pad(d.getMonth() + 1)}</span></header>
                <div class="day-body">${list.length ? list.map(slotHtml).join("") : '<p class="day-empty">Không có slot</p>'}</div>
            </section>`);
        }
        const empty = !data.slots.length
            ? `<p class="hint">${isLecturer ? "Tuần này bạn chưa mở khung giờ nào. Bấm Mở khung giờ để các nhóm đặt lịch." : "Giảng viên chưa mở khung giờ nào trong tuần này. Xem tuần sau hoặc liên hệ giảng viên."}</p>`
            : "";
        return `${empty}<div class="week">${days.join("")}</div>`;
    }

    function slotHtml(s) {
        const past = GPM.toDate(s.start_at) <= new Date();
        const label = `${hm(s.start_at)}–${hm(s.end_at)}, ${slotSub(s)}${past ? ", đã qua" : ""}`;
        return `<button type="button" class="slot ${slotClass(s)}${past ? " is-past" : ""}" data-slot="${s.id}" aria-label="${esc(label)}">
            <span class="slot-time">${icon(s.mode === "OFFLINE" ? "users" : "link")}${hm(s.start_at)}–${hm(s.end_at)}</span>
            <span class="slot-sub">${esc(slotSub(s))}</span>
        </button>`;
    }

    /* ---------- Chi tiết một slot ---------- */
    function openSlot(s) {
        const hideLink = !isLecturer && s.status === "BOOKED" && !s.is_mine;
        const rows = [
            `<span class="prop"><span class="prop-label">Trạng thái</span> ${GPM.badge(GPM.SLOT_STATUS, s.status)}</span>`,
            `<span class="prop">${placeHtml(s, { withLink: !hideLink })}</span>`,
            s.agenda ? `<span class="prop"><span class="prop-label">Nội dung</span> ${esc(s.agenda)}</span>` : "",
            s.project ? `<span class="prop"><span class="prop-label">Nhóm</span> ${esc(s.project.topic_title)} (${esc(s.project.members.map((m) => m.full_name).join(", "))})</span>` : "",
            s.booked_by ? `<span class="prop"><span class="prop-label">Người đặt</span> ${esc(s.booked_by.full_name)} lúc <span class="num">${GPM.fmtDateTime(s.booked_at)}</span></span>` : "",
        ].filter(Boolean);
        const reason = s.block_reason ? `<p class="hint">${esc(s.block_reason)}</p>` : "";
        const actions = [{ label: "Đóng", variant: "secondary" }];
        if (s.can_book) actions.push({ label: "Đặt slot này", onClick: (close, btn) => book(s, close, btn) });
        if (s.can_cancel) actions.push({ label: "Huỷ lịch", variant: "danger", onClick: (close) => { close(); cancel(s); } });
        if (s.can_delete) actions.push({ label: "Xoá slot", variant: "danger", onClick: (close) => { close(); remove(s); } });
        GPM.openModal({
            title: whenText(s),
            body: `<div class="slot-detail">
                <div class="props">${rows.join("")}</div>
                ${s.can_book && GPM.toDate(s.start_at) - new Date() < data.cancel_min_hours * 3600000
                    ? `<div class="callout callout-warning">${icon("alert")}<div class="callout-body"><p>Slot này còn dưới ${data.cancel_min_hours} giờ: đặt xong nhóm không tự huỷ được, muốn huỷ phải liên hệ giảng viên.</p></div></div>` : ""}
                ${s.can_book ? `<p class="hint">Giảng viên ${esc(data.lecturer ? data.lecturer.full_name : "")} và các bạn trong nhóm sẽ nhận được thông báo.</p>` : ""}
                ${reason}
            </div>`,
            actions,
        });
    }

    /* ---------- Đặt / huỷ / xoá ---------- */
    async function book(s, close, btn) {
        GPM.busy(btn, true);
        try {
            await GPM.data.meetings.book(s.id);
            close();
            GPM.toast(`Đã đặt lịch ${whenText(s)}`);
        } catch (err) {
            close();
            // Slot vừa bị nhóm khác đặt (C7): báo rồi tải lại lịch
            GPM.toast(err.message, "danger", 6000);
        }
        load({ keepScroll: true });
    }

    async function cancel(s) {
        const msg = isLecturer
            ? `Huỷ lịch ${whenText(s)}${s.project ? ` của nhóm "${s.project.topic_title}"` : ""}. Nhóm sẽ nhận được thông báo; slot chuyển sang Đã huỷ.`
            : `Huỷ lịch ${whenText(s)}. Giảng viên sẽ nhận được thông báo; slot trở lại trống cho nhóm khác đặt.`;
        const ok = await GPM.confirm({ title: "Huỷ lịch họp?", message: msg, confirmLabel: "Huỷ lịch", danger: true });
        if (!ok) return;
        try {
            await GPM.data.meetings.cancel(s.id);
            GPM.toast("Đã huỷ lịch họp");
        } catch (err) {
            GPM.toast(err.message, "danger", 6000);
        }
        load({ keepScroll: true });
    }

    async function remove(s) {
        const ok = await GPM.confirm({ title: "Xoá slot?", message: `Xoá slot ${whenText(s)}. Chưa nhóm nào đặt slot này.`, confirmLabel: "Xoá slot", danger: true });
        if (!ok) return;
        try {
            await GPM.data.meetings.remove(s.id);
            GPM.toast("Đã xoá slot");
        } catch (err) {
            GPM.toast(err.message, "danger", 6000);
        }
        load({ keepScroll: true });
    }

    /* ---------- GV mở khung giờ ---------- */
    async function openSlotsForm() {
        if (!rooms) {
            try { rooms = await GPM.data.meetings.rooms(); } catch (err) { GPM.toast(err.message, "danger", 6000); return; }
        }
        const tomorrow = addDays(new Date(), 1);
        // Gợi ý lại link họp gần nhất của GV
        const lastLink = [...data.slots, ...data.upcoming].map((s) => s.meeting_link).filter(Boolean).pop() || "";
        const close = GPM.openModal({
            title: "Mở khung giờ họp",
            size: "lg",
            body: `<form class="form-stack" id="slots-form" novalidate>
                <p class="hint">Hệ thống chia khung giờ thành các slot 30 phút liên tiếp; phần lẻ dưới 30 phút bị bỏ. Mỗi slot một nhóm đặt.</p>
                <div class="form-grid">
                    <div class="field">
                        <label class="label" for="sl-date">Ngày <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" type="date" id="sl-date" name="date" min="${ymd(new Date())}" value="${ymd(tomorrow)}">
                    </div>
                    <div class="field">
                        <label class="label" for="sl-start">Từ <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" type="time" id="sl-start" name="start_time" step="1800" value="14:00">
                    </div>
                    <div class="field">
                        <label class="label" for="sl-end">Đến <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" type="time" id="sl-end" name="end_time" step="1800" value="16:00">
                    </div>
                </div>
                <fieldset class="field">
                    <legend class="label">Hình thức</legend>
                    <div class="choice-group">
                        <label class="choice"><input type="radio" name="mode" value="ONLINE" checked> Online</label>
                        <label class="choice"><input type="radio" name="mode" value="OFFLINE"> Trực tiếp</label>
                    </div>
                </fieldset>
                <div class="field" id="sl-link-field">
                    <label class="label" for="sl-link">Link họp <span class="required" aria-hidden="true">*</span></label>
                    <input class="input" type="url" id="sl-link" name="meeting_link" maxlength="500" value="${esc(lastLink)}" placeholder="https://meet.google.com/… hoặc link Teams">
                    <p class="hint">Tạo phòng trên Google Meet / Teams rồi dán link vào đây.</p>
                </div>
                <div class="field" id="sl-room-field" hidden>
                    <label class="label" for="sl-room">Phòng <span class="required" aria-hidden="true">*</span></label>
                    <select class="select" id="sl-room" name="room_id">
                        <option value="">Chọn phòng</option>
                        ${rooms.map((r) => `<option value="${r.id}">${esc(r.name || r.code)}${r.capacity ? ` · ${r.capacity} chỗ` : ""}</option>`).join("")}
                    </select>
                </div>
                <div class="field">
                    <label class="label" for="sl-agenda">Nội dung dự kiến</label>
                    <input class="input" id="sl-agenda" name="agenda" maxlength="500" placeholder="Ví dụ: Trao đổi tiến độ tuần 11">
                </div>
                <div><p class="label">Sẽ tạo</p><div class="slot-preview" id="sl-preview"></div></div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: "Mở khung giờ", onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("slots-form");
        const f = form.elements;

        const toMin = (t) => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };
        const fromMin = (min) => `${pad(Math.floor(min / 60))}:${pad(min % 60)}`;

        /** Các slot sẽ tạo; đánh dấu slot đã qua / trùng với slot đang thấy */
        function plan() {
            if (!f.date.value || !f.start_time.value || !f.end_time.value) return [];
            const out = [];
            const known = new Set(data.slots.filter((s) => s.status !== "CANCELLED").map((s) => s.start_at.slice(0, 16)));
            for (let m = toMin(f.start_time.value); m + 30 <= toMin(f.end_time.value); m += 30) {
                const start = `${f.date.value}T${fromMin(m)}`;
                let skip = "";
                if (GPM.toDate(`${start}:00`) <= new Date()) skip = "đã qua";
                else if (known.has(start)) skip = "đã có slot";
                out.push({ time: fromMin(m), end: fromMin(m + 30), skip });
            }
            return out;
        }

        function refresh() {
            const online = f.mode.value === "ONLINE";
            document.getElementById("sl-link-field").hidden = !online;
            document.getElementById("sl-room-field").hidden = online;
            const items = plan();
            const ok = items.filter((x) => !x.skip).length;
            document.getElementById("sl-preview").innerHTML = items.length
                ? `${items.map((x) => `<span class="tag${x.skip ? " is-skip" : ""}" title="${x.skip ? `Bỏ qua: ${x.skip}` : ""}">${x.time}–${x.end}</span>`).join("")}
                   <span class="hint">${ok} slot${items.length > ok ? `, bỏ qua ${items.length - ok} (đã qua hoặc đã có slot)` : ""}</span>`
                : '<span class="hint">Chọn khung giờ dài ít nhất 30 phút.</span>';
        }
        form.addEventListener("input", refresh);
        form.addEventListener("change", refresh);
        refresh();

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const online = f.mode.value === "ONLINE";
            const link = f.meeting_link.value.trim();
            let bad = null;
            if (!f.date.value) { GPM.setFieldError(f.date, "Chọn ngày"); bad = f.date; }
            if (!f.start_time.value) { GPM.setFieldError(f.start_time, "Chọn giờ bắt đầu"); bad = bad || f.start_time; }
            if (!f.end_time.value) { GPM.setFieldError(f.end_time, "Chọn giờ kết thúc"); bad = bad || f.end_time; }
            else if (f.start_time.value && toMin(f.end_time.value) - toMin(f.start_time.value) < 30) { GPM.setFieldError(f.end_time, "Khung giờ cần dài ít nhất 30 phút"); bad = bad || f.end_time; }
            if (online && !/^https?:\/\/\S+\.\S+/i.test(link)) { GPM.setFieldError(f.meeting_link, "Nhập link bắt đầu bằng http:// hoặc https://"); bad = bad || f.meeting_link; }
            if (!online && !f.room_id.value) { GPM.setFieldError(f.room_id, "Chọn phòng họp"); bad = bad || f.room_id; }
            if (!bad && !plan().some((x) => !x.skip)) { GPM.formError(form, "Không có slot nào tạo được: các giờ này đã qua hoặc đã có slot."); return; }
            if (bad) { bad.focus(); return; }

            const btn = document.querySelector(".modal-footer .btn:last-child");
            GPM.busy(btn, true);
            try {
                const res = await GPM.data.meetings.open({
                    date: f.date.value,
                    start_time: f.start_time.value,
                    end_time: f.end_time.value,
                    mode: f.mode.value,
                    meeting_link: online ? link : null,
                    room_id: online ? null : Number(f.room_id.value),
                    agenda: f.agenda.value.trim() || null,
                });
                if (!res.created.length) {
                    GPM.busy(btn, false);
                    GPM.formError(form, `Không tạo được slot nào: ${res.skipped.map((x) => `${hm(x.start_at)} ${x.reason}`).join(", ")}.`);
                    return;
                }
                close();
                const skipped = res.skipped.length ? ` Bỏ qua: ${res.skipped.map((x) => `đã có slot lúc ${hm(x.start_at)}`).join(", ")}.` : "";
                GPM.toast(`Đã mở ${res.created.length} slot.${skipped}`, res.skipped.length ? "info" : "success", 6000);
                goWeek(GPM.toDate(f.date.value));
            } catch (err) {
                GPM.busy(btn, false);
                GPM.formError(form, err.message);
            }
        });
    }

    /* ---------- Sự kiện ---------- */
    content.addEventListener("click", (e) => {
        const btn = e.target.closest("button");
        if (!btn) return;
        if (btn.id === "prev-week") goWeek(addDays(weekStart, -7));
        else if (btn.id === "next-week") goWeek(addDays(weekStart, 7));
        else if (btn.id === "this-week") goWeek(new Date());
        else if (btn.id === "open-slots") openSlotsForm();
        else if (btn.dataset.slot) openSlot(data.slots.find((s) => s.id === Number(btn.dataset.slot)));
        else if (btn.dataset.cancel) {
            const id = Number(btn.dataset.cancel);
            cancel(data.upcoming.find((s) => s.id === id) || data.slots.find((s) => s.id === id));
        }
    });

    load();
})();
