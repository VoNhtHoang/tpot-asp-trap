using Microsoft.AspNetCore.Mvc;
using AspApp.Services;

namespace AspApp.Controllers;

[ApiExplorerSettings(IgnoreApi = true)]
public class DecoyController : Controller
{
    private readonly IHoneypotService _honeypot;
    private static readonly HashSet<string> CanaryAccounts = new(StringComparer.OrdinalIgnoreCase)
    {
        "superadmin@vietnamlandmarks.vn",
        "superadmin",
        "admin",
        "sysadmin",
        "backup_root",
        "backup_operator",
        "canary_admin"
    };

    public DecoyController(IHoneypotService honeypot)
    {
        _honeypot = honeypot;
    }

    /// <summary>
    /// BẪY 1: Giao diện đăng nhập Admin mồi (/admin/login và /admin)
    /// </summary>
    [HttpGet("/admin")]
    [HttpGet("/admin/login")]
    public IActionResult AdminLogin()
    {
        _honeypot.LogTrapEvent("decoy_endpoint", "HIGH", "admin_portal_probe", HttpContext);
        return View("~/Views/Decoy/AdminLogin.cshtml");
    }

    /// <summary>
    /// BẪY 2: Bắt thông tin Brute-force & Canary Account (/admin/login)
    /// </summary>
    [HttpPost("/admin/login")]
    public async Task<IActionResult> AdminLoginSubmit([FromForm] string username, [FromForm] string password)
    {
        bool isCanary = CanaryAccounts.Contains(username ?? "");

        _honeypot.LogTrapEvent(
            isCanary ? "canary_account" : "decoy_endpoint",
            isCanary ? "CRITICAL" : "HIGH",
            isCanary ? "canary_account_bruteforce_detected" : "admin_login_failed_attempt",
            HttpContext,
            new
            {
                attempted_username = username,
                password_length = password?.Length ?? 0,
                is_canary_account = isCanary,
                password_preview = password != null && password.Length > 2 ? password.Substring(0, 2) + "***" : "***"
            }
        );

        // Làm chậm thời gian phản hồi (Tarpit) để chống bot quét nhanh
        await Task.Delay(1500);

        ViewBag.ErrorMessage = "Tên người dùng hoặc mật khẩu quản trị không chính xác. Địa chỉ IP của bạn đã được ghi nhận!";
        return View("~/Views/Decoy/AdminLogin.cshtml");
    }

    /// <summary>
    /// BẪY 3: Link tàng hình trong trang web (/admin/system-backup)
    /// Chỉ có Web Crawler/Botnet quét link ngầm mới click vào đây!
    /// </summary>
    [HttpGet("/admin/system-backup")]
    public IActionResult HiddenCrawlerTrap()
    {
        _honeypot.LogTrapEvent("decoy_hidden_link", "CRITICAL", "web_crawler_trap_triggered", HttpContext, new
        {
            reason = "Crawler hit invisible link designed for malicious bot detection"
        });

        return StatusCode(403, new { error = "Access Denied: Internal security checkpoint." });
    }

    /// <summary>
    /// BẪY 4: Các tệp tin cấu hình mồi (.env, appsettings.bak, web.config.bak, db_backup.sql)
    /// </summary>
    [HttpGet("/.env")]
    [HttpGet("/appsettings.bak")]
    [HttpGet("/web.config.bak")]
    [HttpGet("/db_backup.sql")]
    [HttpGet("/.git/config")]
    public IActionResult SensitiveFileTrap()
    {
        _honeypot.LogTrapEvent("decoy_file", "CRITICAL", "sensitive_file_scraping_intercepted", HttpContext);
        return StatusCode(404, "File not found.");
    }

    /// <summary>
    /// BẪY 5: Decoy API Endpoint mồi (/api/v1/auth/admin-token, /api/v1/internal/config)
    /// </summary>
    [HttpGet("/api/v1/internal/config")]
    [HttpPost("/api/v1/auth/admin-token")]
    public IActionResult DecoyApiToken()
    {
        _honeypot.LogTrapEvent("decoy_api", "CRITICAL", "decoy_api_probe_intercepted", HttpContext);
        return StatusCode(401, new { error = "Unauthorized: Invalid API key credentials." });
    }
}
