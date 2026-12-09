using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using AspApp.Data;
using AspApp.Models;
using AspApp.Services;

namespace AspApp.Controllers.Api;

[ApiController]
[Route("api/[controller]")]
public class LandmarksController : ControllerBase
{
    private readonly AppDbContext _context;
    private readonly ILogger<LandmarksController> _logger;
    private readonly IHoneypotService _honeypot;

    public LandmarksController(AppDbContext context, ILogger<LandmarksController> logger, IHoneypotService honeypot)
    {
        _context = context;
        _logger = logger;
        _honeypot = honeypot;
    }

    /// <summary>
    /// Lấy danh sách danh lam thắng cảnh, hỗ trợ lọc theo danh mục, vùng miền và từ khóa tìm kiếm
    /// </summary>
    [HttpGet]
    public async Task<ActionResult<IEnumerable<Landmark>>> GetLandmarks(
        [FromQuery] string? category, 
        [FromQuery] string? region, 
        [FromQuery] string? search)
    {
        // 1. BẪY SQL CANARY & SQL INJECTION: Bắt các chuỗi tấn công dò bảng mồi hoặc xp_cmdshell
        if (!string.IsNullOrWhiteSpace(search))
        {
            var rawSearch = search.ToLowerInvariant();
            if (rawSearch.Contains("tbl_canary") || 
                rawSearch.Contains("xp_cmdshell") || 
                rawSearch.Contains("sp_configure") || 
                rawSearch.Contains("union select") || 
                rawSearch.Contains("sysobjects") || 
                rawSearch.Contains("sys.tables"))
            {
                _honeypot.LogTrapEvent("sql_canary", "CRITICAL", "sql_recon_canary_triggered", HttpContext, new
                {
                    payload = search,
                    threat = "Attacker attempted to probe Canary Table or SQL Injection"
                });
            }
        }

        // 2. BẪY HONEYPOT QUERY PARAMETER: Kiểm tra tham số mồi trong URL (debug_mode, admin_key, cmd)
        foreach (var queryKey in Request.Query.Keys)
        {
            var k = queryKey.ToLowerInvariant();
            if (k == "debug_mode" || k == "admin_override" || k == "sql_test" || k == "cmd" || k == "exec")
            {
                _honeypot.LogTrapEvent("honeypot_parameter", "HIGH", "honeypot_query_param_detected", HttpContext, new
                {
                    param_name = queryKey,
                    param_value = Request.Query[queryKey].ToString()
                });
            }
        }

        var query = _context.Landmarks.AsNoTracking().AsQueryable();

        if (!string.IsNullOrWhiteSpace(category) && !category.Equals("Tất cả", StringComparison.OrdinalIgnoreCase))
        {
            query = query.Where(l => l.Category == category);
        }

        if (!string.IsNullOrWhiteSpace(region) && !region.Equals("Tất cả", StringComparison.OrdinalIgnoreCase))
        {
            query = query.Where(l => l.Region == region);
        }

        if (!string.IsNullOrWhiteSpace(search))
        {
            var s = search.Trim().ToLower();
            query = query.Where(l => l.Name.ToLower().Contains(s) || 
                                     l.Address.ToLower().Contains(s) || 
                                     l.Description.ToLower().Contains(s));
        }

        var list = await query.OrderByDescending(l => l.Rating).ToListAsync();
        return Ok(list);
    }

    /// <summary>
    /// Lấy chi tiết một danh lam theo ID
    /// </summary>
    [HttpGet("{id}")]
    public async Task<ActionResult<Landmark>> GetLandmark(int id)
    {
        var landmark = await _context.Landmarks.FindAsync(id);
        if (landmark == null)
        {
            return NotFound(new { message = $"Không tìm thấy địa điểm với mã ID {id}" });
        }

        return Ok(landmark);
    }

    /// <summary>
    /// Lấy thống kê số lượng theo từng danh mục
    /// </summary>
    [HttpGet("categories")]
    public async Task<ActionResult<object>> GetCategoriesSummary()
    {
        var categories = await _context.Landmarks
            .GroupBy(l => l.Category)
            .Select(g => new { Category = g.Key, Count = g.Count() })
            .ToListAsync();

        var total = await _context.Landmarks.CountAsync();

        return Ok(new
        {
            Total = total,
            Categories = categories
        });
    }

    /// <summary>
    /// Thêm một danh lam mới, tích hợp kiểm tra Honeypot Parameters
    /// </summary>
    [HttpPost]
    public async Task<ActionResult<Landmark>> CreateLandmark([FromBody] LandmarkInputModel model)
    {
        // BẪY HONEYPOT PARAMETERS: Nếu có bất kỳ trường ẩn nào được điền (is_admin_override, sql_debug_query)
        // Chứng tỏ botnet / crawler tự động submit form!
        if (!string.IsNullOrWhiteSpace(model.Is_Admin_Override) || !string.IsNullOrWhiteSpace(model.Sql_Debug_Query))
        {
            _honeypot.LogTrapEvent("honeypot_parameter", "CRITICAL", "form_honeypot_parameter_tampering", HttpContext, new
            {
                is_admin_override = model.Is_Admin_Override,
                sql_debug_query = model.Sql_Debug_Query,
                threat = "Automated bot or attacker tampering with hidden form fields"
            });

            return BadRequest(new { error = "Yêu cầu không hợp lệ. Vi phạm chính sách bảo mật biểu mẫu!" });
        }

        if (!ModelState.IsValid)
        {
            return BadRequest(ModelState);
        }

        var landmark = new Landmark
        {
            Name = model.Name,
            Category = model.Category,
            Region = model.Region,
            Address = model.Address,
            Latitude = model.Latitude,
            Longitude = model.Longitude,
            ImageUrl = string.IsNullOrWhiteSpace(model.ImageUrl) 
                ? "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=1000&q=80" 
                : model.ImageUrl,
            TicketPrice = model.TicketPrice,
            BestTimeToVisit = model.BestTimeToVisit,
            Description = model.Description,
            Rating = 4.8,
            CreatedAt = DateTime.UtcNow
        };

        _context.Landmarks.Add(landmark);
        await _context.SaveChangesAsync();

        return CreatedAtAction(nameof(GetLandmark), new { id = landmark.Id }, landmark);
    }

    /// <summary>
    /// Xóa một địa điểm
    /// </summary>
    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteLandmark(int id)
    {
        var landmark = await _context.Landmarks.FindAsync(id);
        if (landmark == null)
        {
            return NotFound();
        }

        _context.Landmarks.Remove(landmark);
        await _context.SaveChangesAsync();

        return Ok(new { message = "Đã xóa địa điểm thành công" });
    }
}

/// <summary>
/// Model nhận dữ liệu từ Client kèm theo các tham số bẫy Honeypot
/// </summary>
public class LandmarkInputModel : Landmark
{
    // CÁC THAM SỐ BẪY HONEYPOT:
    public string? Is_Admin_Override { get; set; }
    public string? Sql_Debug_Query { get; set; }
}
