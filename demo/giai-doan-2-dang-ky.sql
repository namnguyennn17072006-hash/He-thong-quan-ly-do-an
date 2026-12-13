-- =====================================================================
--  DEMO - GIAI DOAN 2: DANG MO MOC DANG KY NGUYEN VONG
--  Sinh vien chon / gui NV1-3; giang vien nhan sinh vien. Het han de xuat.
--  Chay (PowerShell, o thu muc goc du an):
--    Get-Content demo\giai-doan-2-dang-ky.sql | docker compose exec -T mysql mysql -uroot -proot_dev_pass thesis_mgmt
-- =====================================================================
SET @now = NOW();

UPDATE semesters SET end_date = GREATEST(end_date, DATE(@now) + INTERVAL 30 DAY) WHERE id = 2;

UPDATE period_milestones SET start_at = @now - INTERVAL 15 DAY, end_at = @now - INTERVAL 2 DAY  WHERE period_id = 2 AND type = 'TOPIC_PROPOSAL';
UPDATE period_milestones SET start_at = @now - INTERVAL 1 DAY,  end_at = @now + INTERVAL 7 DAY  WHERE period_id = 2 AND type = 'TOPIC_REGISTRATION';
UPDATE period_milestones SET start_at = @now + INTERVAL 8 DAY,  end_at = @now + INTERVAL 14 DAY WHERE period_id = 2 AND type = 'REPORT_SUBMISSION';

SELECT type AS moc, start_at AS bat_dau, end_at AS ket_thuc FROM period_milestones WHERE period_id = 2 ORDER BY start_at;
