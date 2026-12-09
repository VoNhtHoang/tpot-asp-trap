# HƯỚNG DẪN TRIỂN KHAI ỨNG DỤNG BẢN ĐỒ DANH LAM THẮNG CẢNH LÊN IIS (WINDOWS SERVER)

Ứng dụng web ASP.NET Core 8.0 với giao diện bản đồ tương tác hiển thị danh lam thắng cảnh Việt Nam, tích hợp sẵn cơ sở dữ liệu Entity Framework Core (hỗ trợ cả **SQLite** chạy ngay lẫn **Microsoft SQL Server**).

---

## 1. CẤU TRÚC DỰ ÁN
```text
c:\Users\Administrator\Documents\asp_app\
├── AspApp.csproj                 # Tệp cấu hình dự án .NET 8.0 & EF Core NuGet packages
├── Program.cs                    # Điểm khởi chạy ứng dụng & cấu hình DbContext, IIS
├── appsettings.json              # Cấu hình Connection String & chọn DB Provider (Sqlite / SqlServer)
├── web.config                    # Cấu hình IIS In-Process Hosting Module (AspNetCoreModuleV2)
├── Data/
│   ├── AppDbContext.cs           # Entity Framework DbContext
│   └── DbInitializer.cs          # Tự động nạp 16 danh lam thắng cảnh tiêu biểu trải dài 3 miền
├── Models/
│   └── Landmark.cs               # Model dữ liệu danh lam (tọa độ, danh mục, đánh giá, giá vé...)
├── Controllers/
│   ├── HomeController.cs         # Controller điều hướng giao diện bản đồ & thông tin hệ thống
│   └── Api/
│       └── LandmarksController.cs# REST API lấy danh sách, lọc, tìm kiếm, thêm danh lam
├── Views/
│   ├── Shared/_Layout.cshtml     # Layout giao diện Bootstrap 5.3 & Leaflet.js
│   └── Home/
│       ├── Index.cshtml          # Màn hình bản đồ tương tác toàn màn hình, sidebar & bộ lọc
│       └── About.cshtml          # Màn hình kiểm tra trạng thái hosting IIS & Database
├── wwwroot/
│   ├── css/site.css              # Giao diện responsive, marker ghim màu theo từng phân loại
│   └── js/map.js                 # Xử lý bản đồ Leaflet, zoom, định vị, tìm kiếm thời gian thực
├── App_Data/                     # Nơi lưu file CSDL SQLite (vietnam_landmarks.db)
└── logs/                         # Nơi lưu stdout log khi IIS gặp sự cố khởi động
```

---

## 2. CÁC BƯỚC CÀI ĐẶT TRÊN WINDOWS SERVER (CHI TIẾT TỪNG BƯỚC)

### BƯỚC 1: Cài đặt dịch vụ IIS trên Windows Server
Mở **PowerShell với quyền Administrator** trên Windows Server và chạy lệnh sau để tự động cài đặt đầy đủ các tính năng của IIS:

```powershell
# Cài đặt IIS Role và các module liên quan
Install-WindowsFeature -Name Web-Server, `
    Web-Common-Http, `
    Web-Static-Content, `
    Web-Default-Doc, `
    Web-Dir-Browsing, `
    Web-Http-Errors, `
    Web-Http-Redirect, `
    Web-App-Dev, `
    Web-Net-Ext45, `
    Web-Asp-Net45, `
    Web-ISAPI-Ext, `
    Web-ISAPI-Filter, `
    Web-Filtering, `
    Web-Mgmt-Tools, `
    Web-Mgmt-Console -IncludeManagementTools
```

---

### BƯỚC 2: Cài đặt .NET 8.0 Hosting Bundle
> **RẤT QUAN TRỌNG:** IIS không thể tự chạy ứng dụng ASP.NET Core nếu chưa cài Hosting Bundle (chứa module `AspNetCoreModuleV2` - ANCM).

1. Tải bộ cài đặt chính thức từ Microsoft:
   - Link: https://dotnet.microsoft.com/download/dotnet/8.0 (chọn mục **Hosting Bundle** trong cột Windows).
   - Hoặc tải trực tiếp bằng lệnh PowerShell:
     ```powershell
     Invoke-WebRequest -Uri "https://download.visualstudio.microsoft.com/download/pr/4bc8fc7c-9ef4-4f90-84db-6c51478148b3/0a6c6eef92780e98031d2794eb8db770/dotnet-hosting-8.0.8-win.exe" -OutFile "$env:TEMP\dotnet-hosting-8.0.8-win.exe"
     Start-Process "$env:TEMP\dotnet-hosting-8.0.8-win.exe" -ArgumentList "/install /quiet /norestart" -Wait
     ```
2. Khởi động lại IIS để nạp module ANCM v2:
   ```powershell
   net stop was /y
   net start w3svc
   ```

---

### BƯỚC 3: Xuất bản ứng dụng (dotnet publish)
Tại thư mục mã nguồn `c:\Users\Administrator\Documents\asp_app`, chạy lệnh publish:

```powershell
# Publish sang thư mục triển khai IIS (ví dụ C:\inetpub\wwwroot\asp_app)
dotnet publish -c Release -o "C:\inetpub\wwwroot\asp_app"
```

---

### BƯỚC 4: Tạo Application Pool & Cấu hình Website trong IIS

1. Mở **Internet Information Services (IIS) Manager** (`inetmgr`).
2. **Tạo Application Pool**:
   - Ở cột bên trái, click phải vào **Application Pools** -> chọn **Add Application Pool...**
   - **Name**: `AspAppPool`
   - **.NET CLR version**: Chọn **No Managed Code** *(bắt buộc vì ASP.NET Core chạy runtime riêng)*
   - **Managed pipeline mode**: Chọn **Integrated**
   - Nhấn **OK**.
