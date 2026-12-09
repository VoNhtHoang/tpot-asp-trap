# ==============================================================================
# SCRIPT TẠO TỆP DOCX CHUẨN OPENXML: HƯỚNG DẪN ỨNG DỤNG, BẪY TRAP & FILEBEAT
# ==============================================================================

$docsFolder = "c:\Users\Administrator\Documents\asp_app\docs"
$tempFolder = Join-Path $env:TEMP "docx_build_$(Get-Random)"
$outputDocx = Join-Path $docsFolder "Tai_Lieu_Ung_Dung_Trap_Va_Filebeat.docx"

if (Test-Path $tempFolder) { Remove-Item -Recurse -Force $tempFolder }
if (Test-Path $outputDocx) { Remove-Item -Force $outputDocx }

New-Item -ItemType Directory -Force (Join-Path $tempFolder "_rels") | Out-Null
New-Item -ItemType Directory -Force (Join-Path $tempFolder "word\_rels") | Out-Null

# 1. [Content_Types].xml
$contentTypes = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>
"@
[System.IO.File]::WriteAllText((Join-Path $tempFolder "[Content_Types].xml"), $contentTypes, [System.Text.Encoding]::UTF8)

# 2. _rels/.rels
$pkgRels = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"@
[System.IO.File]::WriteAllText((Join-Path $tempFolder "_rels\.rels"), $pkgRels, [System.Text.Encoding]::UTF8)

# 3. word/_rels/document.xml.rels
$docRels = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>
"@
[System.IO.File]::WriteAllText((Join-Path $tempFolder "word\_rels\document.xml.rels"), $docRels, [System.Text.Encoding]::UTF8)

# 4. word/styles.xml
$styles = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
        <w:sz w:val="22"/>
        <w:szCs w:val="22"/>
        <w:color w:val="333333"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:pPr>
      <w:spacing w:line="276" w:lineRule="auto" w:after="120"/>
    </w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:pPr>
      <w:spacing w:before="240" w:after="120"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Arial" w:hAnsi="Arial"/>
      <w:b/>
      <w:color w:val="1E3A8A"/>
      <w:sz w:val="32"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:pPr>
      <w:spacing w:before="180" w:after="80"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Arial" w:hAnsi="Arial"/>
      <w:b/>
      <w:color w:val="0D6EFD"/>
      <w:sz w:val="26"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/>
    <w:pPr>
      <w:spacing w:before="120" w:after="60"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Arial" w:hAnsi="Arial"/>
      <w:b/>
      <w:color w:val="0F172A"/>
      <w:sz w:val="24"/>
    </w:rPr>
  </w:style>
</w:styles>
"@
[System.IO.File]::WriteAllText((Join-Path $tempFolder "word\styles.xml"), $styles, [System.Text.Encoding]::UTF8)

# 5. Xây dựng nội dung word/document.xml
$sb = [System.Text.StringBuilder]::new()
[void]$sb.AppendLine('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>')
[void]$sb.AppendLine('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">')
[void]$sb.AppendLine('<w:body>')

function Add-Title ($text) {
    [void]$sb.AppendLine("<w:p><w:pPr><w:jc w:val='center'/><w:spacing w:before='200' w:after='200'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Arial' w:hAnsi='Arial'/><w:b/><w:sz w:val='44'/><w:color w:val='1E3A8A'/></w:rPr><w:t>$text</w:t></w:r></w:p>")
}

function Add-Subtitle ($text) {
    [void]$sb.AppendLine("<w:p><w:pPr><w:jc w:val='center'/><w:spacing w:after='300'/></w:pPr><w:r><w:rPr><w:i/><w:sz w:val='24'/><w:color w:val='64748B'/></w:rPr><w:t>$text</w:t></w:r></w:p>")
}

function Add-H1 ($text) {
    [void]$sb.AppendLine("<w:p><w:pPr><w:pStyle w:val='Heading1'/></w:pPr><w:r><w:t>$text</w:t></w:r></w:p>")
}

function Add-H2 ($text) {
    [void]$sb.AppendLine("<w:p><w:pPr><w:pStyle w:val='Heading2'/></w:pPr><w:r><w:t>$text</w:t></w:r></w:p>")
}

