from app.repositories.base import BaseRepository


class NotificationRepository(BaseRepository):
    """Repository truy xuất và lưu trữ bảng `notifications` (chuông thông báo nội bộ)."""

    def create(
        self,
        *,
        user_id: int,
        type_: str,
        title: str,
        body: str,
        ref_type: str,
        ref_id: int,
    ) -> None:
        self.execute(
            """
                INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id, is_read)
                VALUES (:user_id, :type, :title, :body, :ref_type, :ref_id, 0)
            """,
            {
                "user_id": user_id,
                "type": type_,
                "title": title[:200],
                "body": body[:1000],
                "ref_type": ref_type,
                "ref_id": ref_id,
            },
        )

    def retire_grade_publications(self, council_id: int, student_ids: list[int]) -> None:
        """Giữ lịch sử và trạng thái đã đọc khi hội đồng mở khóa điểm."""
        if not student_ids:
            return
        self.execute(
            """
                UPDATE notifications
                SET title = 'Thông báo điểm đã hết hiệu lực',
                    body = 'Kết quả của lần công bố này đã được thu hồi.'
                WHERE type = 'GRADE_PUBLISHED' AND ref_type = 'DEFENSE_COUNCIL'
                  AND ref_id = :council_id AND user_id IN :student_ids
            """,
            {"council_id": council_id, "student_ids": student_ids},
        )

    def list_for_user(self, user_id: int, *, unread_only: bool = False, limit: int = 50) -> list[dict]:
        unread_sql = "AND is_read = 0" if unread_only else ""
        return self.fetch_all(
            f"""
                SELECT id, type, title, body, ref_type, ref_id, is_read, created_at
                FROM notifications
                WHERE user_id = :user_id {unread_sql}
                ORDER BY is_read ASC, created_at DESC, id DESC
                LIMIT :limit
            """,
            {"user_id": user_id, "limit": limit},
        )

    def get_by_id_for_user(self, announcement_id: int, user_id: int) -> dict | None:
        return self.fetch_one(
            """
                SELECT id, type, title, body, ref_type, ref_id, is_read, created_at
                FROM notifications
                WHERE id = :aid AND user_id = :uid
            """,
            {"aid": announcement_id, "uid": user_id},
        )

    def mark_read(self, announcement_id: int, user_id: int) -> None:
        self.execute(
            "UPDATE notifications SET is_read = 1 WHERE id = :aid AND user_id = :uid",
            {"aid": announcement_id, "uid": user_id},
        )

    def mark_all_read(self, user_id: int) -> int:
        res = self.execute(
            "UPDATE notifications SET is_read = 1 WHERE user_id = :uid AND is_read = 0",
            {"uid": user_id},
        )
        return int(res.rowcount or 0)

    def resolve_project_ids(self, rows: list[dict]) -> dict[tuple[str, int], int]:
        """Ánh xạ hàng loạt `(ref_type, ref_id) -> project_id` để tránh N+1 query."""
        ids_by_type: dict[str, set[int]] = {}
        for r in rows:
            rtype, rid = r["ref_type"], r["ref_id"]
            if rtype and rid is not None:
                ids_by_type.setdefault(rtype, set()).add(int(rid))

        mapping: dict[tuple[str, int], int] = {}
        for pid in ids_by_type.get("PROJECT", ()):
            mapping[("PROJECT", pid)] = pid

        table_queries = {
            "TASK": ("tasks", "id", "project_id"),
            "PROGRESS_REPORT": ("progress_reports", "id", "project_id"),
            "PROJECT_MILESTONE": ("project_milestones", "id", "project_id"),
            "MEETING_SLOT": ("meeting_slots", "id", "project_id"),
            "TOPIC": ("thesis_projects", "topic_id", "id"),
        }
        for rtype, (table_name, key_col, val_col) in table_queries.items():
            ref_ids = sorted(ids_by_type.get(rtype, ()))
            if not ref_ids:
                continue
            res = self.fetch_all(
                f"SELECT {key_col} AS ref_key, {val_col} AS proj_id "
                f"FROM {table_name} WHERE {key_col} IN :ids AND {val_col} IS NOT NULL",
                {"ids": ref_ids},
            )
            for item in res:
                mapping[(rtype, int(item["ref_key"]))] = int(item["proj_id"])
        return mapping