3. **Tạo Website mới**:
   - Ở cột bên trái, click phải vào **Sites** -> chọn **Add Website...**
   - **Site name**: `VietnamLandmarksMap`
   - **Application pool**: Chọn `AspAppPool` vừa tạo
   - **Physical path**: `C:\inetpub\wwwroot\asp_app`
   - **Port**: Chọn cổng (ví dụ `80` hoặc `8080`)
   - Nhấn **OK**.

*(Hoặc chạy lệnh PowerShell tự động tạo nhanh)*:
```powershell
Import-Module WebAdministration
New-WebAppPool -Name "AspAppPool"
Set-ItemProperty -Path "IIS:\AppPools\AspAppPool" -Name "managedRuntimeVersion" -Value ""
New-WebSite -Name "VietnamLandmarksMap" -Port 8080 -PhysicalPath "C:\inetpub\wwwroot\asp_app" -ApplicationPool "AspAppPool"
```

---

### BƯỚC 5: Phân quyền thư mục (Cực kỳ quan trọng đối với SQLite và Logs)
Vì ứng dụng lưu cơ sở dữ liệu vào thư mục `App_Data` và ghi log vào `logs`, bạn **bắt buộc** phải cấp quyền Ghi (Write / Modify) cho tài khoản App Pool:

```powershell
# Tạo thư mục nếu chưa tồn tại
New-Item -ItemType Directory -Force -Path "C:\inetpub\wwwroot\asp_app\App_Data"
New-Item -ItemType Directory -Force -Path "C:\inetpub\wwwroot\asp_app\logs"

# Cấp quyền Modify cho tài khoản Application Pool
icacls "C:\inetpub\wwwroot\asp_app\App_Data" /grant "IIS AppPool\AspAppPool":(OI)(CI)M /t
icacls "C:\inetpub\wwwroot\asp_app\logs" /grant "IIS AppPool\AspAppPool":(OI)(CI)M /t

# Cấp quyền đọc chung cho nhóm IIS_IUSRS
icacls "C:\inetpub\wwwroot\asp_app" /grant "IIS_IUSRS":(OI)(CI)R /t
```

---

### BƯỚC 6: Mở cổng tường lửa (Firewall)
Nếu server mở cho các máy khác trong mạng LAN hoặc Internet truy cập qua port 8080 (hoặc 80):

```powershell
New-NetFirewallRule -DisplayName "Cho phep truy cap Web Ban Do Danh Lam (Port 8080)" `
    -Direction Inbound `
    -LocalPort 8080 `
    -Protocol TCP `
    -Action Allow
```

---

## 3. CẤU HÌNH CƠ SỞ DỮ LIỆU (DATABASE CONFIGURATION)

Trong tệp `appsettings.json`, ứng dụng đã được thiết kế sẵn 2 chế độ:

### Chế độ 1: Dùng SQLite (Mặc định - Chạy ngay không cần cài SQL Server)
```json
{
  "DatabaseProvider": "Sqlite",
  "ConnectionStrings": {
    "SqliteConnection": "Data Source=App_Data/vietnam_landmarks.db"
  }
}
```
- Khi chạy lần đầu, ứng dụng sẽ **tự động tạo tệp `App_Data/vietnam_landmarks.db`** và tự động nạp 16 danh lam thắng cảnh Việt Nam.

### Chế độ 2: Dùng Microsoft SQL Server
Nếu trên Windows Server của bạn đã có cài sẵn SQL Server:
1. Mở `appsettings.json`, đổi sang:
```json
{
  "DatabaseProvider": "SqlServer",
  "ConnectionStrings": {
    "SqlServerConnection": "Server=localhost;Database=VietnamLandmarksDb;Trusted_Connection=True;MultipleActiveResultSets=true;TrustServerCertificate=True"
  }
}
```
2. Nếu dùng tài khoản sa hoặc SQL Auth:
```json
"SqlServerConnection": "Server=localhost;Database=VietnamLandmarksDb;User Id=sa;Password=MatKhauCuaBan;TrustServerCertificate=True"
```
3. Restart lại Application Pool `AspAppPool` trong IIS. Entity Framework Core sẽ tự tạo cơ sở dữ liệu `VietnamLandmarksDb` và nạp dữ liệu danh lam vào đó.

---

## 4. XỬ LÝ SỰ CỐ THƯỜNG GẶP TRÊN IIS (TROUBLESHOOTING)

| Hiện tượng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| **HTTP Error 500.19** | Chưa cài đặt ASP.NET Core Hosting Bundle | Cài đặt **.NET 8.0 Hosting Bundle** (Bước 2) và chạy `iisreset`. |
| **HTTP Error 500.30 (In-Process Startup Failure)** | Lỗi khởi động ứng dụng hoặc thiếu quyền truy cập CSDL | Mở tệp log tại `logs/stdout_*.log` để đọc thông báo exception cụ thể. |
| **SQLite error: "attempt to write a readonly database"** | Thiếu quyền ghi thư mục `App_Data` | Chạy lệnh `icacls` ở Bước 5 để cấp quyền cho `IIS AppPool\AspAppPool`. |
| **Không tải được bản đồ** | Máy chủ Windows Server không có Internet | Bản đồ sử dụng gạch tile của OpenStreetMap. Cần đảm bảo server hoặc máy client có kết nối Internet để tải ảnh nền bản đồ. |
| **HTTP Error 502.5** | Sai đường dẫn tệp thực thi hoặc sai phiên bản .NET | Kiểm tra tệp `web.config` đảm bảo thẻ `<aspNetCore processPath="dotnet" arguments=".\AspApp.dll" ...>` khớp với tên tệp dll publish. |
