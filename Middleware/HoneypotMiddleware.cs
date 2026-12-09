using System.Text.Json;

namespace AspApp.Middleware;

public class HoneypotMiddleware
{
    private readonly RequestDelegate _next;
    private static readonly string LogDir = @"C:\Honeypot\logs";
    private static readonly string LogFile = Path.Combine(LogDir, "app_traps.log");
    private static readonly object FileLock = new();

    // Danh sach cac URL bay ma botnet / hacker thuong xuyen do quet
    private static readonly string[] HoneyPaths = new[]
    {
        "/.env", "/.git", "/wp-login.php", "/wp-admin", "/phpmyadmin",
        "/administrator", "/actuator", "/console", "/shell.aspx",
        "/config.json", "/web.config.bak", "/dump.sql", "/backup.zip",
        "/.aws", "/api/debug", "/server-status"
    };

    public HoneypotMiddleware(RequestDelegate next)
    {
        _next = next;
        if (!Directory.Exists(LogDir))
        {
            Directory.CreateDirectory(LogDir);
        }
    }

    public async Task InvokeAsync(HttpContext context)
    {
        var path = context.Request.Path.Value?.ToLowerInvariant() ?? "";

        // Kiem tra xem request co cham vao duong dan bay khong
        bool isTrap = HoneyPaths.Any(p => path.Contains(p));

        if (isTrap)
        {
            var ip = context.Connection.RemoteIpAddress?.ToString() ?? "unknown";
            var userAgent = context.Request.Headers["User-Agent"].ToString();
            var method = context.Request.Method;
            var query = context.Request.QueryString.ToString();

            // Ghi nhan log su kien JSON theo gio UTC+7
            var localNow = DateTimeOffset.Now.ToString("yyyy-MM-ddTHH:mm:ss.fffzzz");
            var logEntry = new Dictionary<string, object>
            {
                ["@timestamp"] = localNow,
                ["timestamp"] = localNow,
                ["time_zone"] = "UTC+7",
                ["log_type"] = "honeypot",
                ["trap_category"] = "web_decoy",
                ["attacker_ip"] = ip,
                ["request_method"] = method,
                ["requested_url"] = path + query,
                ["user_agent"] = userAgent,
                ["headers"] = context.Request.Headers.ToDictionary(h => h.Key, h => h.Value.ToString()),
                ["alert_level"] = "CRITICAL",
                ["action"] = "web_probe_intercepted",
                ["host"] = Environment.MachineName
            };

            var json = JsonSerializer.Serialize(logEntry);
            lock (FileLock)
            {
                File.AppendAllText(LogFile, json + Environment.NewLine);
            }

            // Tra ve phan hoi gia lap lam cham ke tan cong
            context.Response.StatusCode = StatusCodes.Status403Forbidden;
            context.Response.ContentType = "application/json";
            await context.Response.WriteAsync("{\"error\":\"Forbidden: Access denied.\"}");
            return;
        }

        await _next(context);
    }
}
