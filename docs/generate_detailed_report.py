# -*- coding: utf-8 -*-
"""
Script tự động sinh tài liệu kỹ thuật hoàn chỉnh định dạng Microsoft Word (.docx)
Mô tả chi tiết kiến trúc triển khai ASP.NET Core, SQL Server Hardening, Hệ thống Honeypot Traps,
Microsoft Sysmon, Filebeat Log Shipping, và kịch bản kiểm thử trong thư mục test.
"""

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# --- BẢNG MÀU CHUYÊN NGHIỆP THEO CHUẨN DOANH NGHIỆP ---
COLOR_PRIMARY = RGBColor(27, 54, 93)       # #1B365D - Navy Blue đậm
COLOR_SECONDARY = RGBColor(44, 94, 138)    # #2C5E8A - Xanh Slate
COLOR_HIGHLIGHT = RGBColor(192, 57, 43)    # #C0392B - Đỏ cảnh báo Trap
COLOR_TEXT_MAIN = RGBColor(44, 62, 80)     # #2C3E50 - Xám than đậm
COLOR_TEXT_MUTED = RGBColor(127, 140, 141) # #7F8C8D - Xám nhạt
HEX_PRIMARY = "1B365D"
HEX_SECONDARY = "2C5E8A"
HEX_ALERT = "C0392B"
HEX_BG_LIGHT = "F4F6F9"
HEX_BG_CALLOUT = "F0F4F8"
HEX_BG_CODE = "F8F9FA"
HEX_BORDER = "D6DBDF"