function Add-H3 ($text) {
    [void]$sb.AppendLine("<w:p><w:pPr><w:pStyle w:val='Heading3'/></w:pPr><w:r><w:t>$text</w:t></w:r></w:p>")
}

function Add-P ($text) {
    [void]$sb.AppendLine("<w:p><w:r><w:t>$text</w:t></w:r></w:p>")
}

function Add-Bullet ($boldText, $text) {
    [void]$sb.AppendLine("<w:p><w:pPr><w:ind w:left='360'/><w:spacing w:after='60'/></w:pPr><w:r><w:rPr><w:b/><w:color w:val='0D6EFD'/></w:rPr><w:t>&#8226; ${boldText}: </w:t></w:r><w:r><w:t>$text</w:t></w:r></w:p>")
}

function Add-CodeBlock ($codeLines) {
    [void]$sb.AppendLine("<w:tbl>")
    [void]$sb.AppendLine("<w:tblPr><w:tblW w:w='5000' w:type='pct'/><w:tblBorders><w:top w:val='single' w:sz='8' w:space='0' w:color='CBD5E1'/><w:left w:val='single' w:sz='24' w:space='0' w:color='0D6EFD'/><w:bottom w:val='single' w:sz='8' w:space='0' w:color='CBD5E1'/><w:right w:val='single' w:sz='8' w:space='0' w:color='CBD5E1'/></w:tblBorders><w:shd w:val='clear' w:color='auto' w:fill='F8FAFC'/></w:tblPr>")
    [void]$sb.AppendLine("<w:tr><w:tc><w:tcPr><w:tcMar><w:top w:w='120'/><w:left w:w='160'/><w:bottom w:w='120'/><w:right w:w='160'/></w:tcMar></w:tcPr>")
    foreach ($line in $codeLines) {
        $encoded = [System.Security.SecurityElement]::Escape($line)
        [void]$sb.AppendLine("<w:p><w:pPr><w:spacing w:after='20'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Consolas' w:hAnsi='Consolas'/><w:sz w:val='18'/><w:color w:val='0F172A'/></w:rPr><w:t xml:space='preserve'>$encoded</w:t></w:r></w:p>")
    }
    [void]$sb.AppendLine("</w:tc></w:tr></w:tbl>")
    [void]$sb.AppendLine("<w:p><w:pPr><w:spacing w:after='80'/></w:pPr></w:p>")
}

# --- BẮT ĐẦU NỘI DUNG TÀI LIỆU ---

Add-Title "TÀI LIỆU KỸ THUẬT HỆ THỐNG"
Add-Subtitle "ỨNG DỤNG BẢN ĐỒ DANH LAM, HỆ THỐNG BẪY AN NINH (HONEYPOT) VÀ CẤU HÌNH FILEBEAT ĐẨY LOG"

# PHẦN 1
Add-H1 "PHẦN 1: TỔNG QUAN ỨNG DỤNG BẢN ĐỒ DANH LAM VIỆT NAM (ASP.NET CORE 8.0)"
Add-P "Ứng dụng Vietnam Landmarks Map được phát triển trên nền tảng ASP.NET Core 8.0 với mô hình MVC kết hợp RESTful API. Hệ thống cung cấp trải nghiệm bản đồ tương tác hiển thị các địa danh du lịch, di tích lịch sử và danh lam thắng cảnh tiêu biểu trên cả nước."

Add-H2 "1.1. Kiến trúc Triển khai trên IIS (Internet Information Services)"
Add-Bullet "Web Server" "IIS 10 trên nền tảng Windows Server 2019 Standard."
Add-Bullet "Hosting Model" "In-Process Hosting thông qua module AspNetCoreModuleV2 (ANCM) chính thức của Microsoft, mang lại hiệu năng cao và độ trễ phản hồi thấp nhất."
Add-Bullet "Application Pool" "AspAppPool được cấu hình chế độ .NET CLR Version = No Managed Code, chạy dưới danh tính tài khoản ảo ApplicationPoolIdentity (IIS APPPOOL\AspAppPool)."
Add-Bullet "Binding mạng" "Lắng nghe đồng thời trên Cổng 80 (cổng HTTP chuẩn) và Cổng 8080. Cả hai cổng đã được mở trên Windows Firewall."
Add-Bullet "Thư mục triển khai" "C:\inetpub\wwwroot\asp_app với đầy đủ quyền Modify cho tài khoản IIS APPPOOL\AspAppPool."

