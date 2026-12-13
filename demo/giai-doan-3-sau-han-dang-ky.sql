-- =====================================================================
--  DEMO - GIAI DOAN 3: VUA HET HAN DANG KY
--  CNBM phan cong sinh vien chua co de tai. NV2/NV3 dang cho duoc mo khoa.
--  (Tren video co the lam buoc nay bang giao dien: giao vu doi "Ket thuc" moc dang ky ve truoc hien tai.)
--  Chay (PowerShell, o thu muc goc du an):
--    Get-Content demo\giai-doan-3-sau-han-dang-ky.sql | docker compose exec -T mysql mysql -uroot -proot_dev_pass thesis_mgmt
-- =====================================================================
SET @now = NOW();

UPDATE semesters SET end_date = GREATEST(end_date, DATE(@now) + INTERVAL 30 DAY) WHERE id = 2;

UPDATE period_milestones SET start_at = @now - INTERVAL 20 DAY, end_at = @now - INTERVAL 10 DAY WHERE period_id = 2 AND type = 'TOPIC_PROPOSAL';
UPDATE period_milestones SET start_at = @now - INTERVAL 9 DAY,  end_at = @now - INTERVAL 1 HOUR WHERE period_id = 2 AND type = 'TOPIC_REGISTRATION';
UPDATE period_milestones SET start_at = @now + INTERVAL 5 DAY,  end_at = @now + INTERVAL 12 DAY WHERE period_id = 2 AND type = 'REPORT_SUBMISSION';

SELECT type AS moc, start_at AS bat_dau, end_at AS ket_thuc FROM period_milestones WHERE period_id = 2 ORDER BY start_at;
