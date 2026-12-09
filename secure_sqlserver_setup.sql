-- ==============================================================================
-- ==============================================================================
-- KỊCH BẢN BẢO MẬT SQL SERVER: PHÒNG CHỐNG TRIỆT ĐỂ LẠM DỤNG XP_CMDSHELL
-- ==============================================================================
-- Chạy script này trong SQL Server Management Studio (SSMS) hoặc qua sqlcmd
-- dưới tài khoản quản trị viên (sa / Windows Administrator)
-- ==============================================================================

USE master;
GO

PRINT '=======================================================';
PRINT '1. TẮT HOÀN TOÀN XP_CMDSHELL VÀ CÁC THỦ TỤC NGUY HIỂM';
PRINT '=======================================================';

-- 1.1. Bật hiển thị tùy chọn nâng cao để cấu hình
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE WITH OVERRIDE;
GO

-- 1.2. Vô hiệu hóa triệt để xp_cmdshell
EXEC sp_configure 'xp_cmdshell', 0;
RECONFIGURE WITH OVERRIDE;
GO

-- 1.3. Khóa lại tùy chọn nâng cao
EXEC sp_configure 'show advanced options', 0;
RECONFIGURE WITH OVERRIDE;
GO

-- 1.4. Chặn quyền thực thi (DENY EXECUTE) đối với vai trò PUBLIC trên xp_cmdshell
IF OBJECT_ID('sys.xp_cmdshell') IS NOT NULL
BEGIN
    DENY EXECUTE ON sys.xp_cmdshell TO PUBLIC;
    PRINT '-> Đã DENY EXECUTE sys.xp_cmdshell cho PUBLIC thành công.';
END
GO

PRINT '=======================================================';
PRINT '2. KHỞI TẠO CƠ SỞ DỮ LIỆU DÀNH CHO ỨNG DỤNG';
PRINT '=======================================================';

IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = N'VietnamLandmarksDb')
BEGIN
    CREATE DATABASE VietnamLandmarksDb;
    PRINT '-> Đã tạo mới Database VietnamLandmarksDb.';
END
ELSE
BEGIN
    PRINT '-> Database VietnamLandmarksDb đã tồn tại sẵn.';
END
GO

PRINT '=======================================================';
PRINT '3. TẠO TÀI KHOẢN KẾT NỐI THEO NGUYÊN TẮC ĐẶC QUYỀN TỐI THIỂU';
PRINT '=======================================================';
-- [QUAN TRỌNG NHẤT]: Kẻ tấn công CHỈ CÓ THỂ bật lại xp_cmdshell nếu tài khoản 
-- kết nối có vai trò 'sysadmin' hoặc quyền 'ALTER SETTINGS'.
-- Bằng việc tạo tài khoản chuyên dụng KHÔNG CÓ BẤT KỲ VAI TRÒ NÀO Ở CẤP SERVER,
-- mọi nỗ lực khai thác xp_cmdshell từ Web App sẽ bị SQL Server chặn đứng 100%!

-- LỰA CHỌN A: DÙNG SQL AUTHENTICATION (Phổ biến, dễ cấu hình)
-- Mật khẩu mạnh mẫu: Thay đổi mật khẩu này theo ý bạn!
DECLARE @AppLogin NVARCHAR(100) = N'asp_landmark_user';
DECLARE @AppPassword NVARCHAR(100) = N'P@ssw0rdSecure_Landmark2026!';

