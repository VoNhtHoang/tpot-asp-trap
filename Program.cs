using AspApp.Data;
using AspApp.Services;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

// 1. Cấu hình Dịch vụ MVC / Web API & Honeypot Service
builder.Services.AddControllersWithViews();
builder.Services.AddSingleton<IHoneypotService, HoneypotService>();

// 2. Cấu hình Database (Hỗ trợ SQLite và SQL Server)
var dbProvider = builder.Configuration["DatabaseProvider"] ?? "Sqlite";
if (dbProvider.Equals("SqlServer", StringComparison.OrdinalIgnoreCase))
{
    var sqlConn = builder.Configuration.GetConnectionString("SqlServerConnection");
    builder.Services.AddDbContext<AppDbContext>(options =>
        options.UseSqlServer(sqlConn));
}
else
{
    // SQLite (Mặc định: Tự động tạo thư mục App_Data nếu chưa có)
    var appDataDir = Path.Combine(builder.Environment.ContentRootPath, "App_Data");
    if (!Directory.Exists(appDataDir))
    {
        Directory.CreateDirectory(appDataDir);
    }
    
    var sqliteConn = builder.Configuration.GetConnectionString("SqliteConnection") 
                     ?? $"Data Source={Path.Combine(appDataDir, "vietnam_landmarks.db")}";
    builder.Services.AddDbContext<AppDbContext>(options =>
        options.UseSqlite(sqliteConn));
}

// 3. Cấu hình tối ưu cho IIS Hosting trên Windows Server
builder.Services.Configure<IISServerOptions>(options =>
{
    options.AutomaticAuthentication = false;
    options.MaxRequestBodySize = 52428800; // 50MB
});

var app = builder.Build();

// 4. Tự động khởi tạo DB & nạp dữ liệu mẫu ban đầu (Auto-migration & Seed data)
using (var scope = app.Services.CreateScope())
{
    var services = scope.ServiceProvider;
    try
    {
        var context = services.GetRequiredService<AppDbContext>();
        DbInitializer.Initialize(context);
    }
    catch (Exception ex)
    {
        var logger = services.GetRequiredService<ILogger<Program>>();
        logger.LogError(ex, "Đã xảy ra lỗi khi khởi tạo cơ sở dữ liệu.");
    }
}

// 5. Cấu hình HTTP Request Pipeline
// Tích hợp Honeypot Middleware bắt các truy vấn quét trái phép
app.UseMiddleware<AspApp.Middleware.HoneypotMiddleware>();

if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Home/Error");
    app.UseHsts();
}

// Lưu ý: Nếu triển khai IIS có SSL/HTTPS thì bỏ comment dòng dưới
// app.UseHttpsRedirection();

app.UseStaticFiles();

app.UseRouting();

app.UseAuthorization();

app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}");

app.Run();
