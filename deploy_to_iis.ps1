# ==============================================================================
# SCRIPT TỰ ĐỘNG XUẤT BẢN VÀ TRIỂN KHAI LÊN IIS (WINDOWS SERVER)
# ==============================================================================
# Hướng dẫn: Mở PowerShell dưới quyền "Run as Administrator", sau đó thực thi:
#    cd C:\Users\Administrator\Documents\asp_app
#    .\deploy_to_iis.ps1
# ==============================================================================

#Requires -RunAsAdministrator
$ErrorActionPreference = "Stop"

$SiteName = "VietnamLandmarksMap"
$AppPoolName = "AspAppPool"
$DeployPath = "C:\inetpub\wwwroot\asp_app"
$Port = 8080
$ProjectFolder = $PSScriptRoot

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  TRIỂN KHAI ỨNG DỤNG BẢN ĐỒ DANH LAM VIỆT NAM LÊN IIS    " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Kiểm tra xem vai trò IIS đã được cài đặt chưa
Write-Host "`n[1/6] Kiểm tra dịch vụ IIS..." -ForegroundColor Yellow
$iisFeature = Get-WindowsFeature -Name Web-Server -ErrorAction SilentlyContinue
if ($iisFeature -and -not $iisFeature.Installed) {
    Write-Host "Dịch vụ IIS chưa được cài đặt. Đang tiến hành cài đặt..." -ForegroundColor Green
    Install-WindowsFeature -Name Web-Server, Web-Mgmt-Tools, Web-Mgmt-Console -IncludeManagementTools
} else {
    Write-Host "IIS đã sẵn sàng." -ForegroundColor Green
}

# 2. Build & Publish ứng dụng ASP.NET Core
Write-Host "`n[2/6] Đang Build và Publish ứng dụng sang $DeployPath..." -ForegroundColor Yellow
$dotnetCmd = "dotnet"
if (-not (Get-Command "dotnet" -ErrorAction SilentlyContinue)) {
    if (Test-Path "C:\dotnet\dotnet.exe") {
        $dotnetCmd = "C:\dotnet\dotnet.exe"
    } else {
        Write-Error "Không tìm thấy .NET SDK! Vui lòng cài đặt .NET 8.0 SDK trước."
        exit 1
    }
}

& $dotnetCmd publish "$ProjectFolder\AspApp.csproj" -c Release -o $DeployPath
Write-Host "Publish thành công!" -ForegroundColor Green

# 3. Tạo thư mục App_Data & logs nếu chưa có
Write-Host "`n[3/6] Chuẩn bị thư mục CSDL (App_Data) và Log..." -ForegroundColor Yellow
$appDataDir = Join-Path $DeployPath "App_Data"
$logsDir = Join-Path $DeployPath "logs"

if (-not (Test-Path $appDataDir)) { New-Item -ItemType Directory -Path $appDataDir -Force | Out-Null }
if (-not (Test-Path $logsDir)) { New-Item -ItemType Directory -Path $logsDir -Force | Out-Null }

# 4. Cấu hình IIS Application Pool & Website
Write-Host "`n[4/6] Cấu hình IIS Application Pool và Website..." -ForegroundColor Yellow
Import-Module WebAdministration

# Cấu hình App Pool (No Managed Code)
if (Test-Path "IIS:\AppPools\$AppPoolName") {
    Write-Host "Application Pool '$AppPoolName' đã tồn tại." -ForegroundColor Gray
} else {
    Write-Host "Tạo mới Application Pool '$AppPoolName'..." -ForegroundColor Green
    New-WebAppPool -Name $AppPoolName | Out-Null
}
Set-ItemProperty -Path "IIS:\AppPools\$AppPoolName" -Name "managedRuntimeVersion" -Value ""
Set-ItemProperty -Path "IIS:\AppPools\$AppPoolName" -Name "processModel.identityType" -Value "ApplicationPoolIdentity"

# Cấu hình Website
if (Test-Path "IIS:\Sites\$SiteName") {
    Write-Host "Website '$SiteName' đã tồn tại. Đang cập nhật đường dẫn..." -ForegroundColor Gray
    Set-ItemProperty -Path "IIS:\Sites\$SiteName" -Name "physicalPath" -Value $DeployPath
} else {
    Write-Host "Tạo mới Website '$SiteName' trên Port $Port..." -ForegroundColor Green
    New-WebSite -Name $SiteName -Port $Port -PhysicalPath $DeployPath -ApplicationPool $AppPoolName | Out-Null
}

# 5. Phân quyền thư mục cho AppPoolIdentity & IIS_IUSRS
Write-Host "`n[5/6] Phân quyền ghi (Modify) cho thư mục App_Data & logs..." -ForegroundColor Yellow
icacls "$DeployPath" /grant "IIS_IUSRS:(OI)(CI)R" /t | Out-Null
icacls "$appDataDir" /grant "IIS AppPool\$AppPoolName:(OI)(CI)M" /t | Out-Null
icacls "$logsDir" /grant "IIS AppPool\$AppPoolName:(OI)(CI)M" /t | Out-Null

# 6. Mở cổng Firewall
Write-Host "`n[6/6] Cấu hình Windows Firewall cho cổng $Port..." -ForegroundColor Yellow
$ruleName = "Allow_IIS_$SiteName"
if (-not (Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -Name $ruleName -DisplayName "IIS Website $SiteName (Port $Port)" -Direction Inbound -LocalPort $Port -Protocol TCP -Action Allow | Out-Null
    Write-Host "Đã thêm rule mở cổng $Port trên Firewall." -ForegroundColor Green
} else {
    Write-Host "Rule Firewall cho cổng $Port đã tồn tại." -ForegroundColor Gray
}

# Khởi động lại Website & AppPool
Restart-WebAppPool -Name $AppPoolName
Restart-WebSite -Name $SiteName

Write-Host "`n==========================================================" -ForegroundColor Green
Write-Host "         HOÀN TẤT TRIỂN KHAI LÊN IIS THÀNH CÔNG!          " -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Green
Write-Host "Bạn có thể truy cập website tại:" -ForegroundColor Cyan
Write-Host "  -> http://localhost:$Port" -ForegroundColor White
Write-Host "  -> http://$($env:COMPUTERNAME):$Port" -ForegroundColor White
Write-Host "==========================================================" -ForegroundColor Green