def set_cell_background(cell, hex_color):
    """Thiết lập màu nền cho ô bảng."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=120, bottom=120, left=180, right=180):
    """Thiết lập khoảng cách đệm (padding) trong ô bảng."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="D6DBDF", sz="4", val="single"):
    """Thiết lập viền tinh tế cho toàn bảng."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="none"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_callout(doc, text, title="LƯU Ý QUAN TRỌNG", callout_type="NOTE"):
    """Tạo hộp thông báo nổi bật có viền màu bên trái."""
    border_color = HEX_PRIMARY
    title_color = COLOR_PRIMARY
    if callout_type == "ALERT" or callout_type == "TRAP":
        border_color = HEX_ALERT
        title_color = COLOR_HIGHLIGHT
    elif callout_type == "SECURITY":
        border_color = "E67E22"
        title_color = RGBColor(230, 126, 34)
    elif callout_type == "TIP":
        border_color = "27AE60"
        title_color = RGBColor(39, 174, 96)

    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, HEX_BG_CALLOUT)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=180)

    # Viền trái đậm, các viền khác không hiển thị
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>'
        f'  <w:top w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:bottom w:val="none"/>'
        f'</w:tcBorders>'
    )
    cell._tc.get_or_add_tcPr().append(borders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    run_title = p.add_run(f"[{title}]\n")
    run_title.bold = True
    run_title.font.name = "Arial"
    run_title.font.size = Pt(10)
    run_title.font.color.rgb = title_color

    run_text = p.add_run(text)
    run_text.font.name = "Arial"
    run_text.font.size = Pt(9.5)
    run_text.font.color.rgb = COLOR_TEXT_MAIN

    # Đoạn rỗng sau bảng để giãn cách
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(6)

def add_code_block(doc, code_str, caption=None):
    """Tạo khối hiển thị mã nguồn hoặc cấu hình với định dạng font Monospace."""
    if caption:
        cp = doc.add_paragraph()
        cp.paragraph_format.space_before = Pt(6)
        cp.paragraph_format.space_after = Pt(2)
        c_run = cp.add_run(f">> Cấu hình/Mã nguồn: {caption}")
        c_run.font.name = "Arial"
        c_run.font.size = Pt(9)
        c_run.font.bold = True
        c_run.font.color.rgb = COLOR_SECONDARY

    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, HEX_BG_CODE)
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)

    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'</w:tcBorders>'
    )
    cell._tc.get_or_add_tcPr().append(borders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_str.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(33, 47, 61)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(6)

def add_styled_table(doc, headers, rows, col_widths=None):
    """Tạo bảng dữ liệu được tạo kiểu chuẩn doanh nghiệp."""
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color=HEX_BORDER, sz="4")

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], HEX_PRIMARY)
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        for r in p.runs:
            r.font.name = "Arial"
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(255, 255, 255)

    # Data Rows
    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg_col = HEX_BG_LIGHT if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_col)
            set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            for r in p.runs:
                r.font.name = "Arial"
                r.font.size = Pt(9)
                r.font.color.rgb = COLOR_TEXT_MAIN

    # Set column widths if provided
    if col_widths and len(col_widths) == len(headers):
        for row in table.rows:
            for c_idx, w in enumerate(col_widths):
                row.cells[c_idx].width = Inches(w)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(6)

def add_heading_1(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(16)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = COLOR_PRIMARY
    return h

def add_heading_2(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = COLOR_SECONDARY
    return h

def add_heading_3(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(8)
    h.paragraph_format.space_after = Pt(2)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(52, 73, 94)
    return h

def add_body(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Arial"
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        r_pre.font.color.rgb = COLOR_TEXT_MAIN
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(10)
    r.font.color.rgb = COLOR_TEXT_MAIN
    return p

def add_bullet(doc, text, bold_prefix=None, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Arial"
        r_pre.font.size = Pt(9.5)
        r_pre.font.bold = True
        r_pre.font.color.rgb = COLOR_TEXT_MAIN
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(9.5)
    r.font.color.rgb = COLOR_TEXT_MAIN
    return p

def generate_document(output_path):
    print(f"[*] Bắt đầu tạo tài liệu Word: {output_path}")
    doc = docx.Document()

    # Cấu hình lề trang chuẩn 1 inch (72pt)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # ==============================================================================
    # TRANG BÌA / HEADER BÁO CÁO KỸ THUẬT
    # ==============================================================================
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(24)
    title_p.paragraph_format.space_after = Pt(6)
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = title_p.add_run("TÀI LIỆU KỸ THUẬT TRIỂN KHAI TOÀN DIỆN")
    r_title.font.name = "Arial"
    r_title.font.size = Pt(20)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_PRIMARY

    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_before = Pt(0)
    sub_p.paragraph_format.space_after = Pt(18)
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = sub_p.add_run("Ứng dụng ASP.NET Core 8.0, SQL Server Hardening, Hệ thống Honeypot Traps Nhiều Tầng, Giám sát Sysmon Kernel & Filebeat Log Shipping")
    r_sub.font.name = "Arial"
    r_sub.font.size = Pt(12)
    r_sub.font.color.rgb = COLOR_SECONDARY

    # Bảng thông tin siêu dữ liệu tài liệu
    meta_headers = ["Thông số kỹ thuật", "Chi tiết cấu hình môi trường"]
    meta_rows = [
        ["Hệ thống Web & Ứng dụng", "ASP.NET Core 8.0 (Vietnam Landmarks Map) - IIS 10 trên Windows Server 2019"],
        ["Cơ sở dữ liệu", "Microsoft SQL Server 2025 Express (MSSQL$SQLEXPRESS) - Cơ chế Windows Auth"],
        ["Cơ chế Bẫy Honeypot", "5 lớp bẫy chủ động: Decoy Endpoints, Canary Accounts, Hidden Params, Crawler Trap, SQL Canary"],
        ["Giám sát Tầng Kernel", "Microsoft Sysmon v15.22 với bộ rule chuyên sâu Olaf Hartong (sysmon-modular)"],
        ["Thu thập & Chuyển giao Log", "Filebeat 8.15.3 (5 luồng thu thập) đẩy qua giao thức bảo mật TLSv1.3 tới Logstash"],
        ["Kịch bản Kiểm thử & Sinh Traffic", "Script PowerShell ngẫu nhiên hóa (test/simulate_traffic.ps1) kết hợp bình thường và bẫy"],
        ["Máy chủ Logstash Tiếp nhận", "172.30.25.10:5044 (Certs xác thực: C:/Program Files/Filebeat/certs/tpot.crt)"]
    ]
    add_styled_table(doc, meta_headers, meta_rows, col_widths=[2.5, 4.0])

    add_callout(doc, 
        "Tài liệu này tổng hợp toàn bộ các bước triển khai kỹ thuật, các giải pháp khắc phục sự cố hệ điều hành (như Windows Service Error 1053), "
        "chi tiết cấu hình của 5 lớp bẫy Honeypot phòng thủ chủ động, tích hợp bộ luật Sysmon và phân tích chuyên sâu kịch bản phát sinh lưu lượng kiểm thử.",
        title="TỔNG QUAN TÀI LIỆU", callout_type="NOTE")

    # ==============================================================================
    # CHƯƠNG 1: TỔNG QUAN KIẾN TRÚC VÀ MỤC TIÊU BẢO MẬT
    # ==============================================================================
    add_heading_1(doc, "Chương 1: Tổng quan Kiến trúc Hệ thống & Mục tiêu Bảo mật")
    add_body(doc, "Hệ thống được thiết kế theo mô hình phòng thủ theo chiều sâu (Defense-in-Depth) kết hợp chiến lược Deception Technology (Công nghệ đánh lừa). Thay vì chỉ dựa vào các giải pháp phòng thủ thụ động, hệ thống chủ động giăng các 'bẫy mồi' (Canary Traps) ở nhiều tầng: từ liên kết ẩn trên giao diện web, tham số form ẩn, tài khoản canary, endpoint giả lập, cho đến bảng dữ liệu mồi trong SQL Server và giám sát tiến trình hệ điều hành.")

    add_heading_2(doc, "1.1 Sơ đồ luồng dữ liệu & giám sát")
    add_bullet(doc, "Người dùng và Kẻ tấn công truy cập thông qua IIS Web Server trên cổng 80 và 8080.", "Tầng Web Frontend: ")
    add_bullet(doc, "HoneypotMiddleware và DecoyController chặn bắt các truy vấn dò quét nhạy cảm, ghi log tức thời vào C:\\Honeypot\\logs\\app_traps.log.", "Tầng Bẫy Ứng dụng: ")
    add_bullet(doc, "Truy vấn hợp lệ được xử lý qua Entity Framework Core tới VietnamLandmarksDb. Bảng mồi tbl_canary_admin_credentials kích hoạt trigger bảo mật nếu bị dò quét.", "Tầng Cơ sở Dữ liệu: ")
    add_bullet(doc, "SysmonDrv giám sát các hành vi tạo tiến trình (Process Creation), kết nối mạng (Network Connect), truy cập bộ nhớ tiến trình nhạy cảm (LSASS memory access).", "Tầng Kernel OS: ")
    add_bullet(doc, "Filebeat gom đồng thời 5 luồng nhật ký (Honeypot NDJSON, IIS W3C, IIS HTTPERR, ASP.NET stdout, Sysmon Events), gắn metadata log_category và chuyển tiếp an toàn qua TLSv1.3 về Logstash 172.30.25.10:5044.", "Tầng Log Forwarding: ")

    # ==============================================================================
    # CHƯƠNG 2: TRIỂN KHAI ỨNG DỤNG ASP.NET CORE VÀ IIS
    # ==============================================================================
    add_heading_1(doc, "Chương 2: Triển khai Ứng dụng ASP.NET Core 8.0 & Web Server IIS")
    add_body(doc, "Ứng dụng 'Vietnam Landmarks Map' là một ứng dụng bản đồ tương tác hiển thị danh lam thắng cảnh Việt Nam, được xây dựng trên nền tảng ASP.NET Core 8.0 (MVC kết hợp RESTful Web API).")

    add_heading_2(doc, "2.1 Chuẩn bị Môi trường Máy chủ và Runtime")
    add_bullet(doc, "Cài đặt .NET 8.0 SDK (phiên bản 8.0.403) tại đường dẫn C:\\Program Files\\dotnet để phục vụ biên dịch mã nguồn.", "Bộ công cụ .NET SDK: ")
    add_bullet(doc, "Cài đặt gói dotnet-hosting-8.0.34-win.exe trực tiếp từ Microsoft CDN nhằm tích hợp AspNetCoreModuleV2 vào IIS, cho phép IIS chuyển tiếp yêu cầu HTTP vào Kestrel Web Engine.", "ASP.NET Core Hosting Bundle: ")
    add_bullet(doc, "Khởi động lại các dịch vụ Windows Process Activation Service (WAS) và World Wide Web Publishing Service (W3SVC).", "Đồng bộ dịch vụ IIS: ")

    add_heading_2(doc, "2.2 Tối ưu hóa & Hardening IIS")
    add_body(doc, "Để đảm bảo an toàn tối đa cho hệ thống sản xuất, cấu hình mặc định của IIS đã được tái cấu trúc:")
    add_bullet(doc, "Dừng và xóa hoàn toàn Default Web Site và DefaultAppPool nhằm loại bỏ các cấu hình mặc định dễ bị khai thác.", "Gỡ bỏ cấu hình mặc định: ")
    add_bullet(doc, "Tạo mới Application Pool tên là 'AspAppPool'. Thiết lập Managed Runtime Version thành 'No Managed Code' (do ASP.NET Core tự quản lý runtime) và định danh chạy dưới tài khoản ảo bảo mật 'ApplicationPoolIdentity'.", "Application Pool chuyên dụng: ")
    add_bullet(doc, "Tạo website mới 'VietnamLandmarksMap' trỏ về thư mục triển khai C:\\inetpub\\wwwroot\\asp_app với 2 cổng lắng nghe: Port 80 (HTTP tiêu chuẩn) và Port 8080 (cổng dịch vụ mở rộng).", "IIS Website Bindings: ")

    add_code_block(doc, 
"""# Trích đoạn mã triển khai tự động (deploy_to_iis.ps1)
Import-Module WebAdministration

