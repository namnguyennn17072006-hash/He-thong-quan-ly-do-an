import json, re, subprocess
from pathlib import Path

SCR = Path(__file__).parent
REPO = Path(__file__).resolve().parents[3]  # thư mục gốc repo
R = json.loads((SCR / "results.json").read_text(encoding="utf-8"))
tc_md = (REPO / "docs/test/sprint-2/test-cases.md").read_text(encoding="utf-8")
commit = subprocess.run(["git", "rev-parse", "--short", "origin/feature/backend"], cwd=REPO, capture_output=True, text=True).stdout.strip()

# tên chức năng của từng TC lấy từ test-cases.md
names = {m.group(1): m.group(2).strip() for m in re.finditer(r"^\| (TC-S2-\d+) \| ([^|]+) \|", tc_md, re.M)}
names.update({m.group(1): m.group(2).strip() for m in re.finditer(r"^### (KB-S2-\d+): (.+)$", tc_md, re.M)})

groups = [("Đăng nhập và phiên làm việc", range(1, 12)), ("Phân quyền", range(12, 15)), ("Hồ sơ, đổi mật khẩu", range(15, 19)),
          ("Quản lý tài khoản", range(19, 28)), ("Nhập danh sách", range(28, 33)), ("Học kỳ và đợt đồ án", range(33, 41)),
          ("Học kỳ cũ, thông báo", range(41, 44))]

def cell(s):
    return s.replace("|", "\\|").replace("\n", " ")

def links(shots):
    return " ".join(f"[{Path(s).stem.replace('TC-S2-', '').replace('KB-S2-', 'KB')}](../anh-chup/{s})" for s in shots) or "—"

tcs = [k for k in R if k.startswith("TC")]
kbs = [k for k in R if k.startswith("KB")]
fail = [k for k in R if R[k]["status"] != "Đạt"]
date = R[tcs[0]]["time"].split()[0]

out = [f"""# Kết quả kiểm thử Sprint 2

| | |
|---|---|
| Nhánh / commit | `feature/backend` @ `{commit}` (PR #1 `feature/backend` → `main`) |
| Ngày chạy | {date} |
| Người test | Hùng |
| Môi trường | Windows 11, Docker Desktop 4.102 (MySQL 8.4 + backend FastAPI), trình duyệt Microsoft Edge, dữ liệu mẫu `03-seed-demo.sql` (chạy `docker compose down -v` trước mỗi lượt) |
| Cách chạy | Thao tác trên giao diện thật bằng trình duyệt tự động (Playwright điều khiển Edge), chụp ảnh từng bước. Các bước ghi "Swagger" gọi API trực tiếp, ảnh là bảng yêu cầu / phản hồi |
| Test case | [test-cases.md](test-cases.md) |
| Ảnh bằng chứng | [docs/test/anh-chup/](../anh-chup/) |

## 1. Tổng hợp

| | Tổng | Đạt | Không đạt |
|---|---:|---:|---:|
| Test case | {len(tcs)} | {sum(R[k]['status'] == 'Đạt' for k in tcs)} | {sum(R[k]['status'] != 'Đạt' for k in tcs)} |
| Kịch bản đầu cuối | {len(kbs)} | {sum(R[k]['status'] == 'Đạt' for k in kbs)} | {sum(R[k]['status'] != 'Đạt' for k in kbs)} |
| Unit test backend (`python -m unittest discover -s tests`) | 5 | 5 | 0 |

**Không đạt:** {', '.join(fail)}. Cả hai cùng một lỗi: [BUG-S2-01](../bao-cao-loi.md#bug-s2-01) — tài khoản tạo bằng *Nhập danh sách* không có mật khẩu ban đầu để đăng nhập.

| Nhóm | Đạt / Tổng |
|---|---|
"""]
for g, rng in groups:
    ks = [f"TC-S2-{i:02d}" for i in rng if f"TC-S2-{i:02d}" in R]
    out.append(f"| {g} | {sum(R[k]['status'] == 'Đạt' for k in ks)} / {len(ks)} |\n")

out.append("\n## 2. Kết quả từng test case\n")
for g, rng in groups:
    out.append(f"\n### {g}\n\n| Mã | Chức năng | Kết quả thực tế | Đạt/Không đạt | Ảnh | Người test | Ngày |\n|---|---|---|---|---|---|---|\n")
    for i in rng:
        k = f"TC-S2-{i:02d}"
        if k not in R:
            continue
        v = R[k]
        st = "**Đạt**" if v["status"] == "Đạt" else "**Không đạt** ([BUG-S2-01](../bao-cao-loi.md#bug-s2-01))"
        out.append(f"| {k} | {cell(names.get(k, ''))} | {cell(v['actual'])} | {st} | {links(v['shots'])} | Hùng | {v['time'].split()[0]} |\n")

out.append("\n## 3. Kết quả kịch bản đầu cuối\n\n| Mã | Kịch bản | Kết quả thực tế | Đạt/Không đạt | Ảnh |\n|---|---|---|---|---|\n")
for k in kbs:
    v = R[k]
    st = "**Đạt**" if v["status"] == "Đạt" else "**Không đạt** ([BUG-S2-01](../bao-cao-loi.md#bug-s2-01))"
    out.append(f"| {k} | {cell(names.get(k, ''))} | {cell(v['actual'])} | {st} | {links(v['shots'])} |\n")

out.append("""
## 4. Ghi chú

- Các bước có dữ liệu thay đổi (khoá, vô hiệu hoá, đổi mật khẩu, tạo học kỳ) chạy theo thứ tự trong file; chạy lại từ đầu cần `docker compose down -v && docker compose up -d --build`.
- TC-S2-07 phải chạy trong 15 phút đầu sau khi khởi tạo DB (khoá của `sv08` trong dữ liệu mẫu tự hết sau 15 phút).
- TC-S2-31 cần mạng: trang tải thư viện đọc Excel (SheetJS) từ `cdn.sheetjs.com`.
- Ngoài lỗi chính, có một góp ý nhỏ về câu chữ, ghi ở [bao-cao-loi.md](../bao-cao-loi.md#gy-s2-01) (không làm test case nào Không đạt).
""")
(REPO / "docs/test/sprint-2/ket-qua-kiem-thu.md").write_text("".join(out), encoding="utf-8")
print("ok", len(tcs), len(kbs), fail)
