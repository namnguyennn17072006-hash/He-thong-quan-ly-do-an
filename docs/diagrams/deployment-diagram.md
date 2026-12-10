# Deployment Diagram — Hệ thống Quản lý Đồ án

## 1. Bối cảnh và các yếu tố định hướng hạ tầng

Sau khi xác định cấu trúc thành phần theo mô hình **Modular Monolith phân tầng + Frontend tĩnh**, thiết kế hạ tầng triển khai cần đáp ứng các yêu cầu thực tế sau:

1. **Tính đồng nhất môi trường giữa các máy phát triển và máy chủ chạy thử (Environment Parity):** Nhóm thực hiện sử dụng nhiều hệ điều hành khác nhau (Windows, macOS, Linux). CSDL có các cấu hình nhạy cảm với môi trường như bộ mã `utf8mb4`, múi giờ `+07:00`, chế độ giao dịch InnoDB, trigger và script khởi tạo tự động; nếu cài trực tiếp trên từng máy rất dễ phát sinh sai khác.
2. **Đơn giản hóa thao tác dựng hệ thống và tái lập dữ liệu:** Quá trình kiểm thử và demo cần một cơ chế khởi động toàn hệ thống chỉ bằng vài thao tác chuẩn hóa, kiểm soát đúng thứ tự khởi tạo (CSDL sẵn sàng trước khi Backend nhận kết nối) và dễ dàng đặt lại dữ liệu mẫu sạch khi cần.
3. **Tối ưu tài nguyên và giảm số điểm phải cấu hình mạng:** Vì Frontend là tập tệp tĩnh không cần máy chủ render riêng (như Node/SSR), việc gộp máy chủ phục vụ tệp tĩnh và API trên cùng một tiến trình giúp người dùng chỉ truy cập qua một cổng duy nhất, tránh phát sinh bài toán cấu hình CORS và giảm chi phí tài nguyên trên một máy chủ đơn.
4. **Bảo toàn dữ liệu và có lộ trình lên Production rõ ràng:** Dữ liệu CSDL phải được lưu tách biệt khỏi vòng đời container ứng dụng, đi kèm các biện pháp tách quyền (không chạy ứng dụng dưới quyền `root`), công cụ quản trị CSDL tách biệt có thể bật/tắt linh hoạt, và dễ bổ sung lớp Reverse Proxy HTTPS khi triển khai chính thức cho khoa.

## 2. Phân tích phương án hạ tầng và quyết định lựa chọn

| Phương án hạ tầng | Ưu điểm | Nhược điểm so với bài toán | Đánh giá |
|---|---|---|---|
| **Cài đặt trực tiếp trên máy chủ / máy cá nhân (Native Bare-metal)** | Không qua lớp ảo hóa/container | Phụ thuộc hệ điều hành, dễ lệch phiên bản Python/MySQL giữa Windows và Linux, khó cô lập và dựng lại DB sạch nhanh chóng | Khó đồng bộ trong nhóm |
| **Cụm điều phối phân tán (Kubernetes / Multi-node Cloud)** | Tự động co giãn ngang, chịu lỗi đa máy chủ | Yêu cầu nhiều node, cấu hình Ingress/StorageClass/Secret phức tạp, chi phí hạ tầng và công sức vận hành lớn hơn nhiều so với tải cấp khoa | Dư thừa so với nhu cầu hiện tại |
| **Đóng gói Container đơn máy chủ với Docker & Docker Compose** | Đóng gói đồng nhất `Python 3.12` và `MySQL 8.4`; khởi chạy toàn bộ ngăn xếp bằng một lệnh; cô lập mạng nội bộ giữa App và DB; dữ liệu bền vững qua Named Volume; dễ nâng cấp thêm Reverse Proxy khi lên Production | Giới hạn mở rộng theo tài nguyên của một máy chủ Docker Host | **Phù hợp nhất — lựa chọn áp dụng** |

**Định hướng hạ tầng dẫn xuất từ lựa chọn này:**
- **Phục vụ hợp nhất trong một Application Container (`thesis_backend`):** Đóng gói trên base image `python:3.12-slim` (chạy bằng user hệ thống không có đặc quyền `appuser`), chứa cả mã nguồn Backend (`FastAPI` chạy trên `Uvicorn` cổng `8000`) và thư mục `frontend/` gắn tại `/` để trả giao diện và API trên cùng một cổng.
- **Tách riêng Database Container (`thesis_mysql`):** Sử dụng image chính thức `mysql:8.4` với cấu hình cố định (`utf8mb4`, `Asia/Ho_Chi_Minh`), dữ liệu lưu bền vững trong volume `mysql_data`, script trong `./database/db/init` gắn chỉ đọc (`ro`) để tự động tạo bảng và dữ liệu tham chiếu/demo khi khởi tạo mới. Backend chỉ khởi động sau khi MySQL vượt qua `healthcheck` (`service_healthy`).
- **Tách công cụ quản trị DB bằng Profile (`thesis_adminer`):** Dịch vụ `adminer:latest` (cổng `8081:8080`) chỉ bật khi kích hoạt profile `tools` phục vụ kiểm tra/vận hành DB, không mở mặc định khi vận hành thường xuyên.
- **Hỗ trợ song song chế độ Dev kết hợp (Hybrid Dev):** Khi lập trình và sửa code liên tục, cho phép chỉ bật container `thesis_mysql` (qua `database/docker-compose.yml` hoặc `./run-demo.sh`), còn `Uvicorn --reload` chạy trực tiếp trong virtualenv `backend/.venv` trên máy phát triển; unit test chạy độc lập với SQLite in-memory.