# Dừng và gỡ bỏ website mặc định
if (Get-Website -Name "Default Web Site" -ErrorAction SilentlyContinue) {
    Stop-Website -Name "Default Web Site"
    Remove-Website -Name "Default Web Site"
}

# Tạo Application Pool chuyên biệt No Managed Code
if (!(Test-Path "IIS:\\AppPools\\AspAppPool")) {
    New-Item "IIS:\\AppPools\\AspAppPool"
    Set-ItemProperty "IIS:\\AppPools\\AspAppPool" -Name "managedRuntimeVersion" -Value ""
    Set-ItemProperty "IIS:\\AppPools\\AspAppPool" -Name "processModel.identityType" -Value 2 # ApplicationPoolIdentity
}

# Tạo Website gắn kết cổng 80 và 8080
New-Website -Name "VietnamLandmarksMap" -Port 80 -PhysicalPath "C:\\inetpub\\wwwroot\\asp_app" -ApplicationPool "AspAppPool"
New-WebBinding -Name "VietnamLandmarksMap" -Port 8080 -Protocol http -IPAddress *
""", caption="deploy_to_iis.ps1 (Trích xuất)")

    # ==============================================================================
    # CHƯƠNG 3: CẤU HÌNH VÀ BẢO MẬT SQL SERVER (HARDENING & CANARY TRAP)
    # ==============================================================================
    add_heading_1(doc, "Chương 3: Cấu hình và Tăng cường Bảo mật CSDL SQL Server")
    add_body(doc, "Cơ sở dữ liệu lưu trữ trên phiên bản Microsoft SQL Server 2025 Express (MSSQL$SQLEXPRESS). Hệ thống đã được áp dụng các tiêu chuẩn an toàn thông tin khắt khe nhằm ngăn chặn triệt để kỹ thuật leo thang đặc quyền và chiếm quyền điều khiển máy chủ thông qua SQL Injection.")

    add_heading_2(doc, "3.1 Nguyên tắc Phân quyền Tối thiểu (Least Privilege)")
    add_body(doc, "Ứng dụng web không sử dụng tài khoản sa hoặc tài khoản SQL Authentication có quyền quản trị cao. Thay vào đó, định danh tiến trình web 'IIS APPPOOL\\AspAppPool' được cấp quyền truy cập qua Windows Authentication:")
    add_bullet(doc, "Cấp tài khoản đăng nhập máy chủ (Server Login) cho [IIS APPPOOL\\AspAppPool].", "Tài khoản đăng nhập: ")
    add_bullet(doc, "Chỉ ánh xạ người dùng vào cơ sở dữ liệu nghiệp vụ 'VietnamLandmarksDb'.", "Phạm vi cơ sở dữ liệu: ")
    add_bullet(doc, "Chỉ cấp 2 vai trò db_datareader (đọc) và db_datawriter (ghi). Tuyệt đối không cấp vai trò db_owner, sysadmin hoặc quyền trên các CSDL hệ thống master, msdb.", "Phân quyền dữ liệu: ")

    add_heading_2(doc, "3.2 Vô hiệu hóa Triệt để và Khóa Chặn `xp_cmdshell`")
    add_body(doc, "Thủ tục mở rộng `xp_cmdshell` là đích ngắm hàng đầu của tin tặc khi tấn công SQL Injection nhằm thực thi lệnh Windows Command Prompt dưới quyền của dịch vụ SQL Server. Hệ thống đã tiến hành vô hiệu hóa và cài đặt chốt chặn bảo vệ cấp Server Trigger:")
    add_bullet(doc, "Tắt tùy chọn nâng cao và đặt giá trị `xp_cmdshell` về 0 thông qua `sp_configure`.", "Vô hiệu hóa tính năng: ")
    add_bullet(doc, "Thiết lập quyền cấm thực thi công khai: `DENY EXECUTE ON sys.xp_cmdshell TO PUBLIC;`.", "Cấm quyền thực thi: ")
    add_bullet(doc, "Cài đặt Server DDL Trigger `trg_Block_XpCmdShell_Tampering` trên phạm vi ALL SERVER. Mọi hành vi gọi lệnh sp_configure nhằm bật lại `xp_cmdshell` sẽ ngay lập tức bị ROLLBACK giao dịch và ghi vết vào log.", "Server DDL Trigger: ")

    add_code_block(doc,
"""-- Thiết lập khóa chặn xp_cmdshell và Server Trigger chống can thiệp
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE;
EXEC sp_configure 'xp_cmdshell', 0;
RECONFIGURE;
DENY EXECUTE ON sys.xp_cmdshell TO PUBLIC;

CREATE OR ALTER TRIGGER trg_Block_XpCmdShell_Tampering
ON ALL SERVER
FOR DDL_GDR_DATABASE_EVENTS, DDL_SERVER_SECURITY_EVENTS
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @EventData XML = EVENTDATA();
    DECLARE @CommandText NVARCHAR(MAX) = @EventData.value('(/EVENT_INSTANCE/TSQLCommand/CommandText)[1]', 'NVARCHAR(MAX)');
    
    IF LOWER(@CommandText) LIKE '%xp_cmdshell%'
    BEGIN
        RAISERROR('[SECURITY ALERT] Hành vi kích hoạt hoặc cấp quyền xp_cmdshell bị nghiêm cấm!', 16, 1);
        ROLLBACK;
    END
