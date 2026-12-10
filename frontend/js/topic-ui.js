/*
  Phần giao diện dùng chung cho các trang Sprint 3 (đề tài, nguyện vọng).
  GPM.topicUI.windowCallout(...) · lecturerName(...) · slots(...) · reviewList(...) · loading() · errorBox(...)
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});
    const { esc, icon } = GPM;
    const DAY = 24 * 60 * 60 * 1000;

    function daysLeft(value) {
        return Math.max(0, Math.ceil((GPM.toDate(value) - new Date()) / DAY));
    }

    /**
     * Khối báo mốc thời gian.
     * win: {start_at, end_at, state} | null · text: {name, open, upcoming, closed, missing}
     */
    function windowCallout(win, text) {
        if (!win) {
            return `<div class="callout callout-warning window-callout">${icon("alert")}<div class="callout-body">
                <p><strong>Đợt đồ án chưa đặt mốc ${esc(text.name)}.</strong> ${esc(text.missing || "Liên hệ giáo vụ khoa.")}</p></div></div>`;
        }
        const range = `${GPM.fmtDateTime(win.start_at)} – ${GPM.fmtDateTime(win.end_at)}`;
        if (win.state === "open") {
            const left = daysLeft(win.end_at);
            return `<div class="callout callout-success window-callout">${icon("clock")}<div class="callout-body">
                <p><strong>${esc(text.open)}</strong> Hạn chót ${GPM.fmtDateTime(win.end_at)}
                ${left <= 1 ? "(<strong>hôm nay hoặc ngày mai</strong>)" : `(còn ${left} ngày)`}.</p></div></div>`;
        }
        if (win.state === "upcoming") {
            return `<div class="callout callout-info window-callout">${icon("calendar")}<div class="callout-body">
                <p><strong>${esc(text.upcoming)}</strong> Mốc ${esc(text.name)}: <span class="num">${range}</span>.</p></div></div>`;
        }
        return `<div class="callout window-callout">${icon("lock")}<div class="callout-body">
            <p><strong>${esc(text.closed)}</strong> Mốc ${esc(text.name)} đã kết thúc (<span class="num">${range}</span>).</p></div></div>`;
    }

    /** "TS. Trần Vĩnh Đức" */
    function lecturerName(lecturer) {
        return `${lecturer.academic_title ? `${lecturer.academic_title}. ` : ""}${lecturer.full_name}`;
    }

    /** Số chỗ: "1 / 2 sinh viên" + nhãn "Đã đủ" */
    function slots(topic) {
        const full = topic.is_full;
        return `<span class="slots${full ? " is-full" : ""}">
            <span class="num">${topic.approved_count} / ${topic.max_students}</span> <span class="slots-unit">sinh viên</span>
        </span>${full ? ' <span class="badge">Đã đủ</span>' : ""}`;
    }

    /** Lịch sử duyệt đề tài (mới nhất trước) */
    function reviewList(reviews) {
        if (!reviews || !reviews.length) return '<p class="muted text-sm">Chưa có lượt duyệt nào.</p>';
        return `<ol class="review-list">${reviews.map((r) => `<li>
            <div class="review-head">${GPM.badge(GPM.REVIEW_DECISION, r.decision)}
                <span class="text-sm muted">${esc(r.reviewer_name)} · <time class="num" datetime="${esc(r.created_at)}">${GPM.fmtDateTime(r.created_at)}</time></span></div>
            ${r.note ? `<p class="review-note">${esc(r.note)}</p>` : ""}
        </li>`).join("")}</ol>`;
    }

    /** Mô tả dài: hiện 3 dòng, nút "Xem thêm" mở toàn bộ (gắn bằng bindExpanders) */
    function description(text, id) {
        return `<p class="topic-desc" id="desc-${id}">${esc(text)}</p>
            <button type="button" class="link-btn" data-expand="desc-${id}" aria-expanded="false" aria-controls="desc-${id}" hidden>Xem thêm</button>`;
    }

    /** Hiện nút "Xem thêm" cho mô tả bị cắt; bấm để mở / thu gọn. Gọi lại sau mỗi lần vẽ. */
    function bindExpanders(root) {
        root.querySelectorAll("[data-expand]").forEach((btn) => {
            const p = document.getElementById(btn.dataset.expand);
            if (!p) return;
            btn.hidden = p.scrollHeight <= p.clientHeight + 2 && !p.classList.contains("is-open");
            if (btn.dataset.bound) return;
            btn.dataset.bound = "1";
            btn.addEventListener("click", () => {
                const open = p.classList.toggle("is-open");
                btn.setAttribute("aria-expanded", String(open));
                btn.textContent = open ? "Thu gọn" : "Xem thêm";
            });
        });
    }

    function loading(rows = 4) {
        return `<section class="stack" aria-busy="true" aria-label="Đang tải">${'<span class="skeleton"></span>'.repeat(rows)}</section>`;
    }

    function errorBox(err) {
        return `<div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div>`;
    }

    /** Ô nhập nhiều dòng có đếm ký tự: gắn vào <textarea data-count="id-đếm"> */
    function bindCounters(root) {
        root.querySelectorAll("textarea[data-count]").forEach((ta) => {
            const out = document.getElementById(ta.dataset.count);
            const update = () => { out.textContent = `${ta.value.length} / ${ta.maxLength}`; };
            ta.addEventListener("input", update);
            update();
        });
    }

    /**
     * Tìm đề tài: không phân biệt dấu, mọi từ phải có mặt (ở bất kỳ trường nào).
     * Trả null nếu ô tìm trống; ngược lại {tokens, score(topic)} — score 0 = không khớp,
     * càng cao càng liên quan: khớp tên đề tài > tên giảng viên > kỹ năng / chuyên môn > mô tả.
     */
    function matcher(query) {
        const q = GPM.normalize(String(query || "").trim()).replace(/\s+/g, " ");
        if (!q) return null;
        const tokens = q.split(" ");
        const n = (s) => GPM.normalize(s || "");
        const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        // Khớp ở đầu một từ: "ao" khớp "ảo" nhưng không khớp "tạo"
        const atWord = (text, needle) => new RegExp(`(^|[^a-z0-9])${reEsc(needle)}`).test(text);
        return {
            tokens,
            score(t) {
                const title = n(t.title);
                const lecturer = n(t.lecturer.full_name);
                const skills = n(t.required_skills);
                const expertise = n(t.lecturer.expertise);
                const desc = n(t.description);
                const all = `${title} ${lecturer} ${skills} ${expertise} ${desc}`;
                if (!tokens.every((tok) => all.includes(tok))) return 0;
                if (title.startsWith(q)) return 100;
                if (atWord(title, q)) return 90;
                if (title.includes(q)) return 80;
                if (tokens.every((tok) => atWord(title, tok))) return 70;
                if (atWord(lecturer, q)) return 60;
                if (tokens.every((tok) => title.includes(tok))) return 50;
                if (skills.includes(q) || expertise.includes(q)) return 40;
                if (desc.includes(q)) return 20;
                return 10;
            },
        };
    }

    /** Escape văn bản rồi bọc <mark> quanh phần khớp từ khoá (không phân biệt dấu). */
    function highlight(text, tokens) {
        const chars = [...String(text ?? "")];
        const useful = (tokens || []).filter((t) => t.length >= 2);
        if (!useful.length) return esc(chars.join(""));
        // Chuỗi đã bỏ dấu + vị trí ký tự gốc tương ứng, để tô đúng chữ có dấu
        let norm = "";
        const map = [];
        chars.forEach((ch, i) => {
            for (const c of GPM.normalize(ch)) { norm += c; map.push(i); }
        });
        const marked = new Array(chars.length).fill(false);
        const mark = (needle, wordStart) => {
            let from = 0;
            let idx;
            while ((idx = norm.indexOf(needle, from)) !== -1) {
                // Từ đơn chỉ tô khi ở đầu một từ: tìm "ao" không tô chữ "giáo"
                if (!wordStart || idx === 0 || !/[a-z0-9]/.test(norm[idx - 1])) {
                    for (let k = idx; k < idx + needle.length; k += 1) marked[map[k]] = true;
                }
                from = idx + needle.length;
            }
        };
        // Cả cụm từ khoá có mặt thì chỉ tô cụm đó; không thì tô từng từ
        const phrase = (tokens || []).join(" ");
        if (phrase.length >= 2 && norm.includes(phrase)) mark(phrase, false);
        else useful.forEach((tok) => mark(tok, true));
        let out = "";
        let open = false;
        chars.forEach((ch, i) => {
            if (marked[i] !== open) { out += marked[i] ? "<mark>" : "</mark>"; open = marked[i]; }
            out += esc(ch);
        });
        return open ? `${out}</mark>` : out;
    }

    GPM.topicUI = { windowCallout, lecturerName, slots, reviewList, description, bindExpanders, loading, errorBox, bindCounters, daysLeft, matcher, highlight };

    /*
      Bản nháp nguyện vọng của sinh viên ("giỏ"): chọn đề tài ở trang Danh sách đề tài, xem lại & gửi ở
      trang Đăng ký nguyện vọng. Lưu trên trình duyệt theo tài khoản + đợt; giảng viên chỉ thấy khi gửi.
      Danh sách: [{topic_id, message}] theo thứ tự NV1..NV3. Bản nháp trùng bản đã gửi thì xoá luôn.
    */
    const MAX_PREFS = 3;
    const draftKey = (email, periodId) => `gpm_pref_draft:${email}:${periodId}`;
    const clean = (list) => (list || [])
        .filter((p) => p && Number.isInteger(p.topic_id))
        .slice(0, MAX_PREFS)
        .map((p) => ({ topic_id: p.topic_id, message: String(p.message || "") }));

    GPM.prefDraft = {
        MAX: MAX_PREFS,
        /** Nguyện vọng đang chờ duyệt (bản đã gửi) theo thứ tự NV */
        submitted(registrations) {
            return registrations.filter((r) => r.status === "PENDING")
                .sort((a, b) => a.preference_rank - b.preference_rank)
                .map((r) => ({ topic_id: r.topic_id, message: r.message || "" }));
        },
        same(a, b) {
            return a.length === b.length
                && a.every((p, i) => p.topic_id === b[i].topic_id && p.message.trim() === (b[i].message || "").trim());
        },
        /** Bản nháp đang lưu, hoặc null nếu không có */
        load(email, periodId) {
            try {
                const raw = JSON.parse(localStorage.getItem(draftKey(email, periodId)) || "null");
                return Array.isArray(raw) ? clean(raw) : null;
            } catch { return null; }
        },
        /** Lưu bản nháp; trùng bản đã gửi thì xoá. Trả về true nếu còn thay đổi chưa gửi. */
        save(email, periodId, list, submitted) {
            const value = clean(list);
            const dirty = !this.same(value, submitted);
            try {
                if (dirty) localStorage.setItem(draftKey(email, periodId), JSON.stringify(value));
                else localStorage.removeItem(draftKey(email, periodId));
            } catch { /* trình duyệt chặn lưu trữ: bản nháp chỉ còn trong trang đang mở */ }
            return dirty;
        },
        clear(email, periodId) {
            try { localStorage.removeItem(draftKey(email, periodId)); } catch { /* bỏ qua */ }
        },
        /** Bản nháp nếu có, không thì bản đã gửi */
        current(email, periodId, submitted) {
            return this.load(email, periodId) || submitted.map((p) => ({ ...p }));
        },
    };
})();
