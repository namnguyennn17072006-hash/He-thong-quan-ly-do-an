from app.repositories.base import BaseRepository


TOPIC_SELECT = """
    SELECT t.id, t.period_id, t.title, t.description, t.required_skills, t.max_students, t.status,
           t.department_id, d.name AS department_name, t.created_at, t.updated_at,
           t.theme_id, th.name AS theme_name,
           t.lecturer_id, u.full_name AS lecturer_name, u.email AS lecturer_email,
           lp.academic_title, lp.expertise,
           (SELECT COUNT(*) FROM topic_registrations r WHERE r.topic_id = t.id AND r.status = 'APPROVED') AS approved_count,
           (SELECT COUNT(*) FROM topic_registrations r WHERE r.topic_id = t.id AND r.status = 'PENDING') AS pending_count
    FROM topics t
    JOIN departments d ON d.id = t.department_id
    LEFT JOIN topic_themes th ON th.id = t.theme_id
    JOIN users u ON u.id = t.lecturer_id
    LEFT JOIN lecturer_profiles lp ON lp.user_id = t.lecturer_id
"""


class TopicRepository(BaseRepository):
    """Repository truy xuất đề tài đồ án và lịch sử duyệt đề tài."""

    def fetch_topics(self, where: str, params: dict) -> list[dict]:
        return self.fetch_all(f"{TOPIC_SELECT} WHERE {where} ORDER BY u.full_name, t.title", params)

    def fetch_reviews_by_topic_ids(self, topic_ids: list[int]) -> list[dict]:
        if not topic_ids:
            return []
        return self.fetch_all(
            """
                SELECT r.id, r.topic_id, r.decision, r.note, r.created_at, u.full_name AS reviewer_name
                FROM topic_reviews r
                JOIN users u ON u.id = r.reviewer_id
                WHERE r.topic_id IN :ids
                ORDER BY r.created_at DESC, r.id DESC
            """,
            {"ids": topic_ids},
        )
