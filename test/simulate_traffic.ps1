# ==============================================================================
# SCRIPT MO PHONG LUU LUONG NGAU NHIEN: LUU LUONG BINH THUONG XEN KE BAY TRAP
# ==============================================================================

[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [int]$Count = 25,                     # So luong request can tao

    [Parameter()]
    [switch]$Continuous,                  # Chay lien tuc khong dung

    [Parameter()]
    [int]$DelayMinMs = 150,               # Do tre ngau nhien toi thieu (ms)

    [Parameter()]
    [int]$DelayMaxMs = 800,               # Do tre ngau nhien toi da (ms)

    [Parameter()]
    [int]$TrapPercent = 40,               # Ty le phan tram request roi vao bay Trap

    [Parameter()]
    [string]$BaseUrl = "http://localhost" # Dia chi may chu web
)

# 1. DANH SACH USER-AGENT
$NormalUserAgents = @(
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:130.0) Gecko/20100101 Firefox/130.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_6_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
    "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.6613.88 Mobile Safari/537.36"
)

$HackerUserAgents = @(
    "sqlmap/1.8.8#stable (https://sqlmap.org)",
    "Nikto/2.1.6",
    "python-requests/2.32.3",
    "Go-http-client/1.1",
    "curl/8.9.1",
    "DirBuster-1.0-RC1 (http://www.owasp.org/)",
    "Gobuster/v3.6"
)

# Danh sach dai IP gia lap thuc te
$PublicIPPool = @(
    "113.161.45.89", "14.226.12.190", "118.69.231.4", "103.199.32.15",
    "45.33.32.156", "185.220.101.5", "194.26.29.112", "89.248.165.77",
    "167.99.145.22", "198.199.88.45", "104.244.78.33", "185.196.220.14"
)

# Danh sach tim kiem & danh muc
$NormalSearchTerms = @("Ha Noi", "Ha Long", "Hue", "Da Nang", "Phu Quoc", "Trang An", "Hoi An", "Fansipan", "Can Tho", "Sapa", "Nha Trang")
$Categories = @("Tat ca", "Thien nhien", "Lich su - Van hoa", "Tam linh", "Du lich & Nghi duong")
$Regions = @("Tat ca", "Mien Bac", "Mien Trung", "Mien Nam")

function Send-SafeRequest {
    param(
        [string]$Url,
        [string]$Method = "GET",
        [hashtable]$Headers,
        [object]$Body = $null,
        [string]$ContentType = $null
    )
    $code = 0
    try {
        $p = @{
            Uri             = $Url
            Method          = $Method
            Headers         = $Headers
            UseBasicParsing = $true
            TimeoutSec      = 8
            ErrorAction     = "Stop"
        }
        if ($Body) { $p["Body"] = $Body }
        if ($ContentType) { $p["ContentType"] = $ContentType }

        $resp = Invoke-WebRequest @p
        $code = $resp.StatusCode
    } catch {
        if ($_.Exception.Response) {
            $code = [int]$_.Exception.Response.StatusCode
        } else {
            $code = 500
        }
    }
    return $code
}

