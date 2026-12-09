-- ==============================================================================
-- KICH BAN THIET LAP BANG MOI (CANARY TABLE) TRONG SQL SERVER (UTC+7)
-- ==============================================================================
USE VietnamLandmarksDb;
GO

-- 1. BANG MOI (CANARY / HONEYPOT TABLE): Ke tan cong quet DB se thay bang nay rat hap dan
IF OBJECT_ID('dbo.tbl_canary_admin_credentials', 'U') IS NOT NULL
    DROP TABLE dbo.tbl_canary_admin_credentials;
GO

CREATE TABLE dbo.tbl_canary_admin_credentials (
    Id INT IDENTITY(1,1) PRIMARY KEY,
    Username NVARCHAR(100) NOT NULL,
    PasswordHash NVARCHAR(255) NOT NULL,
    Email NVARCHAR(150) NOT NULL,
    ApiKey NVARCHAR(100) NOT NULL,
    Role NVARCHAR(50) NOT NULL,
    LastLogin DATETIME DEFAULT GETDATE(),
    CanaryToken NVARCHAR(100) DEFAULT 'CANARY_VNL_TOKEN_94819'
);
GO

-- Nap tai khoan moi hap dan
INSERT INTO dbo.tbl_canary_admin_credentials (Username, PasswordHash, Email, ApiKey, Role)
VALUES 
(N'superadmin', N'$2a$12$K89FakeHashSuperAdminTokenCanary987213', N'superadmin@vietnamlandmarks.vn', N'live_sec_canary_9481928374', N'SuperAdmin'),
(N'backup_sysadmin', N'$2a$12$M12FakeHashBackupAdminTokenCanary12345', N'backup_sys@vietnamlandmarks.vn', N'live_sec_canary_1029384756', N'SystemAdmin');
GO

-- 2. BANG LUU NHAT KY BAY BAO MAT (HONEYPOT AUDIT TABLE) - GHI THEO GIO UTC+7
IF OBJECT_ID('dbo.tbl_honeypot_security_logs', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.tbl_honeypot_security_logs (
        LogId INT IDENTITY(1,1) PRIMARY KEY,
        EventTime DATETIME DEFAULT GETDATE(),
        EventType NVARCHAR(100),
        TargetTable NVARCHAR(100),
        ExecutedBy NVARCHAR(100),
        HostName NVARCHAR(100),
        ProgramName NVARCHAR(255),
        AlertLevel NVARCHAR(50),
        Details NVARCHAR(MAX)
    );
END
GO

-- 3. TRIGGER CANARY TRAP: Phat hien moi hanh vi can thiep vao bang moi (UTC+7 Logging)
IF OBJECT_ID('dbo.trg_Canary_Admin_Credentials_Trap', 'TR') IS NOT NULL
    DROP TRIGGER dbo.trg_Canary_Admin_Credentials_Trap;
GO

CREATE TRIGGER dbo.trg_Canary_Admin_Credentials_Trap
ON dbo.tbl_canary_admin_credentials
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @operation NVARCHAR(50);
    IF EXISTS (SELECT * FROM inserted) AND EXISTS (SELECT * FROM deleted)
        SET @operation = 'UPDATE';
    ELSE IF EXISTS (SELECT * FROM inserted)
        SET @operation = 'INSERT';
    ELSE
        SET @operation = 'DELETE';

    -- Ghi log vao bang bao mat theo gio he thong UTC+7
    INSERT INTO dbo.tbl_honeypot_security_logs (EventTime, EventType, TargetTable, ExecutedBy, HostName, ProgramName, AlertLevel, Details)
    VALUES (
        GETDATE(),
        @operation,
        'tbl_canary_admin_credentials',
        SYSTEM_USER,
        HOST_NAME(),
        PROGRAM_NAME(),
        'CRITICAL_ALERT',
        N'CANH BAO XAM NHAP: Phat hien hanh vi can thiep vao bang moi Canary Credentials (UTC+7)!'
    );

    PRINT 'SECURITY EVENT LOGGED: Access to canary table detected (UTC+7).';
END;
GO

-- Cap quyen SELECT/INSERT/UPDATE cho user ung dung de neu bi SQLi thi trigger van ghi nhan duoc
GRANT SELECT, INSERT, UPDATE, DELETE ON dbo.tbl_canary_admin_credentials TO [IIS APPPOOL\AspAppPool];
GRANT SELECT, INSERT ON dbo.tbl_honeypot_security_logs TO [IIS APPPOOL\AspAppPool];
GO

PRINT '-> Da thiet lap bang moi Canary tbl_canary_admin_credentials theo UTC+7 thanh cong!';
