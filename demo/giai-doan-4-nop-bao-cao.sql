-- =====================================================================
--  DEMO - GIAI DOAN 4: DANG MO MOC NOP BAO CAO CUOI KY
--  Sinh vien nop bao cao cuoi ky (FINAL); GVHD duyet. Hoi dong, cham diem (Sprint 5) khong phu thuoc moc nay.
--  Chay (PowerShell, o thu muc goc du an):
--    Get-Content demo\giai-doan-4-nop-bao-cao.sql | docker compose exec -T mysql mysql -uroot -proot_dev_pass thesis_mgmt
-- =====================================================================
SET @now = NOW();

UPDATE semesters SET end_date = GREATEST(end_date, DATE(@now) + INTERVAL 30 DAY) WHERE id = 2;

UPDATE period_milestones SET start_at = @now - INTERVAL 30 DAY, end_at = @now - INTERVAL 20 DAY WHERE period_id = 2 AND type = 'TOPIC_PROPOSAL';
UPDATE period_milestones SET start_at = @now - INTERVAL 19 DAY, end_at = @now - INTERVAL 10 DAY WHERE period_id = 2 AND type = 'TOPIC_REGISTRATION';
UPDATE period_milestones SET start_at = @now - INTERVAL 1 DAY,  end_at = @now + INTERVAL 5 DAY  WHERE period_id = 2 AND type = 'REPORT_SUBMISSION';

SELECT type AS moc, start_at AS bat_dau, end_at AS ket_thuc FROM period_milestones WHERE period_id = 2 ORDER BY start_at;
