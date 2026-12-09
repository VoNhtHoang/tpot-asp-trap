# HỆ THỐNG BẪY AN NINH (HONEYPOT TRAPS) & FILEBEAT ĐẨY LOG VỀ LOGSTASH

Tài liệu này mô tả chi tiết các loại bẫy Honeypot gắn liền với ứng dụng **Vietnam Landmarks Map** và cấu hình **Filebeat** đẩy log về Logstash tại `172.30.25.10:5044`.

---

## 1. TỔNG QUAN CÁC LOẠI BẪY (APPLICATION HONEYPOT TRAPS)

Hệ thống đã triển khai 4 tầng bẫy chuyên sâu gắn trực tiếp vào ứng dụng ASP.NET Core và SQL Server:

### 🍯 Bẫy 1: Decoy Endpoints & URL Traps (Các đường dẫn mồi)
Kẻ tấn công/botnet khi quét web thường tìm kiếm các trang quản trị hoặc file nhạy cảm:
* **Cổng đăng nhập quản trị mồi**: `GET /admin/login` và `GET /admin`
  - Giao diện đăng nhập CMS giả lập chân thực (`Vietnam Landmarks Internal Portal`).
  - Khi attacker cố tình nhập tài khoản/mật khẩu, hệ thống âm thầm ghi lại IP, User-Agent, Username, Password và làm trễ phản hồi (Tarpit) để làm chậm tốc độ brute-force.
* **Các file nhạy cảm mồi**: `/.env`, `/appsettings.bak`, `/web.config.bak`, `/db_backup.sql`, `/.git/config`.
  - Mọi request tải trộm các file này đều bị ghi nhận cảnh báo `CRITICAL` và trả về 404/403.
* **Decoy API**: `/api/v1/auth/admin-token`, `/api/v1/internal/config`.
* **Link bẫy tàng hình (Invisible Crawler Trap)**:
  - Một thẻ link ẩn `<a href="/admin/system-backup" style="display:none !important;" rel="nofollow">` được chèn vào chân trang web.
  - Người dùng bình thường không thể nhìn thấy hay click vào.
  - Chỉ có các botnet, web scraper tự động đọc mã nguồn HTML và click vào link ngầm mới kích hoạt bẫy này -> Nhận diện ngay lập tức kẻ quét web độc hại!

---

### 👤 Bẫy 2: Canary Accounts (Tài khoản mồi)
Hệ thống giám sát các tài khoản quản trị mồi đặc biệt:
* Danh sách Canary Accounts:
  - `superadmin@vietnamlandmarks.vn`
  - `superadmin`
  - `admin`
  - `sysadmin`
  - `backup_root`
  - `backup_operator`
* **Cơ chế hoạt động**: Bất kỳ hành vi gửi request POST lên `/admin/login` hoặc `/api/v1/auth/admin-token` sử dụng các tài khoản trên đều bị kích hoạt sự kiện cảnh báo `canary_account_bruteforce_detected` với độ ưu tiên `CRITICAL`.

---

### 🪤 Bẫy 3: Honeypot Parameters (Tham số bẫy)
Bẫy các công cụ quét form tự động và kẻ tấn công chỉnh sửa gói tin HTTP:
* **Trong biểu mẫu (Form Hidden Fields)**:
  - Form thêm danh lam mới chứa các trường ẩn: `is_admin_override`, `sql_debug_query`.
  - Người dùng thật không nhìn thấy các trường này nên để trống.
  - Nếu botnet hoặc hacker cố tình truyền giá trị vào các trường này -> Hệ thống từ chối với HTTP 400 và ghi log cảnh báo `form_honeypot_parameter_tampering`.
* **Trong URL Query String**:
  - Tự động bắt các tham số dò lỗi: `?debug_mode=`, `?admin_override=`, `?sql_test=`, `?cmd=`, `?exec=`.

---