IF NOT EXISTS (SELECT name FROM sys.server_principals WHERE name = @AppLogin)
BEGIN
    DECLARE @sqlCreateLogin NVARCHAR(MAX) = 
        N'CREATE LOGIN ' + QUOTENAME(@AppLogin) + 
        N' WITH PASSWORD = ''' + @AppPassword + N''', ' +
        N' CHECK_EXPIRATION = OFF, CHECK_POLICY = ON;';
    EXEC (@sqlCreateLogin);
    PRINT '-> Đã tạo SQL Login: ' + @AppLogin;
END
ELSE
BEGIN
    PRINT '-> SQL Login ' + @AppLogin + ' đã tồn tại.';
END
GO

-- Đảm bảo Login này KHÔNG BAO GIỜ bị gán vào bất kỳ Server Role nào
ALTER SERVER ROLE sysadmin DROP MEMBER [asp_landmark_user];
ALTER SERVER ROLE serveradmin DROP MEMBER [asp_landmark_user];
ALTER SERVER ROLE setupadmin DROP MEMBER [asp_landmark_user];
ALTER SERVER ROLE securityadmin DROP MEMBER [asp_landmark_user];
GO

-- 3.2. Cấu hình User và phân quyền chi tiết bên trong VietnamLandmarksDb
USE VietnamLandmarksDb;
GO

IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = N'asp_landmark_user')
BEGIN
    CREATE USER [asp_landmark_user] FOR LOGIN [asp_landmark_user];
    PRINT '-> Đã tạo Database User trong VietnamLandmarksDb.';
END
GO

-- CẤP QUYỀN VỪA ĐỦ:
-- - db_datareader: Chỉ được đọc dữ liệu (SELECT)
-- - db_datawriter: Chỉ được ghi dữ liệu (INSERT, UPDATE, DELETE)
-- - db_ddladmin: Cho phép Entity Framework Core tự động tạo/cập nhật bảng (Landmarks)
ALTER ROLE db_datareader ADD MEMBER [asp_landmark_user];
ALTER ROLE db_datawriter ADD MEMBER [asp_landmark_user];
ALTER ROLE db_ddladmin ADD MEMBER [asp_landmark_user];

-- TUYỆT ĐỐI KHÔNG CẤP: db_owner, CONTROL DATABASE
ALTER ROLE db_owner DROP MEMBER [asp_landmark_user];
GO

PRINT '=======================================================';
PRINT '4. LỰA CHỌN B: CẤU HÌNH CHO IIS APPPOOL (WINDOWS AUTHENTICATION)';
PRINT '=======================================================';
-- Nếu dùng ApplicationPoolIdentity của IIS (không cần lưu pass trong appsettings.json):
-- Bỏ comment các dòng bên dưới nếu muốn dùng Windows Auth:
/*
USE master;
GO
IF NOT EXISTS (SELECT name FROM sys.server_principals WHERE name = N'IIS APPPOOL\AspAppPool')
BEGIN
    CREATE LOGIN [IIS APPPOOL\AspAppPool] FROM WINDOWS;
END
GO
USE VietnamLandmarksDb;
GO
IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = N'IIS APPPOOL\AspAppPool')
BEGIN
    CREATE USER [IIS APPPOOL\AspAppPool] FOR LOGIN [IIS APPPOOL\AspAppPool];
END
ALTER ROLE db_datareader ADD MEMBER [IIS APPPOOL\AspAppPool];
ALTER ROLE db_datawriter ADD MEMBER [IIS APPPOOL\AspAppPool];
ALTER ROLE db_ddladmin ADD MEMBER [IIS APPPOOL\AspAppPool];
GO
*/

PRINT '=======================================================';
PRINT '5. TẠO SERVER TRIGGER GIÁM SÁT & CHẶN BẬT XP_CMDSHELL';
PRINT '=======================================================';
-- Trigger cấp Server này sẽ tự động ROLLBACK và báo động nếu có bất kỳ ai
-- (kể cả quản trị viên vô tình) cố tình thay đổi cấu hình xp_cmdshell
USE master;
GO

IF EXISTS (SELECT * FROM sys.server_triggers WHERE name = 'trg_Block_XpCmdShell_Tampering')
    DROP TRIGGER trg_Block_XpCmdShell_Tampering ON ALL SERVER;
GO

CREATE TRIGGER trg_Block_XpCmdShell_Tampering
ON ALL SERVER
FOR ALTER_INSTANCE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @EventData XML = EVENTDATA();
    DECLARE @CommandText NVARCHAR(MAX) = @EventData.value('(/EVENT_INSTANCE/TSQLCommand/CommandText)[1]', 'NVARCHAR(MAX)');

    IF LOWER(@CommandText) LIKE '%xp_cmdshell%' AND LOWER(@CommandText) LIKE '%reconfigure%'
    BEGIN
        RAISERROR(N'BẢO MẬT HỆ THỐNG: Hành vi kích hoạt hoặc can thiệp xp_cmdshell bị nghiêm cấm bởi chính sách an toàn thông tin!', 16, 1);
        ROLLBACK;
    END
END;
GO

PRINT '-> Đã kích hoạt Server Trigger trg_Block_XpCmdShell_Tampering thành công.';
PRINT '=======================================================';
PRINT 'HOÀN TẤT THIẾT LẬP BẢO MẬT SQL SERVER!';
PRINT '=======================================================';