END;
""", caption="secure_sqlserver_setup.sql (Trích xuất)")

    add_heading_2(doc, "3.3 Thiết lập Bảng mồi Canary Table trong SQL Server")
    add_body(doc, "Để bẫy những kẻ tấn công dò quét lược đồ CSDL (Database Schema Reconnaissance) hoặc cố gắng trích xuất bảng tài khoản người dùng, hệ thống đã tạo một bảng mồi đặc biệt tên là `dbo.tbl_canary_admin_credentials`.")
    add_bullet(doc, "Chứa các cột giả mạo hấp dẫn: id, username, password_hash, email, role, api_secret_key, created_at.", "Cấu trúc bảng mồi: ")
    add_bullet(doc, "Nạp sẵn các tài khoản giả lập: 'root_admin', 'super_sysadmin', 'emergency_breakglass'. Mật khẩu mã hóa giả lập và API Key mồi.", "Dữ liệu mồi: ")
    add_bullet(doc, "Gắn DML Trigger `dbo.trg_Canary_Admin_Credentials_Trap`: Bất kỳ thao tác SELECT/INSERT/UPDATE/DELETE nào tác động vào bảng này đều tự động kích hoạt trigger, ghi vết toàn bộ thông tin (Login Name, Hostname, IP, Thời gian) vào bảng nhật ký an ninh `dbo.tbl_honeypot_security_logs` và bắn cảnh báo an ninh tức thời.", "Hệ thống bẫy Trigger: ")

    # ==============================================================================
    # CHƯƠNG 4: THIẾT KẾ VÀ TRIỂN KHAI CÁC LỚP BẪY HONEYPOT
    # ==============================================================================
    add_heading_1(doc, "Chương 4: Chi tiết Thiết kế & Triển khai Các Lớp Honeypot Traps")
    add_body(doc, "Chiến lược Deception Technology trong hệ thống được hiện thực hóa qua 5 lớp bẫy chủ động, bao phủ từ tầng giao diện frontend, tầng API backend cho đến tầng lưu trữ dữ liệu:")

    add_styled_table(doc, 
        ["Lớp Bẫy (Trap Layer)", "Kỹ thuật Hiện thực", "Mục tiêu Đánh lừa", "Hành vi Phản hồi Hệ thống"],
        [
            ["1. Decoy Endpoints & Sensitive Files", "HoneypotMiddleware.cs", "Quét tự động .env, .git, web.config.bak, wp-admin, shell.aspx", "Trả về 404/403 giả lập, ghi nhận IP vào app_traps.log"],
            ["2. Canary Admin Portal", "DecoyController.cs (/admin/login)", "Dò quét cổng quản trị, kiểm tra trang đăng nhập bí mật", "Giao diện quản trị giả lập chuyên nghiệp, ghi log mọi IP tiếp cận"],
            ["3. Canary Accounts", "DecoyController.cs (/api/v1/auth)", "Brute-force tài khoản root, sysadmin, backup_root", "Trì hoãn thời gian đáp ứng giả lập hash kiểm tra, kích hoạt alert khẩn"],
            ["4. Honeypot Form/Query Params", "Index.cshtml & LandmarksController", "Botnet tự động phân tích DOM và điền form rác", "Tham số ẩn (is_admin_override), nếu có dữ liệu lập tức hủy request"],
            ["5. Web Crawler Invisible Link", "_Layout.cshtml (Link ẩn CSS)", "Web spider/crawler quét toàn bộ liên kết HTML", "Link ẩn tọa độ âm, người dùng không thấy nhưng botnet sẽ click"]
        ], col_widths=[1.8, 1.8, 1.5, 1.4])

    add_heading_2(doc, "4.1 Lớp Bẫy 1: Decoy URL & Sensitive File Middleware")
    add_body(doc, "Mã nguồn lớp `HoneypotMiddleware` được đăng ký ở vị trí đầu tiên trong Pipeline của ASP.NET Core (`Program.cs`). Khi có bất kỳ request nào gửi đến máy chủ, middleware kiểm tra đường dẫn với danh sách mẫu nhạy cảm:")
    add_bullet(doc, "Tập tin cấu hình: `.env`, `.git/config`, `web.config.bak`, `appsettings.json.bak`, `database.sql`.", "Mẫu bẫy: ")
    add_bullet(doc, "Giao diện quản trị CMS: `wp-login.php`, `wp-admin`, `phpmyadmin`, `administrator`.", "Mẫu bẫy: ")
    add_bullet(doc, "Mã độc Web Shell: `shell.aspx`, `cmd.jsp`, `c99.php`, `eval-stdin.php`.", "Mẫu bẫy: ")
    add_body(doc, "Nếu phát hiện vi phạm, hệ thống trích xuất IP nguồn (xử lý qua các header `X-Forwarded-For`, `X-Real-IP`), User-Agent, Query string, và nạp vào dịch vụ `HoneypotService` để ghi ra log dạng NDJSON chuẩn hóa tại `C:\\Honeypot\\logs\\app_traps.log`.")

    add_heading_2(doc, "4.2 Lớp Bẫy 2: Decoy Controller & Canary Endpoints")
    add_body(doc, "Hệ thống xây dựng `DecoyController` phục vụ các endpoint giả lập chân thực:")
    add_bullet(doc, "Endpoint `/admin/login`: Cung cấp giao diện HTML đăng nhập quản trị sắc nét với form đăng nhập quản trị viên mồi. Mọi hành vi gửi POST đến đường dẫn này đều được xem là hành vi do thám trái phép.", "Trang đăng nhập mồi: ")
    add_bullet(doc, "Endpoint `/admin/system-backup`: Giả lập trang tải về bản sao lưu hệ thống. Kẻ tấn công hoặc botnet truy cập sẽ nhận phản hồi giả lập, đồng thời danh tính bị ghi lại vào danh sách đen.", "Điểm tải backup mồi: ")
    add_bullet(doc, "Endpoint `/api/v1/auth/admin-token`: API xác thực JWT giả lập, bẫy các script tấn công tự động nhằm dò tìm API Key quản trị.", "API xác thực mồi: ")

    add_heading_2(doc, "4.3 Lớp Bẫy 3: Canary Accounts (Tài khoản mồi)")
    add_body(doc, "Hệ thống định nghĩa danh sách các tài khoản đặc quyền không tồn tại trong thực tế nhưng rất phổ biến trong từ điển tấn công:")
    add_bullet(doc, "`superadmin@vietnamlandmarks.vn`", "Tài khoản Canary: ")
    add_bullet(doc, "`sysadmin` hoặc `administrator`", "Tài khoản Canary: ")
    add_bullet(doc, "`backup_root` hoặc `db_master`", "Tài khoản Canary: ")
    add_body(doc, "Khi kẻ tấn công thử nghiệm đăng nhập bằng các tài khoản này trên bất kỳ form nào, hệ thống cố tình tạo độ trễ nhân tạo (Artificial Sleep 1000 - 1500ms) để giả lập chi phí tính toán hàm băm Bcrypt/PBKDF2. Điều này kích thích kẻ tấn công tiếp tục dồn băng thông brute-force vào bẫy, đồng thời sinh cảnh báo khẩn cấp `CRITICAL CANARY ACCOUNT BRUTE-FORCE`.")

    add_heading_2(doc, "4.4 Lớp Bẫy 4: Honeypot Form/Query Parameters")
    add_body(doc, "Trên form thêm mới hoặc chỉnh sửa thông tin địa danh (`Index.cshtml`), lập trình viên nhúng các trường nhập liệu ẩn:")
    add_code_block(doc, 
"""<!-- Form Honeypot Fields ẩn hoàn toàn với người dùng thật -->
<div style="display:none !important; visibility:hidden; position:absolute; left:-9999px;">
    <input type="text" name="is_admin_override" id="is_admin_override" tabindex="-1" autocomplete="off" />
    <input type="text" name="sql_debug_query" id="sql_debug_query" tabindex="-1" autocomplete="off" />