### 🗄️ Bẫy 4: Database Canary Table trong SQL Server
Trong CSDL `VietnamLandmarksDb` đã được tạo bảng mồi:
* Tên bảng: **`dbo.tbl_canary_admin_credentials`**
  - Chứa các bản ghi mật khẩu và API key mồi (`superadmin`, `backup_sysadmin`).
* **Trigger giám sát**: `dbo.trg_Canary_Admin_Credentials_Trap`
  - Tự động ghi nhận mọi hành vi `INSERT, UPDATE, DELETE` vào bảng bảo mật `dbo.tbl_honeypot_security_logs`.
* **Bẫy trinh sát qua API**:
  - Nếu attacker khai thác tìm kiếm trên web với từ khóa chứa `tbl_canary`, `union select`, `xp_cmdshell`, `sys.tables` -> Ứng dụng kích hoạt cảnh báo `sql_recon_canary_triggered`.

---

## 2. NHẬT KÝ BẪY (HONEYPOT LOG FORMAT)

Toàn bộ các sự kiện bẫy trên được ghi tự động vào:
📁 **`C:\Honeypot\logs\app_traps.log`**

Định dạng chuẩn JSON Lines (NDJSON), ví dụ:
```json
{
  "@timestamp": "2026-11-14T05:54:50.550Z",
  "log_type": "honeypot",
  "trap_category": "canary_account",
  "alert_level": "CRITICAL",
  "action": "canary_account_bruteforce_detected",
  "attacker_ip": "192.168.1.100",
  "http_method": "POST",
  "requested_url": "/admin/login",
  "user_agent": "Mozilla/5.0 ...",
  "host": "WIN-L4JNGE96G9F",
  "details": {
    "attempted_username": "superadmin@vietnamlandmarks.vn",
    "password_length": 17,
    "is_canary_account": true,
    "password_preview": "Ha***"
  }
}
```

---

## 3. CẤU HÌNH FILEBEAT ĐẨY LOG VỀ LOGSTASH

* **Thư mục cài đặt**: `C:\Program Files\Filebeat`
* **Tệp cấu hình**: `C:\Program Files\Filebeat\filebeat.yml`
* **Dịch vụ Windows**: Đã cài đặt và đang chạy tự động dưới tên dịch vụ `filebeat`.

### Các luồng log được Filebeat thu thập:
1. **Honeypot Trap Logs**: `C:\Honeypot\logs\*.log` (`log_source: "honeypot_trap"`) -> Tự động giải mã JSON.
2. **IIS W3C Access Logs**: `C:\inetpub\logs\LogFiles\W3SVC*\*.log` (`log_source: "iis_access"`).
3. **ASP.NET Core Stdout Logs**: `C:\inetpub\wwwroot\asp_app\logs\*.log` (`log_source: "aspnet_stdout"`).

### Đích đến Logstash:
```yaml
output.logstash:
  hosts: ["172.30.25.10:5044"]
  worker: 2
  bulk_max_size: 2048

  # Cấu hình SSL/TLS (Bật khi bạn đã sẵn sàng thêm chứng chỉ):
  # ssl:
  #   enabled: true
  #   certificate_authorities: ["C:/Program Files/Filebeat/certs/ca.crt"]
  #   certificate: "C:/Program Files/Filebeat/certs/client.crt"
  #   key: "C:/Program Files/Filebeat/certs/client.key"
  #   verification_mode: "full"
```

### Các lệnh quản lý Filebeat qua PowerShell (Admin):
* Kiểm tra trạng thái dịch vụ: `Get-Service filebeat`
* Khởi động lại dịch vụ: `Restart-Service filebeat`
* Kiểm tra cú pháp cấu hình:
  ```powershell
  cd "C:\Program Files\Filebeat"
  .\filebeat.exe test config -c "filebeat.yml"
  ```
* Xem log hoạt động của Filebeat:
  ```powershell
  Get-Content (Get-ChildItem "C:\ProgramData\filebeat\logs\filebeat*.ndjson" | Select-Object -Last 1).FullName -Tail 20
  ```