## 3. Sơ đồ Triển khai chuẩn (Docker Compose Topology)

```mermaid
flowchart TB
  subgraph CLIENT["«device» Thiết bị người dùng (Client)"]
    BROWSER["«executionEnvironment»<br/>Trình duyệt Web<br/>(HTML5 / CSS3 / JS + localStorage)"]
  end

  subgraph HOST["«device» Máy chủ / Docker Host (Linux · Windows · macOS)"]
    subgraph NET["«network» Docker Bridge Network (thesis-mgmt)"]
      subgraph APP_CONT["«container» thesis_backend (python:3.12-slim · non-root appuser)"]
        UVICORN["«executionEnvironment»<br/>Uvicorn ASGI Server<br/>(:8000 · Healthcheck: GET /health)"]
        FASTAPI["«artifact» FastAPI App<br/>(/api/* · /api/v1/* · /docs)"]
        FE_BUNDLE["«artifact» Static Frontend<br/>(/app/frontend → mount /)"]
        UVICORN --- FASTAPI
        UVICORN --- FE_BUNDLE
      end

      subgraph DB_CONT["«container» thesis_mysql (mysql:8.4 · TZ +07:00 · utf8mb4)"]
        MYSQL["«executionEnvironment»<br/>MySQL Server 8.4<br/>(:3306 · Healthcheck: mysqladmin ping)"]
      end

      subgraph TOOL_CONT["«container» thesis_adminer (adminer:latest · profile: tools)"]
        ADMINER["«artifact» Adminer Web UI<br/>(:8080)"]
      end
    end

    subgraph STORAGE["Lưu trữ trên Host (Docker Volumes & Bind Mounts)"]
      VOL[("«volume» mysql_data<br/>(/var/lib/mysql)")]
      INIT["«directory» ./database/db/init (ro)<br/>01-schema.sql · 02-seed-reference.sql<br/>03-seed-demo.sql"]
    end
  end

  subgraph EXT["«cloud» Dịch vụ bên ngoài"]
    SMTP["«service» Dịch vụ Email"]
    MEET["«service» Google Meet / Microsoft Teams"]
  end

  BROWSER -->|"HTTP :8000<br/>(Tải giao diện & REST API /api/*)"| UVICORN
  FASTAPI -->|"depends_on: service_healthy<br/>PyMySQL TCP (mysql:3306)"| MYSQL
  MYSQL ---|"Lưu trữ dữ liệu bền vững"| VOL
  INIT -.->|"Chạy 1 lần khi volume trống<br/>(/docker-entrypoint-initdb.d)"| MYSQL
  BROWSER -.->|"HTTP :8081 (khi bật profile tools)"| ADMINER
  ADMINER -.->|"TCP (mysql:3306)"| MYSQL
  FASTAPI -.->|"Gửi email mật khẩu mặc định"| SMTP
  FASTAPI -.->|"Tạo liên kết họp online"| MEET

  classDef nodeBox fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef dbBox fill:#E8F5E9,stroke:#43A047,color:#000
  classDef toolBox fill:#FFF3E0,stroke:#EF6C00,stroke-dasharray: 4 3,color:#000
  classDef storeBox fill:#FFFDE7,stroke:#FBC02D,color:#000
  classDef extBox fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  class BROWSER,UVICORN,FASTAPI,FE_BUNDLE nodeBox
  class MYSQL dbBox
  class ADMINER toolBox
  class VOL,INIT storeBox
  class SMTP,MEET extBox
```

## 4. Sơ đồ Triển khai chế độ Phát triển & Kiểm thử cục bộ (Hybrid Dev & Test)

Ngoài chế độ chạy toàn bộ bằng Docker Compose (`docker compose up -d --build`), hạ tầng hỗ trợ chế độ phát triển nóng và chạy kiểm thử nhanh trên máy lập trình viên:

```mermaid
flowchart LR
  subgraph DEV_HOST["«device» Máy lập trình viên (Host OS)"]
    BROW["Trình duyệt<br/>(http://127.0.0.1:8000)"]
    VENV["«executionEnvironment» Python Virtualenv<br/>(backend/.venv · ./run-demo.sh)<br/>Uvicorn --reload (:8000)"]
    TEST["«executionEnvironment» Unit Test Runner<br/>(python -m unittest)<br/>SQLite In-Memory"]
    FE_LOCAL["Thư mục mã nguồn<br/>frontend/ & backend/"]
    FE_LOCAL --- VENV
  end

  subgraph DOCKER_DB["«container» Docker Engine (database/docker-compose.yml)"]
    MYSQL_DEV["thesis_mysql (mysql:8.4)<br/>Mapped Port 127.0.0.1:3306"]
    ADMINER_DEV["thesis_adminer (profile: tools)<br/>Mapped Port 127.0.0.1:8081"]
    VOL_DEV[("mysql_data")]
    MYSQL_DEV --- VOL_DEV
  end

  BROW -->|"HTTP :8000"| VENV
  VENV -->|"PyMySQL (127.0.0.1:3306)"| MYSQL_DEV
  BROW -.->|"HTTP :8081"| ADMINER_DEV
  ADMINER_DEV -.->|"mysql:3306"| MYSQL_DEV

  classDef dev fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef db fill:#E8F5E9,stroke:#43A047,color:#000
  classDef test fill:#F3E5F5,stroke:#8E24AA,color:#000
  class BROW,VENV,FE_LOCAL dev
  class MYSQL_DEV,ADMINER_DEV,VOL_DEV db
  class TEST test
```

## 5. Đặc tả thành phần triển khai, cổng kết nối và cấu hình

| Node / Container | Base Image / Môi trường | Cổng ánh xạ | Lưu trữ & Khởi tạo | Kiểm tra sức khỏe & Phụ thuộc |
|---|---|---|---|---|
| `thesis_backend` | `python:3.12-slim` (user `appuser`) | `${BACKEND_PORT:-8000}:8000` | Chứa mã nguồn `/app/backend` và `/app/frontend` (stateless) | `HEALTHCHECK`: `GET http://127.0.0.1:8000/health` (mỗi 15s); `depends_on: mysql (service_healthy)` |
| `thesis_mysql` | `mysql:8.4` (`utf8mb4`, `TZ=Asia/Ho_Chi_Minh`) | `${MYSQL_PORT:-3306}:3306` | Named volume `mysql_data` (`/var/lib/mysql`) + bind mount `./database/db/init` (chỉ đọc) | `healthcheck`: `mysqladmin ping -h 127.0.0.1` (10s/lần, tối đa 12 lần) |
| `thesis_adminer` | `adminer:latest` (profile `tools`) | `${ADMINER_PORT:-8081}:8080` | Stateless; trỏ mặc định `ADMINER_DEFAULT_SERVER=mysql` | `depends_on: mysql (service_healthy)` |

**Biến môi trường chính:**
- `DATABASE_URL`: chuỗi kết nối `mysql+pymysql://<user>:<password>@mysql:3306/<db>?charset=utf8mb4` (trong Docker) hoặc trỏ tới `127.0.0.1:3306` (khi chạy local).
- `APP_ENV`, `JWT_SECRET_KEY`, `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`: cấu hình chế độ vận hành và phiên JWT (`APP_ENV=production` bắt buộc `JWT_SECRET_KEY` tối thiểu 32 ký tự và không dùng mật khẩu DB mặc định của môi trường dev).
- `MYSQL_ROOT_PASSWORD`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `TZ`: cấu hình khởi tạo CSDL và múi giờ `+07:00`.

## 6. Định hướng nâng cấp lên môi trường vận hành chính thức (Production)

Từ kiến trúc triển khai hiện tại, khi đưa hệ thống vào vận hành thực tế cho khoa/trường chỉ cần bổ sung lớp biên mạng và chính sách bảo mật mà không phải thay đổi mã nguồn ứng dụng:

1. **Reverse Proxy & TLS (HTTPS):** Đặt Nginx hoặc Caddy phía trước `thesis_backend` ở cổng `443` để kết thúc TLS, nén phản hồi HTTP và định tuyến lưu lượng về cổng nội bộ `8000` (đồng thời giới hạn kích thước body phù hợp cho tệp báo cáo ≤ 20MB).
2. **Thu hẹp bề mặt mạng:** Không ánh xạ cổng `3306` của `thesis_mysql` ra ngoài host và không kích hoạt `thesis_adminer` trên máy chủ public; chỉ cho phép `thesis_backend` giao tiếp với `thesis_mysql` trong mạng Docker nội bộ.
3. **Cấu hình bảo mật & sao lưu:** Bật `APP_ENV=production` với `JWT_SECRET_KEY` và mật khẩu DB riêng; thiết lập lịch sao lưu định kỳ (`mysqldump` hoặc snapshot `mysql_data`) cho dữ liệu học kỳ, đồ án và điểm bảo vệ.