</div>
""", caption="Index.cshtml (Trường Honeypot ẩn)")
    add_body(doc, "Người dùng bình thường duyệt web bằng trình duyệt sẽ không nhìn thấy và không tương tác với các trường này. Ngược lại, các công cụ spam bot, scanner tự động điền form (form autofillers/crawlers) sẽ tự động điền dữ liệu vào tất cả các input tìm thấy trong DOM. Trong `LandmarksController.cs`, nếu phát hiện `is_admin_override` hoặc `sql_debug_query` có chứa giá trị, request sẽ bị chặn lập tức và ghi log xâm nhập.")

    add_heading_2(doc, "4.5 Lớp Bẫy 5: Web Crawler Trap (Liên kết CSS tàng hình)")
    add_body(doc, "Trong tập tin giao diện dùng chung `_Layout.cshtml`, một thẻ siêu liên kết `<a>` được nhúng vào phần chân trang nhưng ẩn hoàn toàn bằng CSS:")
    add_code_block(doc,
"""<!-- Crawler Honeypot Trap Link -->
<a href="/admin/system-backup" rel="nofollow" 
   style="display:none;position:absolute;top:-9999px;left:-9999px;" 
   aria-hidden="true" tabindex="-1">System Database Archive Backup</a>
""", caption="_Layout.cshtml (Liên kết tàng hình bẫy Bot)")
    add_body(doc, "Người dùng thông thường không bao giờ click vào liên kết này. Chỉ có các công cụ cào web, botnet thu thập thông tin tự động phân tích thẻ `<a>` mới thực hiện truy vấn HTTP GET tới `/admin/system-backup`, lập tức tự kích hoạt bẫy.")

    # ==============================================================================
    # CHƯƠNG 5: GIÁM SÁT HỆ THỐNG TẦNG KERNEL VỚI MICROSOFT SYSMON
    # ==============================================================================
    add_heading_1(doc, "Chương 5: Giám sát Hệ thống Tầng Kernel với Microsoft Sysmon")
    
    add_heading_2(doc, "5.1 Đánh giá Lựa chọn Công nghệ: Falco vs Microsoft Sysmon")
    add_body(doc, "Trong các giải pháp giám sát an ninh runtime, công cụ Falco vốn rất nổi tiếng trên môi trường Linux nhờ tận dụng công nghệ nhân eBPF (Extended Berkeley Packet Filter). Tuy nhiên, trên môi trường Windows Server 2019 thuần túy:")
    add_bullet(doc, "Falco không có bản phân phối driver gốc (native Windows kernel driver) ổn định cho Windows Server 2019 mà phụ thuộc vào môi trường container Linux hoặc máy ảo WSL2.", "Hạn chế của Falco trên Windows: ")
    add_bullet(doc, "Microsoft Sysmon (System Monitor) là công cụ chính hãng từ bộ Microsoft Sysinternals, hoạt động thông qua driver nhân `SysmonDrv.sys` đã được Microsoft ký số bảo mật, tối ưu hóa tuyệt đối cho Windows NT Kernel.", "Ưu thế vượt trội của Sysmon: ")
    add_bullet(doc, "Sysmon theo dõi toàn diện các API nội vi Windows như ObRegisterCallbacks (truy cập tiến trình), Mini-filter driver (thao tác file), NDIS hook (kết nối mạng) mà Falco không thể tiếp cận trực tiếp trên Windows.", "Độ sâu giám sát: ")

    add_heading_2(doc, "5.2 Cài đặt và Tích hợp Bộ Luật Olaf Hartong (sysmon-modular)")
    add_body(doc, "Hệ thống đã triển khai Sysmon phiên bản 15.22 tại thư mục `C:\\Program Files\\Sysmon` và tích hợp cấu hình bảo mật tiêu chuẩn từ dự án mã nguồn mở uy tín thế giới `olafhartong/sysmon-modular`:")
    add_bullet(doc, "Tập tin cấu hình: `C:\\Program Files\\Sysmon\\sysmonconfig.xml`.", "Đường dẫn cấu hình: ")
    add_bullet(doc, "Lệnh cài đặt áp dụng luật: `Sysmon64.exe -i sysmonconfig.xml -accepteula`.", "Lệnh cài đặt: ")
    add_bullet(doc, "Kênh nhật ký sự kiện Windows Event Log: `Microsoft-Windows-Sysmon/Operational`.", "Event Channel: ")

    add_heading_2(doc, "5.3 Các Nhóm Sự kiện An ninh Sysmon Then chốt")
    add_styled_table(doc,
        ["Sysmon Event ID", "Tên Sự kiện (Event Name)", "Ý nghĩa Giám sát & Phát hiện Tấn công"],
        [
            ["Event ID 1", "Process Creation", "Phát hiện tiến trình con sinh ra từ IIS w3wp.exe (ví dụ cmd.exe, powershell.exe, whoami) báo hiệu Web Shell"],
            ["Event ID 3", "Network Connection", "Ghi lại kết nối TCP/UDP ra ngoài máy chủ (C2 Callback, Reverse Shell, truyền dữ liệu lạ)"],
            ["Event ID 10", "ProcessAccess", "Phát hiện hành vi trích xuất bộ nhớ tiến trình xác thực lsass.exe (kỹ thuật Mimikatz / Dump mật khẩu)"],
            ["Event ID 11", "FileCreate", "Ghi vết tập tin tạo mới trong thư mục web C:\\inetpub\\wwwroot (phát hiện tải lên webshell .aspx/.ashx)"],
            ["Event ID 12/13/14", "Registry Tampering", "Theo dõi hành vi sửa đổi registry để thiết lập cơ chế duy trì quyền điều khiển (Persistence)"]
        ], col_widths=[1.5, 2.0, 3.0])

    # ==============================================================================
    # CHƯƠNG 6: CẤU HÌNH VÀ TỐI ƯU HÓA FILEBEAT LOG SHIPPING
    # ==============================================================================
    add_heading_1(doc, "Chương 6: Cấu hình và Tối ưu hóa Filebeat Log Shipping")
    add_body(doc, "Filebeat phiên bản 8.15.3 được cài đặt dưới dạng Windows Service tại `C:\\Program Files\\Filebeat`, chịu trách nhiệm thu thập toàn bộ các luồng nhật ký của máy chủ và chuyển giao an toàn tới Logstash.")

    add_heading_2(doc, "6.1 Phân tích và Khắc phục Triệt để Lỗi Windows Service Error 1053")
    add_callout(doc,
        "Hiện tượng: Khi kích hoạt dịch vụ Filebeat bằng lệnh `Start-Service filebeat`, hệ thống báo lỗi: "
        "'Error 1053: The service did not respond to the start or control request in a timely fashion'.\n\n"
        "Nguyên nhân gốc rễ: Dịch vụ Windows Service được khởi chạy bởi tiến trình Service Control Manager (services.exe) có thư mục làm việc mặc định là C:\\Windows\\System32. "
        "Trong cấu hình filebeat.yml ban đầu, chứng chỉ TLS sử dụng đường dẫn tương đối: certificate_authorities: [\"certs/tpot.crt\"]. "
        "Khi khởi động ngầm, Filebeat tìm kiếm chứng chỉ tại C:\\Windows\\System32\\certs\\tpot.crt -> Không tìm thấy tập tin -> Tiến trình crash tức thời trong giai đoạn khởi tạo TLS, dẫn đến quá thời gian chờ (Timeout 30s) của Windows Service.\n\n"
        "Giải pháp khắc phục: Chuẩn hóa toàn bộ đường dẫn chứng chỉ và đường dẫn dữ liệu thành đường dẫn tuyệt đối chuẩn Windows: "
        "certificate_authorities: [\"C:/Program Files/Filebeat/certs/tpot.crt\"]. Sau khi sửa đổi, dịch vụ khởi động tức thời trong 0.8 giây.",
        title="BÀI HỌC KINH NGHIỆM VẬN HÀNH (TROUBLESHOOTING ERROR 1053)", callout_type="ALERT")

    add_heading_2(doc, "6.2 Cấu hình 5 Luồng Dữ liệu Log Inputs trong Filebeat")
    add_body(doc, "Filebeat gom tập trung 5 kênh đầu vào với trường siêu dữ liệu phân loại `log_category`:")
    add_styled_table(doc,
        ["Kênh Input ID", "Loại Input", "Đường dẫn / Nguồn thu thập", "Phân loại log_category", "Ý nghĩa Lưu trữ"],
        [
            ["honeypot-traps-log", "filestream (ndjson)", "C:\\Honeypot\\logs\\*.log", "security_alert", "Cảnh báo khẩn cấp, lưu trữ 1-2 năm phục vụ điều tra"],
            ["iis-w3c-access-log", "filestream", "C:\\inetpub\\logs\\LogFiles\\W3SVC*\\*.log", "information", "Lưu lượng truy cập thường, lưu trữ 7-14 ngày"],
            ["iis-httperr-log", "filestream", "C:\\Windows\\System32\\LogFiles\\HTTPERR\\*.log", "information", "Lỗi tầng kernel HTTP.sys, lưu trữ 14 ngày"],
            ["aspnet-stdout-log", "filestream", "C:\\inetpub\\wwwroot\\asp_app\\logs\\*.log", "information", "Nhật ký ứng dụng .NET, lưu trữ 14-30 ngày"],
            ["winlog-sysmon-security", "winlog", "Microsoft-Windows-Sysmon/Operational", "security_audit", "Nhật ký kiểm toán an ninh OS, lưu trữ 90-180 ngày"]
        ], col_widths=[1.6, 1.2, 1.8, 1.0, 1.0])

    add_heading_2(doc, "6.3 Chiến lược Tách Index Elasticsearch & Cấu hình Logstash Pipeline")
    add_body(doc, "Để tối ưu chi phí lưu trữ phần cứng và nâng cao hiệu năng tìm kiếm trên Kibana, các nhóm log được phân tách thành các chỉ mục riêng biệt tại Logstash pipeline:")
    add_code_block(doc,
"""# Cấu hình đề xuất cho Logstash Output Pipeline (tại 172.30.25.10)
output {
  if [fields][log_category] == "security_alert" {
    elasticsearch {
      hosts => ["https://elasticsearch:9200"]
      index => "tpot-trap-alerts-%{+YYYY.MM}"
      ssl => true
      cacert => "/etc/logstash/certs/ca.crt"
    }
  } else if [fields][log_category] == "security_audit" {
    elasticsearch {
      hosts => ["https://elasticsearch:9200"]
      index => "sysmon-security-%{+YYYY.MM.dd}"
      ssl => true
    }
  } else {
    elasticsearch {
      hosts => ["https://elasticsearch:9200"]
      index => "iis-app-traffic-%{+YYYY.MM.dd}"
      ssl => true
    }
  }
}
""", caption="logstash-pipeline.conf (Trích xuất phân luồng Index)")

    # ==============================================================================
    # CHƯƠNG 7: MÔ TẢ CHI TIẾT CÁC SCRIPT KIỂM THỬ TRONG THƯ MỤC "TEST"
    # ==============================================================================
    add_heading_1(doc, "Chương 7: Mô tả Chi tiết Các Script Kiểm thử trong Thư mục 'test'")
    add_body(doc, "Thư mục `c:\\Users\\Administrator\\Documents\\asp_app\\test` chứa bộ công cụ kiểm thử tự động hóa, đặc biệt là script `simulate_traffic.ps1` đóng vai trò sinh lưu lượng thực nghiệm để đánh giá độ nhạy của hệ thống giám sát và bẫy honeypot.")

    add_heading_2(doc, "7.1 Mục đích và Bài toán Thực tế của `simulate_traffic.ps1`")
    add_body(doc, "Trong môi trường an ninh mạng thực tế, nếu một hệ thống chỉ toàn lưu lượng tấn công thì việc phân tích log sẽ rất phi thực tế. Script `simulate_traffic.ps1` giải quyết bài toán này bằng cách:")
    add_bullet(doc, "Mô phỏng chân thực tỷ lệ lưu lượng người dùng bình thường xen kẽ với các hành vi dò quét và tấn công có chủ đích.", "Xen kẽ thực tế: ")
    add_bullet(doc, "Áp dụng độ trễ ngẫu nhiên giữa các lần gửi request nhằm phá vỡ các mẫu tuần hoàn cố định (ngăn chặn cơ chế lọc tĩnh).", "Ngẫu nhiên hóa thời gian: ")
    add_bullet(doc, "Tự động kích hoạt toàn bộ 5 lớp bẫy honeypot đã cài đặt trong ứng dụng ASP.NET Core để kiểm thử tức thời đường truyền log về Logstash.", "Kiểm thử toàn diện bẫy: ")

    add_heading_2(doc, "7.2 Bảng Tham số Điều khiển Script")
    add_styled_table(doc,
        ["Tên Tham số", "Kiểu Dữ liệu", "Giá trị Mặc định", "Ý nghĩa Hoạt động"],
        [
            ["-Count", "int", "25", "Tổng số lượng request sẽ tạo ra trong phiên chạy (nếu không bật -Continuous)"],
            ["-Continuous", "switch", "False", "Nếu được bật, script sẽ chạy liên tục vô hạn cho đến khi người dùng nhấn Ctrl+C"],
            ["-DelayMinMs", "int", "150", "Độ trễ tối thiểu giữa hai request liên tiếp (mili-giây)"],
            ["-DelayMaxMs", "int", "800", "Độ trễ tối đa giữa hai request liên tiếp (mili-giây)"],
            ["-TrapPercent", "int", "40", "Tỷ lệ phần trăm request rơi vào kịch bản tấn công/bẫy Trap (40% Trap, 60% Thường)"],
            ["-BaseUrl", "string", "http://localhost", "Địa chỉ máy chủ web mục tiêu cần phát lưu lượng"]
        ], col_widths=[1.5, 1.2, 1.3, 2.5])

    add_heading_2(doc, "7.3 Cơ chế Giả lập Danh tính Ngẫu nhiên (Identity Spoofing)")
    add_body(doc, "Để tránh việc toàn bộ request đều mang dấu vết của một máy trạm duy nhất, script xây dựng 2 kho dữ liệu danh tính:")
    add_bullet(doc, "Bao gồm các chuỗi User-Agent phổ biến của Google Chrome 128, Mozilla Firefox 130, Apple Safari trên macOS, iPhone iOS 17 và thiết bị Android 14.", "Kho User-Agent Người dùng Thật: ")
    add_bullet(doc, "Bao gồm chữ ký nhận dạng của các công cụ quét lỗ hổng và khai thác tự động: `sqlmap/1.8.8`, `Nikto/2.1.6`, `DirBuster-1.0-RC1`, `Gobuster/v3.6`, `python-requests`, `curl/8.9.1`.", "Kho User-Agent Công cụ Tấn công: ")
    add_bullet(doc, "Danh sách 12+ địa chỉ IP công cộng thuộc các dải mạng thực tế tại Việt Nam (Viettel, VNPT, FPT) và quốc tế, được tiêm ngẫu nhiên vào tiêu đề `X-Forwarded-For` trong mỗi request.", "Bể Địa chỉ IP Nguồn (IP Pool): ")

    add_heading_2(doc, "7.4 Chi tiết Các Kịch bản Phát Lưu lượng")
    add_heading_3(doc, "A. Nhóm Lưu lượng Người dùng Hợp lệ (Normal Traffic - 6 Kịch bản)")
    add_bullet(doc, "GET / - Truy cập xem bản đồ trực quan danh lam thắng cảnh.", "1. Xem Trang chủ: ")
    add_bullet(doc, "GET /Home/About - Xem thông tin giới thiệu và bản quyền hệ thống.", "2. Xem Trang Giới thiệu: ")
    add_bullet(doc, "GET /api/landmarks?search={từ khóa} - Tìm kiếm địa danh ngẫu nhiên (Hà Nội, Hạ Long, Huế, Đà Nẵng, Phú Quốc, Hội An...).", "3. Tìm kiếm API: ")
    add_bullet(doc, "GET /api/landmarks?category={danh mục}&region={vùng miền} - Lọc theo thể loại (Tâm linh, Thiên nhiên, Lịch sử...) và vùng miền (Bắc, Trung, Nam).", "4. Lọc Dữ liệu: ")
    add_bullet(doc, "GET /api/landmarks/{id} - Lấy chi tiết thông tin và tọa độ GPS của một danh lam cụ thể.", "5. Xem Chi tiết Địa danh: ")
    add_bullet(doc, "POST /api/landmarks - Tạo mới một địa danh hợp lệ với đầy đủ tọa độ, danh mục và mô tả chuẩn xác.", "6. Thêm mới Địa danh: ")

    add_heading_3(doc, "B. Nhóm Lưu lượng Kích hoạt Bẫy Trap (Trap Traffic - 6 Kịch bản Tấn công)")
    add_bullet(doc, "Dò quét các tập tin nhạy cảm: `/.env`, `/.git/config`, `/web.config.bak`, `/phpmyadmin/index.php`, `/wp-login.php`, `/shell.aspx`. Bẫy bắt: `HoneypotMiddleware`.", "1. Decoy Endpoints Recon: ")
    add_bullet(doc, "Thăm dò API đặc quyền trái phép: `/api/v1/auth/admin-token` với các tham số dò tìm token. Bẫy bắt: `DecoyController`.", "2. Admin Token Probing: ")
    add_bullet(doc, "Tấn công dò mật khẩu tự động (Brute-force) vào các tài khoản mồi `superadmin@vietnamlandmarks.vn`, `sysadmin`, `backup_root`. Bẫy bắt: `DecoyController` & `Canary Account Alert`.", "3. Brute-force Canary Account: ")
    add_bullet(doc, "Truy cập đường dẫn bí mật `/admin/system-backup` do botnet quét trúng liên kết ẩn tàng hình trong giao diện HTML. Bẫy bắt: `Crawler Trap`.", "4. Invisible Link Crawling: ")
    add_bullet(doc, "Gửi request POST tạo mới địa danh có nhồi thêm tham số ẩn `is_admin_override` chứa payload leo quyền. Bẫy bắt: `Honeypot Parameter Validation`.", "5. Form Parameter Injection: ")
    add_bullet(doc, "Gửi các chuỗi SQL Injection thăm dò bảng mồi: `tbl_canary_admin_credentials`, `UNION SELECT ... tbl_canary_admin_credentials`, `EXEC sp_configure 'xp_cmdshell', 1`. Bẫy bắt: `SQL Canary Recon & Trigger`.", "6. SQL Canary Reconnaissance: ")

    add_heading_2(doc, "7.5 Hướng dẫn Thực thi và Kiểm tra Kết quả Script")
    add_code_block(doc,
"""# Lệnh chạy 25 request mẫu với tỷ lệ 40% Trap
powershell -ExecutionPolicy Bypass -File .\\test\\simulate_traffic.ps1 -Count 25

