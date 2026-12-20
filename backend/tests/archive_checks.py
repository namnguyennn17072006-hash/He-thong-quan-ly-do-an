"""Kiểm tra API ghi bị chặn và dữ liệu nghiệp vụ không đổi trên SQLite."""
from sqlalchemy import text


def assert_archived_writes_blocked(case, requests, tables):
    def snapshot():
        with case.SessionLocal() as db:
            return {table: db.execute(text(f"SELECT * FROM {table} ORDER BY id")).all() for table in tables}

    before = snapshot()
    for who, method, path, body in requests:
        with case.subTest(method=method, path=path):
            code, data = case.call(who, method, path, body)
            case.assertEqual(code, 409, data)
            case.assertIn("Học kỳ đã được lưu trữ", data["detail"])
            case.assertEqual(snapshot(), before)
