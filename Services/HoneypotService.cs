using System.Text.Json;

namespace AspApp.Services;

public interface IHoneypotService
{
    void LogTrapEvent(string trapCategory, string alertLevel, string action, HttpContext context, object? extraData = null);
}

public class HoneypotService : IHoneypotService
{
    private static readonly string LogDir = @"C:\Honeypot\logs";
    private static readonly string LogFile = Path.Combine(LogDir, "app_traps.log");
    private static readonly object FileLock = new();

    public HoneypotService()
    {
        if (!Directory.Exists(LogDir))
        {
            Directory.CreateDirectory(LogDir);
        }
    }

    public void LogTrapEvent(string trapCategory, string alertLevel, string action, HttpContext context, object? extraData = null)
    {
        try
        {
            var ip = context.Connection.RemoteIpAddress?.ToString() ?? "unknown";
            var userAgent = context.Request.Headers["User-Agent"].ToString();
            var path = context.Request.Path.Value ?? "";
            var query = context.Request.QueryString.ToString();
            var method = context.Request.Method;

            var localNow = DateTimeOffset.Now.ToString("yyyy-MM-ddTHH:mm:ss.fffzzz");
            var logEntry = new Dictionary<string, object>
            {
                ["@timestamp"] = localNow,
                ["timestamp"] = localNow,
                ["time_zone"] = "UTC+7",
                ["log_type"] = "honeypot",
                ["trap_category"] = trapCategory, // "decoy_endpoint", "canary_account", "honeypot_parameter", "sql_canary"
                ["alert_level"] = alertLevel,     // "CRITICAL", "HIGH", "WARNING"
                ["action"] = action,
                ["attacker_ip"] = ip,
                ["http_method"] = method,
                ["requested_url"] = path + query,
                ["user_agent"] = userAgent,
                ["host"] = Environment.MachineName
            };

            if (extraData != null)
            {
                logEntry["details"] = extraData;
            }

            var json = JsonSerializer.Serialize(logEntry);
            lock (FileLock)
            {
                File.AppendAllText(LogFile, json + Environment.NewLine);
            }
        }
        catch
        {
            // Không làm crash ứng dụng nếu ghi log gặp lỗi I/O
        }
    }
}