Add-H2 "1.2. Kết nối Cơ sở Dữ liệu & Cơ chế Phòng chống Lạm dụng xp_cmdshell"
Add-P "Để giải quyết triệt để nguy cơ kẻ tấn công lạm dụng thủ tục hệ thống xp_cmdshell để chiếm quyền điều khiển hệ điều hành (RCE), hệ thống áp dụng nguyên tắc Đặc quyền tối thiểu (Principle of Least Privilege):"
Add-Bullet "Cơ sở dữ liệu" "Microsoft SQL Server (instance SQLEXPRESS) lưu trữ Database VietnamLandmarksDb."
Add-Bullet "Phương thức xác thực" "Windows Authentication (Integrated Security). Ứng dụng kết nối trực tiếp bằng danh tính IIS APPPOOL\AspAppPool mà hoàn toàn không cần lưu trữ tài khoản mật khẩu dạng văn bản thô trong tệp appsettings.json."
Add-Bullet "Phân quyền tối thiểu" "Tài khoản IIS APPPOOL\AspAppPool chỉ được gán các vai trò db_datareader, db_datawriter, db_ddladmin trong đúng CSDL VietnamLandmarksDb. Tuyệt đối không được cấp vai trò sysadmin hoặc quyền ALTER SETTINGS ở cấp Server."
Add-Bullet "Vô hiệu hóa xp_cmdshell" "Thủ tục xp_cmdshell được đặt về 0 và chặn quyền thực thi (DENY EXECUTE) đối với vai trò PUBLIC. Một DDL Trigger cấp Server (trg_Block_XpCmdShell_Tampering) được kích hoạt để tự động ROLLBACK mọi hành vi can thiệp vào xp_cmdshell."

# PHẦN 2
Add-H1 "PHẦN 2: HỆ THỐNG BẪY AN NINH CHUYÊN SÂU (APPLICATION HONEYPOT TRAPS)"
Add-P "Hệ thống bẫy được thiết kế gắn liền với ứng dụng web nhằm chủ động đánh lừa, phát hiện và thu thập dấu vết của botnet, scanner và tin tặc ngay khi chúng bắt đầu thăm dò:"

Add-H2 "2.1. Bẫy 1: Decoy Endpoints & URL Traps (Đường dẫn mồi)"
Add-Bullet "Cổng đăng nhập giả lập" "GET và POST tại /admin/login và /admin hiển thị giao diện đăng nhập CMS giả lập chuyên nghiệp. Áp dụng cơ chế Tarpit làm trễ phản hồi nhằm tiêu hao tài nguyên của công cụ quét brute-force."
Add-Bullet "Các tệp tin cấu hình mồi" "Giả lập sự tồn tại của /.env, /appsettings.bak, /web.config.bak, /db_backup.sql, /.git/config. Bất kỳ yêu cầu tải các file này đều bị ghi nhận cảnh báo mức CRITICAL."
Add-Bullet "Decoy API" "Các endpoint /api/v1/auth/admin-token và /api/v1/internal/config bẫy các script khai thác API tự động."
Add-Bullet "Liên kết tàng hình (Invisible Crawler Trap)" "Chèn một thẻ liên kết ẩn <a href='/admin/system-backup'> tại chân trang web. Người dùng thông thường không nhìn thấy, nhưng các công cụ cào web tự động (Web Scrapers/Crawlers) đọc mã nguồn HTML sẽ click vào và bị nhận diện ngay lập tức."

Add-H2 "2.2. Bẫy 2: Canary Accounts (Tài khoản mồi)"
Add-Bullet "Danh sách tài khoản mồi" "superadmin@vietnamlandmarks.vn, superadmin, sysadmin, backup_root, canary_admin."
Add-Bullet "Cơ chế phát hiện" "Các tài khoản này không được sử dụng cho bất kỳ hoạt động nghiệp vụ nào. Bất kỳ yêu cầu xác thực nào nhắm vào các tài khoản này lập tức kích hoạt sự kiện cảnh báo canary_account_bruteforce_detected mức CRITICAL."

