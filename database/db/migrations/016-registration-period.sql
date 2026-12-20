-- MySQL 8.4. Run once on the previous schema with application writes paused.
-- Keep the original unique key until all registrations have their topic's period.
ALTER TABLE topic_registrations ADD COLUMN period_id BIGINT UNSIGNED NULL AFTER topic_id;

CREATE TRIGGER trg_reg_period_bi BEFORE INSERT ON topic_registrations
FOR EACH ROW FOLLOWS trg_topic_reg_bi
SET NEW.period_id = (SELECT period_id FROM topics WHERE id = NEW.topic_id);

UPDATE topic_registrations r JOIN topics t ON t.id = r.topic_id
SET r.period_id = t.period_id, r.updated_at = r.updated_at
WHERE r.period_id IS NULL;

ALTER TABLE topic_registrations
  MODIFY period_id BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Populated by trg_reg_period_bi',
  DROP FOREIGN KEY fk_reg_topic,
  ADD CONSTRAINT fk_reg_topic_period FOREIGN KEY (topic_id, period_id) REFERENCES topics (id, period_id),
  DROP INDEX uq_reg_student_pending_rank,
  ADD UNIQUE KEY uq_reg_student_pending_rank (period_id, pending_rank_key);
