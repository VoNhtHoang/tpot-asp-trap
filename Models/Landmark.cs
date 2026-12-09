using System.ComponentModel.DataAnnotations;

namespace AspApp.Models;

/// <summary>
/// Đại diện cho một địa điểm danh lam thắng cảnh / di tích trên bản đồ
/// </summary>
public class Landmark
{
    [Key]
    public int Id { get; set; }

    [Required(ErrorMessage = "Tên danh lam không được để trống")]
    [StringLength(200)]
    public string Name { get; set; } = string.Empty;

    [Required(ErrorMessage = "Danh mục không được để trống")]
    [StringLength(100)]
    public string Category { get; set; } = "Thiên nhiên"; 
    // Các loại: "Thiên nhiên", "Lịch sử - Văn hóa", "Tâm linh", "Du lịch & Nghỉ dưỡng"

    [Required(ErrorMessage = "Mô tả không được để trống")]
    public string Description { get; set; } = string.Empty;

    [Required(ErrorMessage = "Địa chỉ/Tỉnh thành không được để trống")]
    [StringLength(255)]
    public string Address { get; set; } = string.Empty;

    [Required(ErrorMessage = "Vùng miền không được để trống")]
    [StringLength(50)]
    public string Region { get; set; } = "Miền Bắc"; 
    // "Miền Bắc", "Miền Trung", "Miền Nam"

    [Required(ErrorMessage = "Tọa độ vĩ độ (Latitude) là bắt buộc")]
    [Range(-90.0, 90.0, ErrorMessage = "Vĩ độ không hợp lệ (-90 đến 90)")]
    public double Latitude { get; set; }

    [Required(ErrorMessage = "Tọa độ kinh độ (Longitude) là bắt buộc")]
    [Range(-180.0, 180.0, ErrorMessage = "Kinh độ không hợp lệ (-180 đến 180)")]
    public double Longitude { get; set; }

    [Url(ErrorMessage = "Đường dẫn ảnh không đúng định dạng URL")]
    public string? ImageUrl { get; set; }

    [Range(1.0, 5.0, ErrorMessage = "Đánh giá từ 1.0 đến 5.0")]
    public double Rating { get; set; } = 4.8;

    [StringLength(100)]
    public string? TicketPrice { get; set; } = "Miễn phí";

    [StringLength(100)]
    public string? BestTimeToVisit { get; set; } = "Quanh năm";

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}
