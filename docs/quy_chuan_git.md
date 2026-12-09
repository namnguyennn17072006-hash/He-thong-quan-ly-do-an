# Quy Chuẩn Git & Quy Trình Pull Request

Tài liệu quy định thống nhất cách đặt tên nhánh, viết commit message, đặt tiêu đề và quy trình mở/review Pull Request (PR) cho toàn bộ 8 thành viên dự án **Hệ thống Quản lý Đồ án Tốt nghiệp** (mô hình Agile).

---

## 1. Quy chuẩn đặt tên nhánh (Branch Naming)

Nhóm áp dụng mô hình **GitHub Flow**: chỉ duy trì **1 nhánh gốc `main`** luôn chạy ổn định. Mọi công việc đều tách nhánh mới từ `main` và gộp lại qua Pull Request (PR), gộp xong thì xóa nhánh ngay.

### Cấu trúc đặt tên nhánh

Nhóm sử dụng chữ thường không dấu, nối bằng dấu gạch ngang (`-`), theo 1 trong 3 dạng sau tùy tính chất công việc:

| Dạng nhánh | Cấu trúc | Khi nào dùng | Ví dụ thực tế trong dự án |
| :--- | :--- | :--- | :--- |
| **Nhánh cá nhân phụ trách** | `<ten-thanh-vien>/<noi-dung-ngan>` | Khi 1 thành viên phụ trách trọn vẹn phần việc đó | `nam/tai-lieu`<br>`quocdat/prototype`<br>`toan/so-do`<br>`hung/kiem-thu-sprint-2`<br>`anousone/kiem-thu-sprint-3` |
| **Nhánh theo phân hệ / Sprint** | `feature/<phan-he-hoac-sprint>` | Khi gộp code tổng hợp theo phân hệ hoặc giai đoạn Sprint | `feature/backend`<br>`feature/sprint-3` |
| **Nhánh làm chung / Sửa lỗi** | `<cong-viec>-<sprint>` | Khi nhiều người cùng làm chung 1 nhánh hoặc nhánh sửa lỗi tập trung | `tai-lieu-sprint-2`<br>`sua-loi-sprint-2`<br>`sua-loi-sprint-3`<br>`kiem-thu-lai` |

### Quy tắc quản lý nhánh
* **Tuyệt đối không sửa hoặc commit trực tiếp vào `main`.**
* Luôn chạy `git checkout main && git pull` trước khi tạo nhánh mới để tránh xung đột.
* Với nhánh có **2 người cùng làm** (như `tai-lieu-sprint-2`, `sua-loi-sprint-2`, `kiem-thu-lai`): người tạo nhánh đẩy lên trước rồi nhắn tên nhánh cho người kia (`git fetch && git checkout <ten-nhanh>`). Mỗi người sửa **file riêng**, không sửa đè cùng 1 file, và luôn `git pull` trước khi bắt đầu làm.
* Xóa nhánh ngay sau khi PR đã được merge vào `main`.

---

## 2. Quy chuẩn viết Commit

### Cấu trúc Commit Message

Viết bằng tiếng Việt có dấu (hoặc tiếng Anh rõ nghĩa), ngắn gọn, nêu trực tiếp hành động đã thực hiện:

`<Động từ hành động> <đối tượng / chức năng cụ thể>`

* **Ví dụ chuẩn:**
  * `Thêm sơ đồ Use case, Activity, Class, Sequence`
  * `Hoàn thiện API quản trị học kỳ và phân quyền RBAC`
  * `Bổ sung tài liệu đặc tả User Stories Sprint 1-3`
  * `Sửa lỗi kiểm tra trùng lịch giảng viên khi xếp hội đồng`
  * `Cập nhật kết quả kiểm thử và báo cáo lỗi Sprint 2`
* **Tránh viết chung chung:** Không ghi `"update"`, `"fix"`, `"sua code"`, `"abc"`.

### Nguyên tắc bắt buộc khi commit
1. **Cấu hình đúng định danh Git (làm 1 lần trên máy):**
   ```bash
   git config --global user.name "Họ Tên Của Bạn"
   git config --global user.email "email-tai-khoan-github@example.com"
   ```
   *(Phải trùng với tài khoản GitHub để thống kê đúng đóng góp, tránh hiện `"unknown"`).*
2. **Chia nhỏ commit theo từng phần việc hoàn chỉnh:** Làm xong file hoặc chức năng nào thì commit phần đó, không dồn toàn bộ công việc vào 1 commit duy nhất.

---

## 3. Quy chuẩn mở và Review Pull Request (PR)

### A. Quy chuẩn đặt tiêu đề PR (PR Title)

Tiêu đề PR sử dụng thẻ vuông phân loại **Sprint** và **Phân hệ / Loại công việc** ở đầu, theo sau là mô tả ngắn gọn nội dung chính của PR:

`[Sprint <X>][<Phân hệ / Loại việc>] <Mô tả ngắn gọn nội dung PR>`

* **Các thẻ phân loại chuẩn:**
  * **Thẻ Sprint:** `[Sprint 1]`, `[Sprint 2]`, `[Sprint 3]`, `[Sprint 4]`, `[Sprint 5]` (hoặc `[Sprint 1-3]` nếu bao trùm nhiều Sprint).
  * **Thẻ Phân hệ / Loại việc:** `[Backend]`, `[Frontend]`, `[Database]`, `[Docs]`, `[UI/UX]`, `[Diagram]`, `[Test]`, `[Fix]`.