Add-H2 "2.3. Bẫy 3: Honeypot Parameters (Tham số bẫy)"
Add-Bullet "Biểu mẫu ẩn (Form Hidden Fields)" "Trong form thêm mới danh lam, hệ thống nhúng các trường ẩn CSS: is_admin_override, sql_debug_query. Bot quét form tự động sẽ autofill các trường này; khi API nhận diện có dữ liệu trong trường ẩn, request lập tức bị từ chối với HTTP 400 và ghi log form_honeypot_parameter_tampering."
Add-Bullet "URL Query Parameters" "Bắt các tham số URL đáng ngờ: ?debug_mode=, ?admin_override=, ?sql_test=, ?cmd=, ?exec=."

Add-H2 "2.4. Bẫy 4: Database Canary Table trong SQL Server"
Add-Bullet "Bảng mồi" "Bảng dbo.tbl_canary_admin_credentials trong CSDL VietnamLandmarksDb chứa thông tin tài khoản và API Key giả mạo."
Add-Bullet "Trigger giám sát" "Trigger dbo.trg_Canary_Admin_Credentials_Trap tự động ghi lại lịch sử thao tác vào bảng nhật ký an ninh dbo.tbl_honeypot_security_logs."
Add-Bullet "Bẫy trinh sát qua API" "Bộ lọc tìm kiếm của API tự động nhận diện các từ khóa dò cấu trúc CSDL như tbl_canary, union select, sysobjects, sys.tables để phát hiện sớm các cuộc tấn công SQL Injection."

Add-H2 "2.5. Định dạng Nhật ký Bẫy (Log Format)"
Add-P "Toàn bộ sự kiện bẫy được xuất ra tệp C:\Honeypot\logs\app_traps.log dưới định dạng NDJSON (Newline Delimited JSON):"
$sampleJson = @(
    '{',
    '  "@timestamp": "2026-11-14T05:54:50.550Z",',
    '  "log_type": "honeypot",',
    '  "trap_category": "canary_account",',
    '  "alert_level": "CRITICAL",',
    '  "action": "canary_account_bruteforce_detected",',
    '  "attacker_ip": "172.30.25.100",',
    '  "http_method": "POST",',
    '  "requested_url": "/admin/login",',
    '  "host": "WIN-L4JNGE96G9F",',
    '  "details": {',
    '    "attempted_username": "superadmin@vietnamlandmarks.vn",',
    '    "is_canary_account": true',
    '  }',
    '}'
)
Add-CodeBlock $sampleJson

# PHẦN 3
Add-H1 "PHẦN 3: CẤU HÌNH FILEBEAT ĐẨY LOG VỀ LOGSTASH (172.30.25.10:5044)"
Add-P "Filebeat 8.15.3 được cài đặt dưới dạng một Windows Service chính thức tại thư mục C:\Program Files\Filebeat, có nhiệm vụ giám sát theo thời gian thực và đẩy log về Logstash."

Add-H2 "3.1. Cấu hình Chi tiết Tệp filebeat.yml"
Add-P "Nội dung tệp cấu hình chuẩn tại C:\Program Files\Filebeat\filebeat.yml:"
$filebeatYml = @(
    'filebeat.inputs:',
    '  # 1. Thu thập Log Trap Honeypot (Tự động bóc tách JSON)',
    '  - type: filestream',
    '    id: honeypot-traps-log',
    '    enabled: true',
    '    paths:',
    '      - C:\Honeypot\logs\*.log',
    '    fields:',
    '      log_source: "honeypot_trap"',
    '      app_name: "vietnam_landmarks_map"',
    '      environment: "production"',
    '    fields_under_root: true',
    '    parsers:',
    '      - ndjson:',
    '          target: ""',
    '          overwrite_keys: true',
    '',
    '  # 2. Thu thập Log IIS W3C Web Access',
    '  - type: filestream',
    '    id: iis-w3c-access-log',
    '    enabled: true',
    '    paths:',
    '      - C:\inetpub\logs\LogFiles\W3SVC*\*.log',
    '    exclude_lines: [^#]',
    '    fields:',
    '      log_source: "iis_access"',
    '      app_name: "vietnam_landmarks_map"',
    '    fields_under_root: true',
    '',
    '  # 3. Thu thập Log IIS HTTP.sys Error',
    '  - type: filestream',
    '    id: iis-httperr-log',
    '    enabled: true',
    '    paths:',
    '      - C:\Windows\System32\LogFiles\HTTPERR\*.log',
    '    exclude_lines: [^#]',
    '    fields:',
    '      log_source: "iis_httperr"',
    '    fields_under_root: true',
    '',
    '  # 4. Thu thập Log ASP.NET stdout',
    '  - type: filestream',
    '    id: aspnet-stdout-log',
    '    enabled: true',
    '    paths:',
    '      - C:\inetpub\wwwroot\asp_app\logs\*.log',
    '    fields:',
    '      log_source: "aspnet_stdout"',
    '    fields_under_root: true',
    '',
    'output.logstash:',
    '  hosts: ["172.30.25.10:5044"]',
    '  worker: 2',
    '  bulk_max_size: 2048',
    '  ssl:',
    '    enabled: true',
    '    certificate_authorities: ["C:/Program Files/Filebeat/certs/tpot.crt"]',
    '    verification_mode: "full"',
    '',
    'logging.level: info',
    'logging.to_files: true',
    'logging.files:',
    '  path: C:\ProgramData\filebeat\logs',
    '  name: filebeat',
    '  keepfiles: 7'
)
Add-CodeBlock $filebeatYml

