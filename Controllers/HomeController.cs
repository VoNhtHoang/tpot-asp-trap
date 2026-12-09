using System.Diagnostics;
using Microsoft.AspNetCore.Mvc;
using AspApp.Data;
using Microsoft.EntityFrameworkCore;

namespace AspApp.Controllers;

public class HomeController : Controller
{
    private readonly AppDbContext _context;
    private readonly IConfiguration _configuration;

    public HomeController(AppDbContext context, IConfiguration configuration)
    {
        _context = context;
        _configuration = configuration;
    }

    public async Task<IActionResult> Index()
    {
        var count = await _context.Landmarks.CountAsync();
        ViewBag.TotalCount = count;
        ViewBag.DbProvider = _configuration["DatabaseProvider"] ?? "Sqlite";
        return View();
    }

    public async Task<IActionResult> About()
    {
        ViewBag.DbProvider = _configuration["DatabaseProvider"] ?? "Sqlite";
        ViewBag.TotalLandmarks = await _context.Landmarks.CountAsync();
        ViewBag.ServerTime = DateTime.Now.ToString("dd/MM/yyyy HH:mm:ss");
        ViewBag.MachineName = Environment.MachineName;
        ViewBag.OSVersion = Environment.OSVersion.ToString();
        return View();
    }

    [ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
    public IActionResult Error()
    {
        return View(new { RequestId = Activity.Current?.Id ?? HttpContext.TraceIdentifier });
    }
}