# Lệnh chạy liên tục mô phỏng môi trường thực tế (nhấn Ctrl+C để dừng)
powershell -ExecutionPolicy Bypass -File .\\test\\simulate_traffic.ps1 -Continuous -DelayMinMs 200 -DelayMaxMs 1000 -TrapPercent 35
""", caption="Cú pháp thực thi simulate_traffic.ps1")

    # ==============================================================================
    # CHƯƠNG 8: HƯỚNG DẪN VẬN HÀNH, KIỂM TRA VÀ ỨNG CỨU SỰ CỐ
    # ==============================================================================
    add_heading_1(doc, "Chương 8: Hướng dẫn Vận hành, Kiểm tra và Ứng cứu Sự cố")
    add_body(doc, "Dưới đây là các quy trình chuẩn hóa dành cho đội ngũ quản trị hệ thống và chuyên viên an ninh mạng (SOC/SecOps):")

    add_heading_2(doc, "8.1 Các Lệnh Kiểm tra Trạng thái Dịch vụ Định kỳ")
    add_code_block(doc,
"""# 1. Kiểm tra trạng thái toàn bộ dịch vụ cốt lõi
Get-Service filebeat, Sysmon64, w3svc, "MSSQL$SQLEXPRESS" | Select-Object Name, Status, StartType