# 2. REQUEST NGUOI DUNG BINH THUONG
function Invoke-NormalRequest {
    $ua = $NormalUserAgents | Get-Random
    $ip = $PublicIPPool | Get-Random
    $h = @{
        "User-Agent"      = $ua
        "X-Forwarded-For" = $ip
    }

    $rnd = Get-Random -Minimum 1 -Maximum 7

    switch ($rnd) {
        1 {
            $st = Send-SafeRequest -Url "$BaseUrl/" -Headers $h
            return @{ 'Status' = $st; 'Type' = "NORMAL"; 'Action' = "Xem trang chu ban do (GET /)" }
        }
        2 {
            $st = Send-SafeRequest -Url "$BaseUrl/Home/About" -Headers $h
            return @{ 'Status' = $st; 'Type' = "NORMAL"; 'Action' = "Xem trang thong tin he thong (/Home/About)" }
        }
        3 {
            $t = $NormalSearchTerms | Get-Random
            $enc = [System.Uri]::EscapeDataString($t)
            $st = Send-SafeRequest -Url "$BaseUrl/api/landmarks?search=$enc" -Headers $h
            return @{ 'Status' = $st; 'Type' = "NORMAL"; 'Action' = "Tim kiem danh lam '$t' (API)" }
        }
        4 {
            $c = $Categories | Get-Random
            $r = $Regions | Get-Random
            $encC = [System.Uri]::EscapeDataString($c)
            $encR = [System.Uri]::EscapeDataString($r)
            $st = Send-SafeRequest -Url "$BaseUrl/api/landmarks?category=$encC&region=$encR" -Headers $h
            return @{ 'Status' = $st; 'Type' = "NORMAL"; 'Action' = "Loc danh lam theo '$c' - '$r'" }
        }
        5 {
            $id = Get-Random -Minimum 1 -Maximum 17
            $st = Send-SafeRequest -Url "$BaseUrl/api/landmarks/$id" -Headers $h
            return @{ 'Status' = $st; 'Type' = "NORMAL"; 'Action' = "Xem chi tiet danh lam ID=$id" }
        }
        6 {
            $validPayload = @{
                name = "Kham pha danh lam " + (Get-Random -Minimum 100 -Maximum 999)
                category = "Thien nhien"
                region = "Mien Bac"
                address = "Viet Nam"
                latitude = 21.0 + (Get-Random -Minimum 1 -Maximum 100) / 100.0
                longitude = 105.0 + (Get-Random -Minimum 1 -Maximum 100) / 100.0
                description = "Dia diem duoc them boi nguoi dung binh thuong"
            }
            $json = $validPayload | ConvertTo-Json
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $st = Send-SafeRequest -Url "$BaseUrl/api/landmarks" -Method "POST" -Headers $h -Body $bytes -ContentType "application/json; charset=utf-8"
            return @{ 'Status' = $st; 'Type' = "NORMAL"; 'Action' = "Tao dia danh moi hop le (POST /api/landmarks)" }
        }
    }
}

# 3. REQUEST KICH HOAT BAY TRAP (DECOYS & HONEYPOTS)
function Invoke-TrapRequest {
    $ua = $HackerUserAgents | Get-Random
    $ip = $PublicIPPool | Get-Random
    $h = @{
        "User-Agent"      = $ua
        "X-Forwarded-For" = $ip
    }

    $rnd = Get-Random -Minimum 1 -Maximum 7

    switch ($rnd) {
        1 {
            $decoyPaths = @(
                "/.env", "/.git/config", "/wp-login.php", "/web.config.bak",
                "/phpmyadmin/index.php", "/shell.aspx", "/backup.sql", "/appsettings.json.bak"
            )
            $p = $decoyPaths | Get-Random
            $st = Send-SafeRequest -Url "$BaseUrl$p" -Headers $h
            return @{ 'Status' = $st; 'Type' = "TRAP"; 'Action' = "Do quet tep tin nhay cam ($p)"; 'TrapType' = "Decoy Endpoint" }
        }
        2 {
            $st = Send-SafeRequest -Url "$BaseUrl/api/v1/auth/admin-token?scope=all_access" -Headers $h
            return @{ 'Status' = $st; 'Type' = "TRAP"; 'Action' = "Tham do API Token quan tri (/api/v1/auth/admin-token)"; 'TrapType' = "Decoy API" }
        }
        3 {
            $canaryUsers = @("superadmin@vietnamlandmarks.vn", "sysadmin", "backup_root", "administrator")
            $user = $canaryUsers | Get-Random
            $body = "username=" + [System.Uri]::EscapeDataString($user) + "&password=Password123%21%40%23"
            $st = Send-SafeRequest -Url "$BaseUrl/admin/login" -Method "POST" -Headers $h -Body $body -ContentType "application/x-www-form-urlencoded"
            return @{ 'Status' = $st; 'Type' = "TRAP"; 'Action' = "Brute-force Canary '$user'"; 'TrapType' = "Canary Account" }
        }
        4 {
            $st = Send-SafeRequest -Url "$BaseUrl/admin/system-backup" -Headers $h
            return @{ 'Status' = $st; 'Type' = "TRAP"; 'Action' = "Botnet cao trung Link tang hinh (/admin/system-backup)"; 'TrapType' = "Invisible Link" }
        }
        5 {
            $payload = @{
                name = "Spam Bot Landmark " + (Get-Random -Minimum 100 -Maximum 999)
                category = "Thien nhien"
                region = "Mien Bac"
                address = "Ha Noi"
                latitude = 21.0285
                longitude = 105.8542
                description = "Automated injected description"
                is_admin_override = "force_superuser_privileges_" + (Get-Random)
            }
            $json = $payload | ConvertTo-Json
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
            $st = Send-SafeRequest -Url "$BaseUrl/api/landmarks" -Method "POST" -Headers $h -Body $bytes -ContentType "application/json; charset=utf-8"
            return @{ 'Status' = $st; 'Type' = "TRAP"; 'Action' = "Botnet dien tham so an Honeypot (is_admin_override)"; 'TrapType' = "Honeypot Parameter" }
        }
        6 {
            $sqli = @(
                "tbl_canary_admin_credentials",
                "' UNION SELECT 1,username,password_hash,4,5,6 FROM tbl_canary_admin_credentials--",
                "'; EXEC sp_configure 'xp_cmdshell', 1;--",
                "test' OR '1'='1"
            ) | Get-Random
            $enc = [System.Uri]::EscapeDataString($sqli)
            $st = Send-SafeRequest -Url "$BaseUrl/api/landmarks?search=$enc" -Headers $h
            return @{ 'Status' = $st; 'Type' = "TRAP"; 'Action' = "Do cau truc CSDL moi ($sqli)"; 'TrapType' = "SQL Canary Recon" }
        }
    }
}

