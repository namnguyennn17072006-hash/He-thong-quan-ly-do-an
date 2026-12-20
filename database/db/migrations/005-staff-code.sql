-- Chạy một lần trên DB cũ, trước khi cập nhật backend. Không cần chạy với DB khởi tạo mới.
ALTER TABLE users ADD COLUMN staff_code VARCHAR(20) NULL UNIQUE;
