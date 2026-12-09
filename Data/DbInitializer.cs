using AspApp.Models;

namespace AspApp.Data;

public static class DbInitializer
{
    public static void Initialize(AppDbContext context)
    {
        // Đảm bảo Database và các Table đã được tạo tự động
        context.Database.EnsureCreated();

        // Kiểm tra xem đã có dữ liệu chưa
        if (context.Landmarks.Any())
        {
            return; // Đã có dữ liệu, không cần seed lại
        }

        var landmarks = new List<Landmark>
        {
            // === MIỀN BẮC ===
            new Landmark
            {
                Name = "Vịnh Hạ Long",
                Category = "Thiên nhiên",
                Region = "Miền Bắc",
                Address = "Thành phố Hạ Long, Tỉnh Quảng Ninh",
                Latitude = 20.9101,
                Longitude = 107.1839,
                Description = "Kỳ quan thiên nhiên thế giới được UNESCO công nhận với hàng nghìn hòn đảo đá vôi kỳ vĩ nhô lên giữa làn nước ngọc bích tuyệt đẹp.",
                ImageUrl = "https://images.unsplash.com/photo-1528127269322-539801943592?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.9,
                TicketPrice = "290.000 VNĐ",
                BestTimeToVisit = "Tháng 3 - Tháng 5, Tháng 9 - Tháng 11"
            },
            new Landmark
            {
                Name = "Hồ Hoàn Kiếm & Đền Ngọc Sơn",
                Category = "Lịch sử - Văn hóa",
                Region = "Miền Bắc",
                Address = "Quận Hoàn Kiếm, Thủ đô Hà Nội",
                Latitude = 21.0285,
                Longitude = 105.8542,
                Description = "Trái tim của thủ đô nghìn năm văn hiến, gắn liền với truyền thuyết vua Lê Lợi trả gươm báu cho Rùa Thần, nổi bật với Tháp Rùa và Cầu Thê Húc đỏ son.",
                ImageUrl = "https://images.unsplash.com/photo-1509030450996-931086e3f28d?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.8,
                TicketPrice = "30.000 VNĐ (Vé Đền Ngọc Sơn)",
                BestTimeToVisit = "Mùa thu (Tháng 9 - Tháng 11)"
            },
            new Landmark
            {
                Name = "Quần thể danh thắng Tràng An",
                Category = "Thiên nhiên",
                Region = "Miền Bắc",
                Address = "Huyện Hoa Lư, Tỉnh Ninh Bình",
                Latitude = 20.2528,
                Longitude = 105.9189,
                Description = "Di sản văn hóa và thiên nhiên thế giới hỗn hợp đầu tiên của Đông Nam Á, nổi tiếng với hệ thống hang động xuyên thủy và núi đá vôi tráng lệ.",
                ImageUrl = "https://images.unsplash.com/photo-1583417319070-4a69db38a482?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.9,
                TicketPrice = "250.000 VNĐ / Thuyền",
                BestTimeToVisit = "Tháng 1 - Tháng 3 (Mùa lễ hội)"
            },
            new Landmark
            {
                Name = "Đỉnh Fansipan - Nóc nhà Đông Dương",
                Category = "Thiên nhiên",
                Region = "Miền Bắc",
                Address = "Thị xã Sa Pa, Tỉnh Lào Cai",
                Latitude = 22.3034,
                Longitude = 103.7752,
                Description = "Đỉnh núi cao nhất bán đảo Đông Dương (3.143m), quanh năm mây mù bao phủ, nơi có quần thể tâm linh trên đỉnh mây và cáp treo đạt kỷ lục thế giới.",
                ImageUrl = "https://images.unsplash.com/photo-1570789210967-2cac24afeb00?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.9,
                TicketPrice = "850.000 VNĐ (Vé cáp treo)",
                BestTimeToVisit = "Tháng 10 - Tháng 4 (Mùa săn mây)"
            },
            new Landmark
            {
                Name = "Chùa Bái Đính",
                Category = "Tâm linh",
                Region = "Miền Bắc",
                Address = "Huyện Gia Viễn, Tỉnh Ninh Bình",
                Latitude = 20.2743,
                Longitude = 105.8647,
                Description = "Quần thể chùa lớn nhất Đông Nam Á, nắm giữ nhiều kỷ lục như tượng Phật bằng đồng dát vàng lớn nhất, hành lang 500 vị La Hán dài nhất châu Á.",
                ImageUrl = "https://images.unsplash.com/photo-1596401057633-54a8fe8ef647?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.7,
                TicketPrice = "Miễn phí (Xe điện 60.000 VNĐ)",
                BestTimeToVisit = "Mùa xuân đầu năm"
            },
            new Landmark
            {
                Name = "Cao nguyên đá Đồng Văn",
                Category = "Thiên nhiên",
                Region = "Miền Bắc",
                Address = "Huyện Đồng Văn, Tỉnh Hà Giang",
                Latitude = 23.2787,
                Longitude = 105.3621,
                Description = "Công viên địa chất toàn cầu UNESCO với cảnh quan núi đá tai mèo xám ngắt hùng vĩ, cung đèo Mã Pí Lèng hiểm trở và dòng sông Nho Quế màu xanh ngọc.",
                ImageUrl = "https://images.unsplash.com/photo-1579783900882-c0d3dad7b119?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.9,
                TicketPrice = "Miễn phí",
                BestTimeToVisit = "Tháng 10 - Tháng 12 (Mùa hoa tam giác mạch)"
            },

            // === MIỀN TRUNG ===
            new Landmark
            {
                Name = "Quần thể Di tích Cố đô Huế",
                Category = "Lịch sử - Văn hóa",
                Region = "Miền Trung",
                Address = "Thành phố Huế, Tỉnh Thừa Thiên Huế",
                Latitude = 16.4698,
                Longitude = 107.5796,
                Description = "Kinh đô của triều đại phong kiến nhà Nguyễn từ 1802 đến 1945, di sản văn hóa thế giới với kiến trúc cung đình Ngọ Môn, Điện Thái Hòa cổ kính bên bờ sông Hương.",
                ImageUrl = "https://images.unsplash.com/photo-1569154941061-e231b4725ef1?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.8,
                TicketPrice = "200.000 VNĐ",
                BestTimeToVisit = "Tháng 1 - Tháng 4"
            },
            new Landmark
            {
                Name = "Vườn quốc gia Phong Nha - Kẻ Bàng",
                Category = "Thiên nhiên",
                Region = "Miền Trung",
                Address = "Huyện Bố Trạch, Tỉnh Quảng Bình",
                Latitude = 17.5898,
                Longitude = 106.2828,
                Description = "Vương quốc hang động thế giới, nơi sở hữu Sơn Đoòng - hang động tự nhiên lớn nhất hành tinh cùng Động Thiên Đường và Động Phong Nha lộng lẫy.",
                ImageUrl = "https://images.unsplash.com/photo-1544735716-392fe2489ffa?auto=format&fit=crop&w=1000&q=80",
                Rating = 5.0,
                TicketPrice = "150.000 VNĐ - 250.000 VNĐ",
                BestTimeToVisit = "Tháng 4 - Tháng 8"
            },
            new Landmark
            {
                Name = "Đô thị cổ Hội An",
                Category = "Lịch sử - Văn hóa",
                Region = "Miền Trung",
                Address = "Thành phố Hội An, Tỉnh Quảng Nam",
                Latitude = 15.8801,
                Longitude = 108.3380,
                Description = "Thương cảng quốc tế sầm uất từ thế kỷ 16-17 được bảo tồn gần như nguyên vẹn với những bức tường vàng đặc trưng, giàn hoa giấy rực rỡ và đèn lồng lung linh.",
                ImageUrl = "https://images.unsplash.com/photo-1559592413-7cec4d0cae2b?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.9,
                TicketPrice = "120.000 VNĐ / Vé tham quan",
                BestTimeToVisit = "Tháng 2 - Tháng 7"
            },
            new Landmark
            {
                Name = "Bà Nà Hills & Cầu Vàng",
                Category = "Du lịch & Nghỉ dưỡng",
                Region = "Miền Trung",
                Address = "Huyện Hòa Vang, Thành phố Đà Nẵng",
                Latitude = 15.9984,
                Longitude = 107.9947,
                Description = "Khu nghỉ dưỡng đỉnh núi Chúa nổi danh quốc tế với công trình Cầu Vàng được đôi bàn tay khổng lồ rêu phong nâng đỡ giữa biển mây bồng bềnh.",
                ImageUrl = "https://images.unsplash.com/photo-1561053720-76cd73ff22c3?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.8,
                TicketPrice = "900.000 VNĐ",
                BestTimeToVisit = "Tháng 3 - Tháng 9"
            },
            new Landmark
            {
                Name = "Tháp Bà Ponagar Nha Trang",
                Category = "Tâm linh",
                Region = "Miền Trung",
                Address = "Đường 2/4, Thành phố Nha Trang, Khánh Hòa",
                Latitude = 12.2654,
                Longitude = 109.1963,
                Description = "Quần thể đền tháp Chăm Pa cổ xưa xây dựng từ thế kỷ 8 đến thế kỷ 13, thờ nữ thần Yan Po Nagar - Mẹ Xứ Sở của vùng đất Nam Trung Bộ.",
                ImageUrl = "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.6,
                TicketPrice = "30.000 VNĐ",
                BestTimeToVisit = "Quanh năm"
            },
            new Landmark
            {
                Name = "Hồ Tuyền Lâm & Thiền viện Trúc Lâm",
                Category = "Tâm linh",
                Region = "Miền Trung",
                Address = "Thành phố Đà Lạt, Tỉnh Lâm Đồng",
                Latitude = 11.9056,
                Longitude = 108.4357,
                Description = "Hồ nước ngọt thơ mộng nằm lọt thỏm giữa rừng thông ngút ngàn, bên cạnh là thiền viện Trúc Lâm thanh tịnh bậc nhất xứ sở sương mù Đà Lạt.",
                ImageUrl = "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.7,
                TicketPrice = "Miễn phí",
                BestTimeToVisit = "Tháng 11 - Tháng 4"
            },

            // === MIỀN NAM ===
            new Landmark
            {
                Name = "Nhà thờ Đức Bà Sài Gòn",
                Category = "Lịch sử - Văn hóa",
                Region = "Miền Nam",
                Address = "Công xã Paris, Bến Nghé, Quận 1, TP. Hồ Chí Minh",
                Latitude = 10.7798,
                Longitude = 106.6990,
                Description = "Biểu tượng kiến trúc Gothic Pháp độc đáo giữa trung tâm Sài Gòn, được xây dựng hoàn toàn bằng gạch ngói và vật liệu vận chuyển từ Marseille, Pháp.",
                ImageUrl = "https://images.unsplash.com/photo-1574958269340-fa927503f3dd?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.7,
                TicketPrice = "Miễn phí",
                BestTimeToVisit = "Quanh năm (Mùa khô tháng 12 - tháng 4)"
            },
            new Landmark
            {
                Name = "Dinh Độc Lập (Hội trường Thống Nhất)",
                Category = "Lịch sử - Văn hóa",
                Region = "Miền Nam",
                Address = "135 Nam Kỳ Khởi Nghĩa, Quận 1, TP. Hồ Chí Minh",
                Latitude = 10.7769,
                Longitude = 106.6953,
                Description = "Di tích lịch sử quốc gia đặc biệt ghi dấu thời khắc lịch sử trưa ngày 30/4/1975, sở hữu kiến trúc giao thoa Đông - Tây tinh tế của KTS Ngô Viết Thụ.",
                ImageUrl = "https://images.unsplash.com/photo-1583417319070-4a69db38a482?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.7,
                TicketPrice = "65.000 VNĐ",
                BestTimeToVisit = "Quanh năm"
            },
            new Landmark
            {
                Name = "Chợ nổi Cái Răng",
                Category = "Lịch sử - Văn hóa",
                Region = "Miền Nam",
                Address = "Sông Cần Thơ, Quận Cái Răng, Thành phố Cần Thơ",
                Latitude = 10.0055,
                Longitude = 105.7470,
                Description = "Nét văn hóa giao thương sông nước đặc thù của miền Tây Nam Bộ, ghe xuồng tụ họp tấp nập từ tờ mờ sáng với những cây 'bẹo' treo nông sản chào hàng.",
                ImageUrl = "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.6,
                TicketPrice = "50.000 - 100.000 VNĐ / Thuyền",
                BestTimeToVisit = "5:00 - 8:00 sáng hàng ngày"
            },
            new Landmark
            {
                Name = "Đảo ngọc Phú Quốc - Bãi Sao & Sunset Sanato",
                Category = "Du lịch & Nghỉ dưỡng",
                Region = "Miền Nam",
                Address = "Thành phố Phú Quốc, Tỉnh Kiên Giang",
                Latitude = 10.2899,
                Longitude = 103.9840,
                Description = "Hòn đảo lớn nhất Việt Nam sở hữu những bãi biển cát trắng mịn như kem, làn nước trong vắt và các quần thể giải trí biển đẳng cấp quốc tế.",
                ImageUrl = "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1000&q=80",
                Rating = 4.9,
                TicketPrice = "Miễn phí tham quan bãi biển",
                BestTimeToVisit = "Tháng 11 - Tháng 4 (Mùa biển lặng)"
            }
        };

        context.Landmarks.AddRange(landmarks);
        context.SaveChanges();
    }
}