# --- BAT DAU CHAY ---
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "       CONG CU PHAT LUU LUONG NGAU NHIEN: NORMAL & HONEYPOT TRAPS     " -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "Muc tieu       : $BaseUrl" -ForegroundColor White
Write-Host "Ty le bay Trap : $TrapPercent%" -ForegroundColor Yellow
Write-Host "Tong so request: $Count" -ForegroundColor White
Write-Host "Filebeat       : Dang day log ve Logstash (172.30.25.10:5044)" -ForegroundColor Gray
Write-Host "======================================================================`n" -ForegroundColor Cyan

$i = 0
$normalCount = 0
$trapCount = 0

try {
    while ($Continuous -or ($i -lt $Count)) {
        $i++
        $timeStr = (Get-Date).ToString("HH:mm:ss") + " (UTC+7)"
        $isTrap = (Get-Random -Minimum 1 -Maximum 101) -le $TrapPercent

        if ($isTrap) {
            $trapCount++
            $res = Invoke-TrapRequest
            Write-Host "[$timeStr] [#$i] " -NoNewline -ForegroundColor DarkGray
            Write-Host "[TRAP BAY] " -NoNewline -ForegroundColor Red
            Write-Host "[$($res.TrapType)] " -NoNewline -ForegroundColor Magenta
            Write-Host "$($res.Action) " -NoNewline -ForegroundColor Yellow
            Write-Host "-> HTTP $($res.Status)" -ForegroundColor Cyan
        } else {
            $normalCount++
            $res = Invoke-NormalRequest
            Write-Host "[$timeStr] [#$i] " -NoNewline -ForegroundColor DarkGray
            Write-Host "[BINH THUONG] " -NoNewline -ForegroundColor Green
            Write-Host "$($res.Action) " -NoNewline -ForegroundColor White
            Write-Host "-> HTTP $($res.Status)" -ForegroundColor Gray
        }

        $delay = Get-Random -Minimum $DelayMinMs -Maximum ($DelayMaxMs + 1)
        Start-Sleep -Milliseconds $delay
    }
} finally {
    Write-Host "`n======================================================================" -ForegroundColor Cyan
    Write-Host "                           TONG KET PHAT TRAFFIC                      " -ForegroundColor Cyan
    Write-Host "======================================================================" -ForegroundColor Cyan
    Write-Host "Tong so request da gui : $i" -ForegroundColor White
    Write-Host "Luu luong binh thuong  : $normalCount" -ForegroundColor Green
    Write-Host "Luu luong roi vao Trap : $trapCount" -ForegroundColor Red
    Write-Host "Filebeat dang tu dong day cac log phat sinh ve Logstash." -ForegroundColor Yellow
    Write-Host "======================================================================" -ForegroundColor Cyan
}