* **Ví dụ chuẩn:**
  * `[Sprint 2][Backend] Hoàn thiện API quản trị, học kỳ, lưu trữ và đóng gói Docker`
  * `[Sprint 3][Frontend] Hoàn thiện giao diện đăng ký đề tài và theo dõi tiến độ`
  * `[Sprint 1-3][Docs] Bổ sung quy chuẩn Git và tài liệu User Stories`
  * `[Sprint 2][Diagram] Bổ sung sơ đồ Use case, Activity, Class, Sequence`
  * `[Sprint 2][Test] Báo cáo kiểm thử và danh sách lỗi chức năng Sprint 2`
  * `[Sprint 2][Fix] Sửa lỗi phân quyền và validation theo báo cáo kiểm thử`

---

### B. Quy trình dành cho Người làm (Author)

1. **Checklist bắt buộc trước khi tạo PR:**
   * Chạy `git status` kiểm tra kỹ các file chuẩn bị commit, đảm bảo **không dính file `.env`, thư mục `.venv/`** hoặc các file cấu hình/thư mục tạm cá nhân.
   * Với nhánh có thay đổi code Backend, chạy lại toàn bộ bộ test (`python -m unittest`) đảm bảo tất cả test case đều xanh trước khi đẩy lên và gắn Reviewer.
2. **Đẩy nhánh lên GitHub:**
   ```bash
   git push -u origin <ten-nhanh>
   ```
3. **Tạo PR trên GitHub:**
   * Chọn `base: main` <- `compare: <ten-nhanh>`.
   * Nhập **Tiêu đề PR** theo đúng mẫu `[Sprint X][Phân hệ] ...`.
   * Điền **Mô tả PR** gồm 3 ý ngắn gọn:
     1. *Nội dung đã làm gì?*
     2. *Các file nằm ở thư mục nào?* (ví dụ: `docs/diagrams/`, `backend/app/api/`...)
     3. *Người review cần kiểm tra những gì?*
   * Cột bên phải mục **Reviewers**: gắn đúng tên người được phân công review, bấm **Create pull request** và nhắn lên nhóm chat.
4. **Xử lý khi có góp ý sửa:**
   * Sửa trực tiếp trên máy **tại đúng nhánh đang mở PR**, sau đó `git add <file>` -> `git commit` -> `git push` (PR sẽ tự cập nhật, **không mở PR mới**).
   * Phản hồi `"Đã sửa"` vào bình luận trên GitHub và báo người review kiểm tra lại.
5. **Xử lý xung đột (Conflict) với `main` trước khi Merge:**
   * Nếu trên trang PR báo xung đột (`This branch has conflicts that must be resolved`), **Author tự kéo code mới từ `origin/main` về nhánh của mình** để xử lý conflict trên máy cục bộ rồi push lại trước khi merge:
     ```bash
     git fetch origin
     git merge origin/main
     # Mở các file báo conflict, chọn giữ lại phần code đúng, chạy test kiểm tra lại
     git add .
     git commit -m "Xử lý conflict với nhánh main"
     git push
     ```
6. **Gộp (Merge) & Dọn dẹp sau khi được Approve:**
   * Khi người review đã bấm **Approve** (và đã xử lý xong conflict nếu có), người làm tự bấm nút mũi tên cạnh nút Merge -> chọn **`Create a merge commit`** *(không chọn Squash)* -> **Confirm merge**.
   * Bấm **`Delete branch`** ngay trên GitHub sau khi gộp xong.
   * Nhắn vào nhóm: *"Đã gộp PR #... vào main, mọi người pull code mới về nhé"*.
   * Chạy dọn nhánh trên máy cá nhân:
     ```bash
     git checkout main
     git pull
     git branch -d <ten-nhanh>
     ```

---

### C. Quy trình dành cho Người Review (Reviewer)

1. **Kiểm tra nội dung PR:**
   * **Với PR tài liệu / sơ đồ / giao diện tĩnh:** Mở tab **Files changed** trên GitHub để đọc trực tiếp, bấm dấu `+` ở đầu dòng cần góp ý nếu phát hiện sai sót.
   * **Với PR có code (Backend / Frontend):** Kéo nhánh về máy chạy thử thực tế trước khi duyệt:
     ```bash
     git fetch
     git checkout <ten-nhanh-cua-PR>
     docker compose up -d --build
     ```
     * **Lưu ý quan trọng về Docker & Database:** Khi chuyển sang nhánh có thay đổi cấu trúc cơ sở dữ liệu hoặc script khởi tạo trong thư mục `database/db/init/`, cần chạy lệnh xóa volume DB cũ trước khi build lại để tránh lỗi schema/dữ liệu cũ không khớp:
       ```bash
       docker compose down -v
       docker compose up -d --build
       ```
     *(Mở trình duyệt / Swagger kiểm tra đúng các chức năng nêu trong mô tả PR, thử xong quay lại `git checkout main`).*
2. **Chốt kết quả Review:**
   * Bấm nút **Review changes** ở góc trên bên phải tab **Files changed**, để lại ít nhất 1 nhận xét cụ thể (đã kiểm tra phần nào, chạy thử kết quả ra sao) và chọn:
     * **Approve:** Đạt yêu cầu, đồng ý cho người làm tự gộp vào `main`.
     * **Request changes:** Có lỗi hoặc thiếu sót cần sửa (ghi rõ nội dung cần chỉnh).
     * **Comment:** Chỉ góp ý thêm, không chặn việc gộp.
   * **Lưu ý:** Người review **không tự bấm Merge**, để người tạo PR chủ động gộp và xóa nhánh sau khi nhận được Approve.