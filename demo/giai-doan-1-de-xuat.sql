-- =====================================================================
--  DEMO - GIAI DOAN 1: DANG MO MOC DE XUAT DE TAI
--  Giang vien tao de tai moi; CNBM duyet. Sinh vien CHUA dang ky duoc.
--  Moc tinh theo thoi diem chay lenh (NOW), quay ngay nao cung dung.
--  Chay (PowerShell, o thu muc goc du an):
--    Get-Content demo\giai-doan-1-de-xuat.sql | docker compose exec -T mysql mysql -uroot -proot_dev_pass thesis_mgmt
--  Chi dung cho demo. Muon ve du lieu goc: docker compose down -v && docker compose up -d --build
-- =====================================================================
SET @now = NOW();

-- Hoc ky hien tai phai chua cac moc (quay sau 10/01/2027 thi tu keo dai)
UPDATE semesters SET end_date = GREATEST(end_date, DATE(@now) + INTERVAL 30 DAY) WHERE id = 2;

UPDATE period_milestones SET start_at = @now - INTERVAL 2 DAY,  end_at = @now + INTERVAL 2 DAY  WHERE period_id = 2 AND type = 'TOPIC_PROPOSAL';
UPDATE period_milestones SET start_at = @now + INTERVAL 3 DAY,  end_at = @now + INTERVAL 9 DAY  WHERE period_id = 2 AND type = 'TOPIC_REGISTRATION';
UPDATE period_milestones SET start_at = @now + INTERVAL 10 DAY, end_at = @now + INTERVAL 14 DAY WHERE period_id = 2 AND type = 'REPORT_SUBMISSION';
-- Moc bao ve giu nguyen 05-09/01/2027 vi hoi dong mau (ATKGS01, AIOT01) xep trong khoang nay

SELECT type AS moc, start_at AS bat_dau, end_at AS ket_thuc FROM period_milestones WHERE period_id = 2 ORDER BY start_at;
