/*
  Phần giao diện dùng chung cho các trang Sprint 5 (hội đồng, lịch bảo vệ, chấm điểm).
  GPM.defenseUI.when(...) · memberLine(...) · students(...) · openScores(councilId, {onChange})
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});
    const { esc, icon } = GPM;
    const pad = (n) => String(n).padStart(2, "0");

    /** "08:00" */
    function hm(value) {
        const d = GPM.toDate(value);
        return d ? `${pad(d.getHours())}:${pad(d.getMinutes())}` : "—";
    }

    /** "06/01/2027 · 08:00–11:40" */
    function when(start, end) {
        return `${GPM.fmtDate(start)} · ${hm(start)}–${hm(end)}`;
    }

    /** "Chủ tịch: A · Thư ký: B · Ủy viên: C, D" */
    function memberLine(members) {
        const by = (role) => members.filter((m) => m.role === role).map((m) => esc(m.full_name)).join(", ");
        return ["CHAIR", "SECRETARY", "MEMBER"]
            .map((r) => (by(r) ? `<span class="prop"><span class="prop-label">${GPM.COUNCIL_ROLE[r]}</span> ${by(r)}</span>` : ""))
            .join("");
    }

    function students(list) {
        return list.map((s) => `${esc(s.full_name)} <span class="cell-sub num">${esc(s.student_code || "")}</span>`).join("<br>");
    }

    const score = (v) => (v === null || v === undefined ? '<span class="muted">—</span>' : `<span class="num">${Number(v).toFixed(2).replace(/0$/, "")}</span>`);

    function sheetCell(sheet) {
        if (sheet.submitted) return score(sheet.score);
        return `<span class="muted text-sm">${sheet.status === "DRAFT" ? "Đang nháp" : "Chưa chấm"}</span>`;
    }

    function scoresTable(data) {
        if (!data.rows.length) {
            return `<div class="empty">${icon("inbox")}<h3>Chưa có bảng điểm</h3><p>Bảng điểm có khi hội đồng đã chốt lịch.</p></div>`;
        }
        return `<div class="table-wrap"><table class="table table-stack scores-table">
            <thead><tr><th scope="col">#</th><th scope="col">Sinh viên</th><th scope="col">Hướng dẫn</th><th scope="col">Phản biện</th>
                <th scope="col">Bảo vệ</th><th scope="col">Điểm đồ án</th></tr></thead>
            <tbody>${data.rows.map((r) => `<tr>
                <td class="num">${r.order_no}</td>
                <td><div class="cell-main">${esc(r.student_name)}</div><div class="cell-sub">${esc(r.topic_title)}</div></td>
                <td data-label="Hướng dẫn">${sheetCell(r.advisor)}<div class="cell-sub">${esc(r.advisor.grader_name)}</div></td>
                <td data-label="Phản biện">${sheetCell(r.reviewer)}<div class="cell-sub">${esc(r.reviewer.grader_name)}</div></td>
                <td data-label="Bảo vệ">${r.council_score !== null ? score(r.council_score) : '<span class="muted text-sm">Chưa đủ</span>'}
                    <div class="cell-sub" title="${esc(r.council.map((x) => `${x.grader_name}: ${x.submitted ? x.score : "chưa gửi"}`).join("\n"))}">${r.council_submitted}/${r.council_expected} thành viên đã gửi</div></td>
                <td data-label="Điểm đồ án">${r.final_score !== null ? `<strong class="num final-score">${r.final_score.toFixed(1)}</strong>` : '<span class="muted text-sm">Chưa đủ 3 đầu điểm</span>'}</td>
            </tr>`).join("")}</tbody></table></div>`;
    }

    /**
     * Hộp thoại bảng điểm của một hội đồng. Chủ tịch thấy nút "Chốt điểm" (R19), Chủ nhiệm khoa thấy "Mở khóa điểm".
     * onChange(data) gọi sau khi chốt / mở khóa để trang tải lại.
     */
    async function openScores(councilId, { onChange } = {}) {
        let data;
        try {
            data = await GPM.data.councils.scores(councilId);
        } catch (err) {
            GPM.toast(err.message, "danger", 6000);
            return;
        }
        const c = data.council;
        let close;
        const render = () => {
            const body = document.querySelector(".modal .modal-body");
            if (body) body.innerHTML = bodyHtml();
        };
        const bodyHtml = () => {
            const st = data.council.status;
            let note = "";
            if (st === "COMPLETED") {
                note = `<div class="callout callout-success">${icon("lock")}<div class="callout-body"><p><strong>Điểm đã chốt.</strong> Sinh viên đã thấy điểm; phiếu điểm bị khóa.</p></div></div>`;
            } else if (data.rows.length && !data.complete) {
                note = `<div class="callout callout-info">${icon("clock")}<div class="callout-body"><p>Còn <strong>${data.missing}</strong> sinh viên chưa đủ 3 đầu điểm. Chủ tịch chỉ chốt được khi tất cả đã đủ.</p></div></div>`;
            } else if (data.rows.length) {
                note = `<div class="callout callout-success">${icon("check")}<div class="callout-body"><p>Đã đủ điểm. ${data.council.can_finalize ? "Bấm <strong>Chốt điểm</strong> để công bố cho sinh viên." : "Chờ Chủ tịch hội đồng chốt điểm."}</p></div></div>`;
            }
            return `<div class="stack">
                <p class="text-sm muted">${esc(c.name)} · ${when(c.start_at, c.end_at)} · ${esc(c.room_code)}</p>
                ${note}
                ${scoresTable(data)}
                <p class="hint">Điểm bảo vệ = trung bình điểm các thành viên hội đồng (GV phản biện không chấm điểm bảo vệ đồ án mình phản biện).
                    Điểm đồ án = (Hướng dẫn + Phản biện + Bảo vệ) / 3, làm tròn 1 chữ số.</p>
            </div>`;
        };
        const actions = [{ label: "Đóng", variant: "secondary" }];
        if (data.council.can_finalize) {
            actions.push({
                label: "Chốt điểm",
                onClick: async (_close, btn) => {
                    const ok = await GPM.confirm({
                        title: "Chốt điểm hội đồng",
                        message: `Chốt điểm ${c.code}? Sau khi chốt, sinh viên thấy điểm và không ai sửa được phiếu điểm (trừ khi Chủ nhiệm khoa mở khóa).`,
                        confirmLabel: "Chốt điểm",
                    });
                    if (!ok) return;
                    GPM.busy(btn, true);
                    try {
                        data = await GPM.data.councils.finalize(councilId);
                        GPM.toast(`Đã chốt điểm hội đồng ${c.code}`);
                        btn.remove();
                        render();
                        if (onChange) onChange(data);
                    } catch (err) {
                        GPM.busy(btn, false);
                        GPM.toast(err.message, "danger", 7000);
                    }
                },
            });
        }
        if (data.council.can_unlock) {
            actions.push({
                label: "Mở khóa điểm",
                variant: "danger",
                onClick: async (_close, btn) => {
                    const ok = await GPM.confirm({
                        title: "Mở khóa điểm",
                        message: `Mở khóa điểm ${c.code}? Sinh viên tạm thời không thấy điểm; người chấm sửa được phiếu; Chủ tịch phải chốt lại.`,
                        confirmLabel: "Mở khóa",
                        danger: true,
                    });
                    if (!ok) return;
                    GPM.busy(btn, true);
                    try {
                        data = await GPM.data.councils.unlock(councilId);
                        GPM.toast(`Đã mở khóa điểm hội đồng ${c.code}`);
                        btn.remove();
                        render();
                        if (onChange) onChange(data);
                    } catch (err) {
                        GPM.busy(btn, false);
                        GPM.toast(err.message, "danger", 7000);
                    }
                },
            });
        }
        close = GPM.openModal({ title: `Bảng điểm ${c.code}`, body: bodyHtml(), actions, size: "lg" });
        return close;
    }

    GPM.defenseUI = { hm, when, memberLine, students, openScores };
})();
