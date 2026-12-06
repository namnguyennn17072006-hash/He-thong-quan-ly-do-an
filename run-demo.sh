#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DB_DIR="$SCRIPT_DIR/database"
BACKEND_DIR="$SCRIPT_DIR/backend"
VENV_DIR="$BACKEND_DIR/.venv"

RESET_DB=false
WITH_TOOLS=false
RELOAD=true
PORT="${PORT:-8000}"
HOST="${HOST:-127.0.0.1}"

usage() {
    cat <<'EOF'
Cách dùng: ./run-demo.sh [tùy chọn]

Tùy chọn:
  --reset-db       Xóa volume MySQL cũ (docker compose down -v) và nạp lại schema/seed demo
  --tools          Chạy kèm Adminer tại http://127.0.0.1:8081
  --no-reload      Chạy uvicorn không bật --reload
  -p, --port PORT  Cổng chạy FastAPI (mặc định: 8000)
  -h, --help       Hiển thị hướng dẫn này
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --reset-db)
            RESET_DB=true
            shift
            ;;
        --tools)
            WITH_TOOLS=true
            shift
            ;;
        --no-reload)
            RELOAD=false
            shift
            ;;
        -p|--port)
            if [[ $# -lt 2 ]]; then
                echo "Lỗi: Thiếu giá trị cho $1" >&2
                exit 1
            fi
            PORT="$2"
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Lỗi: Tham số không hợp lệ: $1" >&2
            usage
            exit 1
            ;;
    esac
done

log() {
    printf '\n==> %s\n' "$1"
}

if ! command -v docker >/dev/null 2>&1; then
    echo "Lỗi: Chưa cài đặt docker." >&2
    exit 1
fi

if docker compose version >/dev/null 2>&1; then
    COMPOSE_CMD=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
    COMPOSE_CMD=(docker-compose)
else
    echo "Lỗi: Không tìm thấy 'docker compose' hoặc 'docker-compose'." >&2
    exit 1
fi

log "Kiểm tra môi trường Backend"
if [[ ! -f "$BACKEND_DIR/.env" && -f "$BACKEND_DIR/.env.example" ]]; then
    cp "$BACKEND_DIR/.env.example" "$BACKEND_DIR/.env"
    echo "Đã tạo backend/.env từ backend/.env.example"
fi

if [[ ! -x "$VENV_DIR/bin/python" ]]; then
    if ! command -v python3 >/dev/null 2>&1; then
        echo "Lỗi: Không tìm thấy python3 để tạo virtualenv." >&2
        exit 1
    fi
    echo "Đang tạo virtualenv tại backend/.venv..."
    python3 -m venv "$VENV_DIR"
    "$VENV_DIR/bin/python" -m pip install -r "$BACKEND_DIR/requirements.txt"
elif ! "$VENV_DIR/bin/python" -c "import fastapi, uvicorn, sqlalchemy, pymysql, jwt, bcrypt" >/dev/null 2>&1; then
    echo "Đang cài đặt/cập nhật dependencies từ requirements.txt..."
    "$VENV_DIR/bin/python" -m pip install -r "$BACKEND_DIR/requirements.txt"
else
    echo "Virtualenv backend/.venv đã sẵn sàng."
fi

log "Khởi động MySQL bằng Docker"
pushd "$DB_DIR" >/dev/null

if [[ "$RESET_DB" == true ]]; then
    echo "Đang xóa volume MySQL cũ và khởi tạo lại..."
    "${COMPOSE_CMD[@]}" down -v
fi

if [[ "$WITH_TOOLS" == true ]]; then
    "${COMPOSE_CMD[@]}" --profile tools up -d
else
    "${COMPOSE_CMD[@]}" up -d
fi

echo "Đang chờ MySQL (thesis_mysql) sẵn sàng..."
healthy=false
for _ in $(seq 1 60); do
    status="$(docker inspect --format='{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' thesis_mysql 2>/dev/null || true)"
    if [[ "$status" == "healthy" ]]; then
        healthy=true
        break
    fi
    if [[ "$status" == "exited" || "$status" == "dead" ]]; then
        echo "Lỗi: Container thesis_mysql dừng bất thường (trạng thái: $status)." >&2
        "${COMPOSE_CMD[@]}" logs --tail=30 mysql >&2 || true
        popd >/dev/null
        exit 1
    fi
    sleep 2
done

if [[ "$healthy" != true ]]; then
    echo "Lỗi: Hết thời gian chờ MySQL sẵn sàng." >&2
    "${COMPOSE_CMD[@]}" ps >&2 || true
    popd >/dev/null
    exit 1
fi
popd >/dev/null
echo "MySQL đã sẵn sàng."

log "Khởi chạy Backend + Frontend"
echo "Web demo:     http://$HOST:$PORT/login.html"
echo "Swagger docs: http://$HOST:$PORT/docs"
echo "Health check: http://$HOST:$PORT/health"
if [[ "$WITH_TOOLS" == true ]]; then
    echo "Adminer DB:   http://127.0.0.1:8081"
fi
echo ""
echo "Tài khoản demo (mật khẩu chung: Password@123):"
echo "  - Admin:          admin@demo.edu.vn"
echo "  - Giáo vụ khoa:   ha.nguyen@demo.edu.vn"
echo "  - GV + CNBM:      duc.tv@demo.edu.vn (KHMT), ngoc.tn@demo.edu.vn (KTMT)"
echo "  - Giảng viên:     thanh.nt@demo.edu.vn"
echo "  - Sinh viên:      quan.lm234906@sis.demo.edu.vn (chưa đăng ký), uyen.mp235218@sis.demo.edu.vn (đã được nhận)"
echo ""
echo "Nhấn Ctrl+C để dừng server web (MySQL Docker vẫn chạy nền)."

cd "$BACKEND_DIR"
UVICORN_ARGS=(app.main:app --host "$HOST" --port "$PORT")
if [[ "$RELOAD" == true ]]; then
    UVICORN_ARGS+=(--reload)
fi

exec "$VENV_DIR/bin/python" -m uvicorn "${UVICORN_ARGS[@]}"
