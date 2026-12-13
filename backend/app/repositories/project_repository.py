from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository):
    """Repository truy xuất nhóm đồ án, thành viên đồ án và phòng họp."""

    def get_project_by_id(self, project_id: int, *, lock: bool = False) -> dict | None:
        lock_sql = self.lock_clause() if lock else ""
        return self.fetch_one(
            f"""
                SELECT p.id, p.topic_id, t.title AS topic_title, t.description AS topic_description,
                       t.department_id, d.name AS department_name,
                       p.period_id, tp.name AS period_name, s.name AS semester_name,
                       p.advisor_id, adv.full_name AS advisor_name, adv.email AS advisor_email,
                       p.status, p.created_at
                FROM thesis_projects p
                JOIN topics t ON t.id = p.topic_id
                JOIN departments d ON d.id = t.department_id
                JOIN thesis_periods tp ON tp.id = p.period_id
                JOIN semesters s ON s.id = tp.semester_id
                JOIN users adv ON adv.id = p.advisor_id
                WHERE p.id = :pid{lock_sql}
            """,
            {"pid": project_id},
        )

    def get_members_by_project_ids(self, project_ids: list[int]) -> dict[int, list[dict]]:
        grouped: dict[int, list[dict]] = {pid: [] for pid in project_ids}
        if not project_ids:
            return grouped
        rows = self.fetch_all(
            """
                SELECT m.project_id, m.student_id, sp.student_code, u.full_name, u.email,
                       sp.class_name, m.joined_at
                FROM thesis_project_members m
                JOIN student_profiles sp ON sp.user_id = m.student_id
                JOIN users u ON u.id = m.student_id
                WHERE m.project_id IN :ids
                ORDER BY sp.student_code ASC
            """,
            {"ids": project_ids},
        )
        for row in rows:
            grouped[row["project_id"]].append(row)
        return grouped

    def get_member_ids(self, project_id: int) -> list[int]:
        return [
            int(student_id)
            for student_id in self.fetch_scalars(
                "SELECT student_id FROM thesis_project_members WHERE project_id = :pid",
                {"pid": project_id},
            )
        ]

    def is_member(self, project_id: int, student_id: int) -> bool:
        return (
            self.fetch_scalar(
                "SELECT 1 FROM thesis_project_members WHERE project_id = :pid AND student_id = :sid LIMIT 1",
                {"pid": project_id, "sid": student_id},
            )
            is not None
        )

    def get_active_projects_for_student(self, student_id: int) -> list[dict]:
        return self.fetch_all(
            """
                SELECT p.id, p.advisor_id, p.status, t.title AS topic_title
                FROM thesis_project_members m
                JOIN thesis_projects p ON p.id = m.project_id
                JOIN topics t ON t.id = p.topic_id
                WHERE m.student_id = :sid AND p.status NOT IN ('DEFENDED', 'CANCELLED')
                ORDER BY p.id DESC
            """,
            {"sid": student_id},
        )

    def get_room_by_id(self, room_id: int) -> dict | None:
        return self.fetch_one(
            "SELECT id, is_active FROM rooms WHERE id = :rid",
            {"rid": room_id},
        )