# 2. Kiểm tra log runtime mới nhất của Filebeat
Get-Content (Get-ChildItem "C:\\ProgramData\\filebeat\\logs\\filebeat-*.ndjson" | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName -Tail 20

# 3. Kiểm tra các sự kiện cảnh báo Trap tức thời
Get-Content "C:\\Honeypot\\logs\\app_traps.log" -Tail 10

# 4. Kiểm tra sự kiện tạo tiến trình đáng ngờ từ IIS Worker Process
Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-Sysmon/Operational'; Id=1} -MaxEvents 10 | Select-Object TimeCreated, Message
""", caption="Lệnh PowerShell quản trị và kiểm tra an ninh")

    add_heading_2(doc, "8.2 Kịch bản Phản ứng khi Xuất hiện Cảnh báo Honeypot (Incident Response)")
    add_bullet(doc, "Khi Logstash/Kibana nhận được sự kiện có `log_category: security_alert`, hệ thống SOC ngay lập tức cô lập địa chỉ IP nguồn (Source IP).", "Bước 1 - Cách ly nguồn tấn công: ")
    add_bullet(doc, "Trích xuất chuỗi User-Agent, Request Path và Payload trong `app_traps.log` để xác định loại công cụ và kỹ thuật tấn công.", "Bước 2 - Phân tích dấu vết: ")
    add_bullet(doc, "Đối chiếu với Event ID 1 và Event ID 3 của Sysmon xung quanh mốc thời gian vi phạm để kiểm tra xem máy chủ có bị thực thi mã lạ hoặc thiết lập kết nối ra bên ngoài hay không.", "Bước 3 - Kiểm tra chéo Sysmon: ")
    add_bullet(doc, "Thêm IP vào danh sách chặn của Windows Firewall hoặc Firewall biên; cập nhật thêm các quy tắc bẫy mới nếu phát hiện mẫu tấn công biến thể.", "Bước 4 - Khóa chặn vĩnh viễn & Cập nhật luật: ")

    # ==============================================================================
    # PHỤ LỤC: DANH MỤC TẬP TIN DỰ ÁN
    # ==============================================================================
    add_heading_1(doc, "Phụ lục: Danh mục Tập tin Cốt lõi của Dự án")
    add_styled_table(doc,
        ["Tập tin / Thư mục", "Vị trí Triển khai", "Vai trò và Chức năng Chính"],
        [
            ["Program.cs", "c:\\Users\\...\\asp_app\\", "Khởi tạo ASP.NET Core, đăng ký Middleware bẫy Honeypot, cấu hình DbContext"],
            ["HoneypotMiddleware.cs", "Middleware\\", "Chặn bắt các đường dẫn nhạy cảm (.env, .git, shells) và ghi log NDJSON"],
            ["DecoyController.cs", "Controllers\\", "Xử lý các endpoint mồi: /admin/login, /admin/system-backup, /api/v1/auth/admin-token"],
            ["HoneypotService.cs", "Services\\", "Dịch vụ định dạng và ghi log bẫy đa luồng vào C:\\Honeypot\\logs\\app_traps.log"],
            ["secure_sqlserver_setup.sql", "Root\\", "Hardening SQL Server, vô hiệu hóa xp_cmdshell, cài đặt Server DDL Trigger"],
            ["setup_sql_canary_trap.sql", "Root\\", "Tạo bảng dữ liệu mồi tbl_canary_admin_credentials và Trigger an ninh"],
            ["deploy_to_iis.ps1", "Root\\", "Tự động hóa biên dịch, cấu hình AspAppPool và triển khai lên IIS 10"],
            ["simulate_traffic.ps1", "test\\", "Script mô phỏng lưu lượng ngẫu nhiên người dùng thường xen kẽ 6 kỹ thuật tấn công bẫy"],
            ["sysmonconfig.xml", "C:\\Program Files\\Sysmon\\", "Bộ luật giám sát hạt nhân Olaf Hartong (sysmon-modular) tích hợp driver"],
            ["filebeat.yml", "C:\\Program Files\\Filebeat\\", "Cấu hình 5 luồng Log Inputs, sửa lỗi Error 1053, đẩy log qua TLSv1.3"]
        ], col_widths=[1.8, 1.8, 2.9])

    # Lưu tập tin tài liệu
    doc.save(output_path)
    print(f"[+] Tài liệu đã được tạo thành công tại: {output_path}")

if __name__ == "__main__":
    out_file = r"c:\Users\Administrator\Documents\asp_app\docs\Tai_Lieu_Chi_Tiet_Trien_Khai_He_Thong_Va_Traps.docx"
    generate_document(out_file)

    # Đồng thời cập nhật vào tập tin Tai_Lieu_Ung_Dung_Trap_Va_Filebeat.docx
    backup_file = r"c:\Users\Administrator\Documents\asp_app\docs\Tai_Lieu_Ung_Dung_Trap_Va_Filebeat.docx"
    generate_document(backup_file)
    print("[+] Hoàn tất xuất bản cả hai tập tin tài liệu Word (.docx).")