Add-H2 "3.2. Phân tích Nguyên nhân & Cách Khắc phục Lỗi 1053"
Add-Bullet "Hiện tượng" "Khi chạy lệnh Start-Service filebeat, Windows báo lỗi: Error 1053: The service did not respond to the start or control request in a timely fashion."
Add-Bullet "Cơ chế của Windows" "Windows Service Control Manager (SCM) dành tối đa 30 giây để chờ dịch vụ bắt tay (handshake) và chuyển sang trạng thái SERVICE_RUNNING. Nếu tiến trình bị crash đột ngột ngay khi nạp cấu hình, SCM sẽ hết hạn chờ (timeout) và báo lỗi 1053."
Add-Bullet "Nguyên nhân thực tế" "Trong tệp filebeat.yml, đường dẫn chứng chỉ ban đầu được cấu hình dưới dạng tương đối: certificate_authorities: [certs/tpot.crt]. Khi chạy dưới dạng Windows Service, thư mục làm việc mặc định là C:\Windows\System32, do đó Filebeat tìm tệp tại C:\Windows\System32\certs\tpot.crt và báo lỗi The system cannot find the path specified, làm tiến trình dừng đột ngột."
Add-Bullet "Giải pháp" "Cập nhật đường dẫn chứng chỉ thành đường dẫn tuyệt đối: C:/Program Files/Filebeat/certs/tpot.crt. Sau khi điều chỉnh, dịch vụ đã khởi động ngay lập tức và hoàn tất bắt tay TLSv1.3 với Logstash."

Add-H2 "3.3. Các Lệnh Quản trị Filebeat Cần Nhớ (PowerShell)"
$cmdList = @(
    '# Kiểm tra trạng thái dịch vụ',
    'Get-Service filebeat',
    '',
    '# Khởi động / Khởi động lại dịch vụ',
    'Restart-Service filebeat',
    '',
    '# Kiểm tra cú pháp cấu hình YAML',
    'cd "C:\Program Files\Filebeat"',
    '.\filebeat.exe test config -c "filebeat.yml"',
    '',
    '# Kiểm tra kết nối mạng và bắt tay SSL tới Logstash',
    '.\filebeat.exe test output -c "filebeat.yml"',
    '',
    '# Xem nhật ký thực thi của Filebeat',
    'Get-Content (Get-ChildItem "C:\ProgramData\filebeat\logs\filebeat*.ndjson" | Select-Object -Last 1).FullName -Tail 20'
)
Add-CodeBlock $cmdList

[void]$sb.AppendLine('</w:body>')
[void]$sb.AppendLine('</w:document>')

Set-Content -Path (Join-Path $tempFolder "word\document.xml") -Value ($sb.ToString()) -Encoding UTF8

# 6. Đóng gói thành file .docx
[System.Reflection.Assembly]::LoadWithPartialName("System.IO.Compression.FileSystem") | Out-Null
[System.IO.Compression.ZipFile]::CreateFromDirectory($tempFolder, $outputDocx)

Remove-Item -Recurse -Force $tempFolder

Write-Host "-> ĐÃ XUẤT THÀNH CÔNG FILE DOCX TẠI: $outputDocx" -ForegroundColor Green
Get-Item $outputDocx | Select-Object Name, Length, LastWriteTime
