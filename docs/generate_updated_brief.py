# -*- coding: utf-8 -*-
"""
Script tự động sinh tài liệu bàn giao kỹ thuật hoàn chỉnh:
docs/Trap_ASP_Hive_172.18.8.28_Brief_Ban_Giao.docx
Bổ sung đầy đủ những gì thực sự đã làm ở asp_app:
- Ứng dụng ASP.NET Core 8 & Web Server IIS 10, script tự động deploy_to_iis.ps1
- 5 Lớp Bẫy Honeypot Traps ứng dụng + 1 Lớp Bẫy CSDL
- Tăng cường bảo mật SQL Server: vô hiệu hóa xp_cmdshell, server trigger rollback, least privilege
- Bảng mồi CSDL tbl_canary_admin_credentials và audit trigger
- Microsoft Sysmon64 giám sát kernel, bộ luật Olaf Hartong (sysmon-modular) MITRE ATT&CK
- Quy cách nhật ký bẫy app_traps.log (NDJSON, thread-safe locking)
- Filebeat 8.15.3: khắc phục lỗi Error 1053, cấu hình 5 luồng inputs (kèm Sysmon), TLSv1.3 tới Logstash
- Kịch bản kiểm thử toàn diện simulate_traffic.ps1 (6 luồng bình thường, 6 kịch bản tấn công)
- Pipeline Collector 172.30.25.10 và Hive mới 172.18.8.28, phân luồng index trap-events-* và asp-support-*
- Kiểm tra Console https://172.18.8.28:64297, Kibana Discover, bảng sự cố và checklist bàn giao.
"""

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# --- BẢNG MÀU CHUYÊN NGHIỆP DOANH NGHIỆP ---
COLOR_PRIMARY = RGBColor(27, 54, 93)       # #1B365D - Navy Blue đậm
COLOR_SECONDARY = RGBColor(44, 94, 138)    # #2C5E8A - Xanh Slate
COLOR_HIGHLIGHT = RGBColor(192, 57, 43)    # #C0392B - Đỏ cảnh báo Trap
COLOR_TEXT_MAIN = RGBColor(44, 62, 80)     # #2C3E50 - Xám than đậm
COLOR_TEXT_MUTED = RGBColor(127, 140, 141) # #7F8C8D - Xám nhạt
HEX_PRIMARY = "1B365D"
HEX_SECONDARY = "2C5E8A"
HEX_ALERT = "C0392B"
HEX_BG_HEADER = "E7EEF5"
HEX_BG_LIGHT = "F5F7F9"
HEX_BG_CALLOUT = "F0F4F8"
HEX_BG_CODE = "F8F9FA"
HEX_BORDER = "D6DBDF"

def set_cell_background(cell, hex_color):
    """Thiết lập màu nền cho ô bảng."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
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
    if callout_type in ["ALERT", "TRAP"]:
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
    cell.width = Inches(7.1)
    set_cell_background(cell, HEX_BG_CALLOUT)
    set_cell_margins(cell, top=100, bottom=100, left=150, right=130)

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
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    run_title = p.add_run(f"[{title}]\n")
    run_title.bold = True
    run_title.font.name = "Arial"
    run_title.font.size = Pt(9.5)
    run_title.font.color.rgb = title_color

    run_text = p.add_run(text)
    run_text.font.name = "Arial"
    run_text.font.size = Pt(9)
    run_text.font.color.rgb = COLOR_TEXT_MAIN

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(3)

def add_code_block(doc, code_str, caption=None):
    """Tạo khối hiển thị mã nguồn hoặc lệnh cấu hình font Monospace."""
    if caption:
        cp = doc.add_paragraph()
        cp.paragraph_format.space_before = Pt(5)
        cp.paragraph_format.space_after = Pt(2)
        c_run = cp.add_run(f">> Cấu hình/Lệnh thực thi: {caption}")
        c_run.font.name = "Arial"
        c_run.font.size = Pt(8.5)
        c_run.font.bold = True
        c_run.font.color.rgb = COLOR_SECONDARY

    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    cell = table.cell(0, 0)
    cell.width = Inches(7.1)
    set_cell_background(cell, HEX_BG_CODE)
    set_cell_margins(cell, top=70, bottom=70, left=110, right=110)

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
    spacer.paragraph_format.space_after = Pt(3)

def add_styled_table(doc, headers, rows, col_widths=None):
    """Tạo bảng chuẩn chuyên nghiệp với header màu nhã và hàng so le."""
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color=HEX_BORDER, sz="4")

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], HEX_BG_HEADER)
        set_cell_margins(hdr_cells[i], top=90, bottom=90, left=110, right=110)
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        for r in p.runs:
            r.font.name = "Arial"
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = COLOR_PRIMARY

    # Data Rows
    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg_col = HEX_BG_LIGHT if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_col)
            set_cell_margins(row_cells[c_idx], top=60, bottom=60, left=90, right=90)
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            for r in p.runs:
                r.font.name = "Arial"
                r.font.size = Pt(9)
                r.font.color.rgb = COLOR_TEXT_MAIN

    if col_widths and len(col_widths) == len(headers):
        for row in table.rows:
            for c_idx, w in enumerate(col_widths):
                row.cells[c_idx].width = Inches(w)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(3)

def add_heading_1(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(13)
    h.paragraph_format.space_after = Pt(3)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(13.5)
    r.font.bold = True
    r.font.color.rgb = COLOR_PRIMARY
    return h

def add_heading_2(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(9)
    h.paragraph_format.space_after = Pt(2)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = COLOR_SECONDARY
    return h

def add_heading_3(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(6)
    h.paragraph_format.space_after = Pt(2)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = RGBColor(52, 73, 94)
    return h

def add_body(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.bold = True
        r_pre.font.name = "Arial"
        r_pre.font.size = Pt(9.5)
        r_pre.font.color.rgb = COLOR_TEXT_MAIN
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(9.5)
    r.font.color.rgb = COLOR_TEXT_MAIN
    return p

def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.bold = True
        r_pre.font.name = "Arial"
        r_pre.font.size = Pt(9.5)
        r_pre.font.color.rgb = COLOR_TEXT_MAIN
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(9.5)
    r.font.color.rgb = COLOR_TEXT_MAIN
    return p

def generate_handover_brief(output_path):
    doc = docx.Document()

    # Thiết lập kích thước trang và căn lề chuẩn
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    # Cấu hình Footer
    footer = section.footer
    f_p = footer.paragraphs[0]
    f_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    f_pPr = f_p._p.get_or_add_pPr()
    pStyle = OxmlElement('w:pStyle')
    pStyle.set(qn('w:val'), 'Footer')
    f_pPr.append(pStyle)
    
    f_run = f_p.add_run("QTSC  |  Trap ASP  |  Hive 172.18.8.28  |  ")
    f_run.font.name = "Arial"
    f_run.font.size = Pt(8)
    f_run.font.color.rgb = COLOR_TEXT_MUTED
    
    # Field simple PAGE
    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
    f_p._p.append(fld)

    # ==============================================================================
    # PHẦN ĐẦU TÀI LIỆU
    # ==============================================================================
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(2)
    r_title = p_title.add_run("Bàn giao triển khai Trap ASP")
    r_title.bold = True
    r_title.font.name = "Arial"
    r_title.font.size = Pt(22)
    r_title.font.color.rgb = COLOR_PRIMARY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(4)
    r_sub = p_sub.add_run("Windows IIS Filebeat Collector và Hive QTSC")
    r_sub.font.name = "Arial"
    r_sub.font.size = Pt(12)
    r_sub.font.color.rgb = COLOR_SECONDARY

    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_before = Pt(0)
    p_meta.paragraph_format.space_after = Pt(8)
    r_meta = p_meta.add_run("Brief kỹ thuật có cấu hình và quy trình thực hiện • Cập nhật 16 tháng 11 năm 2026")
    r_meta.font.name = "Arial"
    r_meta.font.size = Pt(9)
    r_meta.italic = True
    r_meta.font.color.rgb = COLOR_TEXT_MUTED

    add_body(doc, "Mục tiêu: Tài liệu bàn giao kỹ thuật dành cho nhân sự tiếp nhận quản trị, kiểm tra ứng dụng ASP.NET Core, hệ thống bẫy an ninh đa tầng (Application Honeypot Traps), tăng cường bảo mật SQL Server, giám sát tầng nhân Microsoft Sysmon, thu thập và chuẩn hóa 5 luồng nhật ký qua Filebeat đẩy về Logstash Collector (172.30.25.10:5044) và xác nhận cảnh báo trên giao diện Console/Kibana của Hive mới (172.18.8.28:64297). Luồng dữ liệu đã được kiểm chứng hoạt động ổn định và xuyên suốt bằng các yêu cầu kiểm thử thực tế từ máy ngoài mạng lab.")

    add_heading_2(doc, "Phạm vi và điều kiện đầu vào")
    add_body(doc, "Máy chủ Windows Server 2019 Datacenter đã cài đặt hoàn tất Internet Information Services (IIS 10), .NET 8 Hosting Bundle, Microsoft SQL Server SQLEXPRESS, Microsoft Sysmon (với bộ luật Olaf Hartong), Filebeat 8.15.3 và chứng chỉ bảo mật tpot.crt. Hệ thống mã nguồn và cấu hình gồm: bộ mã nguồn ứng dụng Vietnam Landmarks Map, script tự động triển khai deploy_to_iis.ps1, các script CSDL secure_sqlserver_setup.sql, setup_sql_canary_trap.sql và bộ công cụ kiểm thử simulate_traffic.ps1. Phía máy chủ Collector và Hive đã sẵn sàng tiếp nhận và chuẩn hóa dữ liệu thông qua pipeline trap_ingest.")

    add_heading_2(doc, "Kết quả đã xác nhận thực tế")
    add_bullet(doc, "Ứng dụng ASP.NET Core 8.0 được biên dịch tối ưu (Release net8.0) và chạy ổn định theo mô hình In-Process Hosting qua AspNetCoreModuleV2 trên IIS 10, phân quyền bảo mật chặt chẽ cho tài khoản IIS APPPOOL\\AspAppPool.", "Ứng dụng & IIS: ")
    add_bullet(doc, "Đã vô hiệu hóa hoàn toàn xp_cmdshell, thu hồi quyền PUBLIC, tạo tài khoản ứng dụng theo nguyên tắc đặc quyền tối thiểu (Least Privilege) và thiết lập Server DDL Trigger trg_Block_XpCmdShell_Tampering tự động ROLLBACK mọi hành vi can thiệp.", "Bảo mật SQL Server: ")
    add_bullet(doc, "Đã tạo bảng mồi tbl_canary_admin_credentials, Trigger an ninh trg_Canary_Admin_Credentials_Trap và bẫy trinh sát API SQL Recon tại tầng ứng dụng.", "Bẫy CSDL Canary: ")
    add_bullet(doc, "5 lớp bẫy ứng dụng hoạt động chính xác: Decoy URL Middleware (chặn 16 đường dẫn quét nhạy cảm), Cổng đăng nhập giả lập /admin/login, Tài khoản mồi Canary Accounts kèm cơ chế làm chậm Tarpit (1500ms), Bẫy trường ẩn form & query parameters, Bẫy liên kết ngầm CSS tàng hình /admin/system-backup.", "Hệ thống Traps Ứng dụng: ")
    add_bullet(doc, "Dịch vụ Sysmon64 chạy nền nạp bộ luật Olaf Hartong (sysmon-modular) giám sát toàn diện hành vi tạo tiến trình từ IIS Worker Process (w3wp.exe), kết nối mạng, tải DLL và tạo webshell.", "Microsoft Sysmon: ")
    add_bullet(doc, "Khắc phục triệt để lỗi Windows Service Error 1053; thu thập trọn vẹn 5 luồng log (Trap ASP, IIS Access, HTTP.sys, ASP stdout, Sysmon Windows Event Log); kết nối TLSv1.3 tới Collector 172.30.25.10:5044 thành công tuyệt đối.", "Filebeat 8.15.3: ")
    add_bullet(doc, "Marker kiểm thử từ máy quản trị ngoài (172.31.214.92) gửi tới http://172.18.8.25/.env trả về HTTP 403 Forbidden và lập tức hiển thị cảnh báo trên Hive Console (node trap-win-asp, loại ASPNET, action web_probe_intercepted, site LAB ASP).", "Xác nhận Đường truyền Ngoài: ")

    add_styled_table(doc,
        ["Thành phần Hệ thống", "Thông số và Giá trị Lab Thực tế"],
        [
            ["Máy chủ Trap Windows", "Windows Server 2019 Datacenter; IIS 10; ASP.NET Core 8.0 MVC / RESTful Web API; SQL Server 2022 SQLEXPRESS"],
            ["Địa chỉ Mạng Trap ASP", "Ethernet0: 172.30.25.5/24 (chuyên gửi log sang Collector); Ethernet1: 172.18.8.25/27 (quản trị RDP và đón lưu lượng web)"],
            ["Đại lý Thu thập Log", "Filebeat 8.15.3 (x64); Thư mục cài đặt: C:\\Program Files\\Filebeat; Dịch vụ Windows: filebeat (Automatic)"],
            ["Giám sát Nhân HĐH", "Microsoft Sysmon64 v14+; C:\\Program Files\\Sysmon; Bộ luật Olaf Hartong (sysmon-modular) schema 4.91; Service: Sysmon64"],
            ["Cơ sở Dữ liệu & Bẫy DB", "Database: VietnamLandmarksDb; Bảng mồi: dbo.tbl_canary_admin_credentials; Bảng audit: dbo.tbl_honeypot_security_logs"],
            ["Máy chủ Collector", "172.30.25.10:5044; Logstash Native tiếp nhận Beats qua kênh mã hóa TLSv1.3 với chứng chỉ tpot.crt"],
            ["Máy chủ Hive Mới", "Giao diện Web/SSH: 172.18.8.28; Collector chuyển tiếp log sang container Logstash Hive qua IP nội bộ 172.30.25.4:9800"],
            ["Giao diện Giám sát SOC", "Console: https://172.18.8.28:64297 (node trap-win-asp, site LAB ASP); Kibana Discover: https://172.18.8.28:64297/kibana/"]
        ], col_widths=[2.1, 5.0])

    # ==============================================================================
    # CHƯƠNG 1
    # ==============================================================================
    add_heading_1(doc, "1 Chuẩn bị Ứng dụng ASP.NET Core, Web Server IIS và Mạng Windows")
    
    add_heading_2(doc, "1.1 Khái quát Kiến trúc Ứng dụng Vietnam Landmarks Map")
    add_body(doc, "Ứng dụng Vietnam Landmarks Map được xây dựng trên nền tảng ASP.NET Core 8.0 (C# 12) theo kiến trúc Model-View-Controller (MVC) kết hợp RESTful Web API. Ứng dụng cung cấp bản đồ tương tác hiển thị danh lam thắng cảnh Việt Nam, tích hợp Leaflet.js và OpenStreetMap. Các thành phần mã nguồn trọng yếu gồm:")
    add_bullet(doc, "Khởi tạo WebApplication, đăng ký IHoneypotService dạng Singleton, thiết lập DbContext hỗ trợ cả SQL Server và SQLite, cấu hình IISServerOptions (tắt AutomaticAuthentication, nâng MaxRequestBodySize = 50MB), kích hoạt DbInitializer.Initialize để tự động tạo schema CSDL và chèn Honeypot Middleware vào đầu HTTP Request Pipeline.", "Program.cs: ")
    add_bullet(doc, "Chứa chuỗi kết nối Server=.\\SQLEXPRESS;Database=VietnamLandmarksDb;Trusted_Connection=True;TrustServerCertificate=True; và tham số chuyển đổi DatabaseProvider.", "appsettings.json: ")
    add_bullet(doc, "Cấu hình in-process hosting với AspNetCoreModuleV2, forward Windows Authentication và kích hoạt ghi log stdout ra thư mục .\\logs\\stdout.", "web.config: ")

    add_heading_2(doc, "1.2 Quy trình Triển khai Tự động lên IIS qua deploy_to_iis.ps1")
    add_body(doc, "Hệ thống cung cấp script PowerShell tự động hóa toàn bộ quy trình biên dịch, cấu hình IIS và phân quyền bảo mật thư mục. Quy trình triển khai thực tế gồm 6 bước liên hoàn:")
    add_bullet(doc, "Dừng Application Pool AspAppPool thông qua lệnh Stop-WebAppPool để giải phóng khóa tệp tin DLL của ứng dụng.", "Bước 1 - Dừng AppPool: ")
    add_bullet(doc, "Thực thi lệnh dotnet publish -c Release -o .\\publish để biên dịch mã nguồn .NET 8 thành các tệp nhị phân và tài nguyên tối ưu.", "Bước 2 - Biên dịch Release: ")
    add_bullet(doc, "Sao chép toàn bộ gói xuất bản từ .\\publish vào thư mục vật lý C:\\inetpub\\wwwroot\\asp_app.", "Bước 3 - Triển khai Thư mục: ")
    add_bullet(doc, "Áp dụng lệnh icacls gán quyền Read & Execute cho tài khoản nhận diện IIS APPPOOL\\AspAppPool và IUSR trên webroot; gán quyền Modify chuyên biệt cho thư mục C:\\inetpub\\wwwroot\\asp_app\\logs, C:\\Honeypot\\logs và C:\\inetpub\\wwwroot\\asp_app\\App_Data.", "Bước 4 - Phân quyền Bảo mật: ")
    add_bullet(doc, "Khởi động lại Application Pool bằng Start-WebAppPool và kiểm tra trạng thái hoạt động.", "Bước 5 - Khởi chạy Dịch vụ: ")
    add_bullet(doc, "Gửi HTTP GET request nội bộ kiểm tra trang chủ trả về HTTP Status Code 200 OK.", "Bước 6 - Hậu kiểm (Smoke Test): ")

    add_code_block(doc,
"""# Lệnh triển khai tự động ứng dụng lên IIS (chạy PowerShell Administrator tại thư mục dự án)
powershell -ExecutionPolicy Bypass -File .\\deploy_to_iis.ps1

# Lệnh kiểm tra thủ công trạng thái AppPool và Website trên IIS
Get-WebAppPoolState -Name "AspAppPool"
Get-Website -Name "VietnamLandmarks"
""", caption="Thực thi script triển khai tự động deploy_to_iis.ps1")

    add_heading_2(doc, "1.3 Cấu hình Mạng, Định tuyến và RDP của Trap ASP")
    add_body(doc, "Máy chủ Windows Trap ASP được trang bị 2 card mạng riêng biệt để tách biệt tuyệt đối giữa luồng gửi nhật ký an ninh và luồng quản trị/tiếp nhận lưu lượng:")
    add_bullet(doc, "Gán địa chỉ IP 172.30.25.5/24 (không đặt Default Gateway) kết nối trực tiếp vào VLAN mạng nội bộ của Collector (172.30.25.10) và Hive Logstash (172.30.25.4). Đảm bảo luồng log đẩy đi tốc độ cao và không bị gián đoạn.", "Ethernet0 (Log Shipping NIC): ")
    add_bullet(doc, "Gán địa chỉ IP 172.18.8.25/27 kết nối mạng dịch vụ. Card mạng này sử dụng Default Gateway 172.18.8.1 để phục vụ quản trị từ xa qua RDP và tiếp nhận các yêu cầu truy cập web thử nghiệm.", "Ethernet1 (Management & Public Web NIC): ")

    add_styled_table(doc,
        ["Giao diện Card Mạng", "Địa chỉ IPv4", "Subnet Mask", "Default Gateway", "Mục đích Sử dụng Thực tế"],
        [
            ["Ethernet0", "172.30.25.5", "255.255.255.0", "Để trống (No Gateway)", "Chuyên dụng đẩy log Beats tới Collector 172.30.25.10:5044"],
            ["Ethernet1", "172.18.8.25", "255.255.255.224", "172.18.8.1", "Quản trị RDP và tiếp nhận yêu cầu web thử nghiệm từ bên ngoài"]
        ], col_widths=[1.3, 1.2, 1.3, 1.3, 2.0])

    add_body(doc, "Để các máy trạm quản trị thuộc dải mạng 172.31.214.0/24 có thể kết nối RDP và gửi gói tin kiểm thử đến Trap ASP qua Ethernet1, cần cấu hình Persistent Static Route trên Windows:")
    add_code_block(doc,
"""# Thêm định tuyến tĩnh vĩnh viễn về dải mạng quản trị (chạy Command Prompt Administrator)
route -p add 172.31.214.0 mask 255.255.255.0 172.18.8.1

# Kiểm tra bảng định tuyến Windows
route print 172.31.214.*
""", caption="Cấu hình Static Route mạng quản trị")

    add_callout(doc, "Chỉ sử dụng địa chỉ 172.18.8.25 khi máy Hive cũ đã được gỡ bỏ hoặc ngắt kết nối NIC, tuyệt đối không đặt địa chỉ 172.18.8.28 vì đây là IP đang hoạt động của Hive mới. Remote Desktop (RDP port 3389) phải luôn kích hoạt cơ chế Network Level Authentication (NLA) và chỉ cho phép kết nối từ dải IP quản trị.", "LƯU Ý CẤU HÌNH MẠNG", "ALERT")

    # ==============================================================================
    # CHƯƠNG 2
    # ==============================================================================
    add_heading_1(doc, "2 Tăng cường Bảo mật CSDL SQL Server (Hardening & Canary Trap)")

    add_heading_2(doc, "2.1 Đánh giá Nguy cơ và Nguyên tắc Phân quyền Tối thiểu (Least Privilege)")
    add_body(doc, "Trong các cuộc tấn công web nhắm vào ứng dụng ASP.NET/IIS kết nối Microsoft SQL Server, thủ tục mở rộng xp_cmdshell là mục tiêu hàng đầu bị hacker khai thác qua lỗi SQL Injection (SQLi) để thực thi mã tùy ý ở cấp độ hệ điều hành. Kẻ tấn công thường sử dụng các payload stacked queries (ví dụ: '; EXEC sp_configure 'show advanced options', 1; RECONFIGURE; EXEC sp_configure 'xp_cmdshell', 1; RECONFIGURE; EXEC xp_cmdshell 'whoami';--).")
    add_body(doc, "Để triệt tiêu hoàn toàn bề mặt tấn công này, hệ thống áp dụng nguyên tắc phân quyền tối thiểu thông qua script secure_sqlserver_setup.sql:")
    add_bullet(doc, "Tài khoản kết nối của ứng dụng (asp_landmark_user hoặc IIS APPPOOL\\AspAppPool) chỉ được cấp các vai trò nội bộ bên trong CSDL VietnamLandmarksDb gồm: db_datareader (chỉ đọc), db_datawriter (chỉ ghi dữ liệu nghiệp vụ) và db_ddladmin (cho phép Entity Framework cập nhật schema bảng khi cần thiết).", "Đặc quyền CSDL vừa đủ: ")
    add_bullet(doc, "Tài khoản ứng dụng bị loại bỏ hoàn toàn khỏi tất cả các vai trò cấp máy chủ nguy hiểm: sysadmin, serveradmin, setupadmin, securityadmin và tuyệt đối không được cấp quyền ALTER SETTINGS. Do đó, kể cả khi ứng dụng có lỗ hổng SQLi, câu lệnh RECONFIGURE của kẻ tấn công sẽ bị SQL Server từ chối ngay lập tức do thiếu đặc quyền.", "Triệt tiêu vai trò Server Role: ")

    add_heading_2(doc, "2.2 Vô hiệu hóa Triệt để và Khóa Chặn xp_cmdshell")
    add_body(doc, "Hệ thống thực hiện vô hiệu hóa 2 tầng đối với xp_cmdshell:")
    add_bullet(doc, "Tắt tính năng trong cấu hình máy chủ thông qua thủ tục sp_configure.", "Tầng cấu hình: ")
    add_bullet(doc, "Thu hồi quyền thực thi đối với vai trò PUBLIC thông qua lệnh DENY EXECUTE ON sys.xp_cmdshell TO PUBLIC;, ngăn chặn mọi tài khoản thông thường gọi thủ tục này.", "Tầng quyền đối tượng: ")

    add_code_block(doc,
"""USE master;
GO
-- 1. Bật hiển thị tùy chọn nâng cao và tắt hoàn toàn xp_cmdshell
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE WITH OVERRIDE;
EXEC sp_configure 'xp_cmdshell', 0;
RECONFIGURE WITH OVERRIDE;
EXEC sp_configure 'show advanced options', 0;
RECONFIGURE WITH OVERRIDE;
GO

-- 2. Chặn quyền thực thi triệt để đối với vai trò PUBLIC
IF OBJECT_ID('sys.xp_cmdshell') IS NOT NULL
BEGIN
    DENY EXECUTE ON sys.xp_cmdshell TO PUBLIC;
    PRINT '-> Đã DENY EXECUTE sys.xp_cmdshell cho PUBLIC thành công.';
END
GO
""", caption="Trích đoạn secure_sqlserver_setup.sql - Khóa chặn xp_cmdshell")

    add_heading_2(doc, "2.3 Thiết lập DDL Server Trigger Chống Can thiệp Cấu hình Máy chủ")
    add_body(doc, "Để phòng chống tình huống kẻ tấn công bằng cách nào đó chiếm được phiên làm việc đặc quyền cao hoặc quản trị viên vô tình kích hoạt lại tính năng nguy hiểm, một DDL Server Trigger cấp toàn hệ thống đã được triển khai:")
    add_bullet(doc, "Trigger trg_Block_XpCmdShell_Tampering lắng nghe sự kiện ALTER_INSTANCE trên toàn bộ máy chủ SQL Server.", "Phạm vi giám sát: ")
    add_bullet(doc, "Khi phát hiện câu lệnh T-SQL chứa đồng thời các chuỗi từ khóa 'xp_cmdshell' và 'reconfigure', trigger sẽ tự động ROLLBACK giao dịch và phát tín hiệu lỗi an ninh mức 16.", "Cơ chế ngăn chặn chủ động: ")

    add_code_block(doc,
"""USE master;
GO
IF EXISTS (SELECT * FROM sys.server_triggers WHERE name = 'trg_Block_XpCmdShell_Tampering')
    DROP TRIGGER trg_Block_XpCmdShell_Tampering ON ALL SERVER;
GO

CREATE TRIGGER trg_Block_XpCmdShell_Tampering
ON ALL SERVER
FOR ALTER_INSTANCE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @EventData XML = EVENTDATA();
    DECLARE @CommandText NVARCHAR(MAX) = @EventData.value('(/EVENT_INSTANCE/TSQLCommand/CommandText)[1]', 'NVARCHAR(MAX)');

    IF LOWER(@CommandText) LIKE '%xp_cmdshell%' AND LOWER(@CommandText) LIKE '%reconfigure%'
    BEGIN
        RAISERROR(N'BẢO MẬT HỆ THỐNG: Hành vi kích hoạt hoặc can thiệp xp_cmdshell bị nghiêm cấm bởi chính sách an toàn thông tin!', 16, 1);
        ROLLBACK;
    END
END;
GO
""", caption="DDL Server Trigger chống bật lại xp_cmdshell")

    add_heading_2(doc, "2.4 Thiết lập Bảng mồi CSDL (Canary Table) và Trigger An ninh")
    add_body(doc, "Thông qua script setup_sql_canary_trap.sql, một bảng mồi bảo mật đặc biệt đã được khởi tạo trong CSDL VietnamLandmarksDb:")
    add_bullet(doc, "Bảng dbo.tbl_canary_admin_credentials chứa các cột dữ liệu nhạy cảm giả lập (Username, PasswordHash, Email, ApiKey, Role, CanaryToken) với các tài khoản mồi hấp dẫn như superadmin, backup_sysadmin.", "Bảng dữ liệu mồi: ")
    add_bullet(doc, "Bảng dbo.tbl_honeypot_security_logs ghi nhận chi tiết EventType, TargetTable, ExecutedBy, HostName, ProgramName, AlertLevel và Details.", "Bảng nhật ký kiểm toán: ")
    add_bullet(doc, "DML Trigger dbo.trg_Canary_Admin_Credentials_Trap bắt giữ mọi thao tác AFTER INSERT, UPDATE, DELETE trên bảng mồi và lập tức ghi bản ghi cảnh báo CRITICAL_ALERT vào bảng audit.", "Trigger an ninh tức thời: ")

    add_heading_2(doc, "2.5 Bẫy Trinh sát API SQL Recon tại Tầng Ứng dụng")
    add_body(doc, "Ngoài tầng CSDL, tại Controller xử lý tìm kiếm của ứng dụng (Controllers/Api/LandmarksController.cs), một bộ lọc trinh sát đã được tích hợp:")
    add_bullet(doc, "Ứng dụng phân tích chuỗi tìm kiếm đầu vào của người dùng. Nếu phát hiện chứa các từ khóa thăm dò như tbl_canary, union select, xp_cmdshell, sys.tables -> Hệ thống lập tức ghi nhận cảnh báo Honeypot mức CRITICAL với hành vi sql_recon_canary_triggered.", "Nhận diện từ khóa trinh sát: ")
    add_bullet(doc, "Kẻ tấn công không nhận được bất kỳ dữ liệu thực nào nhưng hành vi đã bị ghi nhận và đẩy về SIEM tức thì.", "Phản hồi vô hại: ")

    # ==============================================================================
    # CHƯƠNG 3
    # ==============================================================================
    add_heading_1(doc, "3 Chi tiết Thiết kế & Triển khai Các Lớp Bẫy Honeypot Traps")

    add_heading_2(doc, "3.1 Tổng quan Mô hình Phòng thủ Chiều sâu 5 Tầng Bẫy Ứng dụng")
    add_body(doc, "Ứng dụng đã hiện thực hóa 5 tầng bẫy chuyên sâu được cài cắm tinh vi trong toàn bộ vòng đời xử lý yêu cầu HTTP của ASP.NET Core:")

    add_styled_table(doc,
        ["Tầng Bẫy Honeypot", "Thành phần Mã nguồn", "Đặc điểm Nhận diện & Kỹ thuật Xử lý", "Mức Cảnh báo"],
        [
            ["Lớp 1: Decoy URL & Sensitive Files", "Middleware/HoneypotMiddleware.cs", "Chặn bắt 16 đường dẫn quét nhạy cảm (/.env, /.git, /wp-admin, /shell.aspx...); trả về HTTP 403 Forbidden", "CRITICAL"],
            ["Lớp 2: Decoy Admin Portal", "Controllers/DecoyController.cs", "Giao diện đăng nhập CMS giả lập (/admin, /admin/login); theo dõi hành vi dò cổng quản trị", "HIGH"],
            ["Lớp 3: Canary Accounts & Tarpit", "Controllers/DecoyController.cs", "Bắt vét cạn danh sách tài khoản mồi; áp dụng Tarpit delay 1500ms làm chậm botnet", "CRITICAL"],
            ["Lớp 4: Honeypot Parameters", "Controllers/Api/LandmarksController.cs", "Form hidden fields (is_admin_override) & query parameters (debug_mode, cmd); trả về HTTP 400 Bad Request", "CRITICAL / HIGH"],
            ["Lớp 5: Invisible Crawler Trap", "Views/Shared/_Layout.cshtml", "Thẻ liên kết CSS tàng hình /admin/system-backup; chỉ botnet quét DOM ngầm mới chạm vào", "CRITICAL"]
        ], col_widths=[1.5, 1.8, 2.8, 1.0])

    add_heading_2(doc, "3.2 Lớp Bẫy 1: Decoy URL & Sensitive File Middleware")
    add_body(doc, "Lớp bẫy được triển khai ngay tại tầng Middleware đầu tiên của ASP.NET Core (HoneypotMiddleware.cs). Khi một request gửi đến có đường dẫn chứa một trong các mẫu nhạy cảm sau:")
    add_bullet(doc, "/.env, /.git, /wp-login.php, /wp-admin, /phpmyadmin, /administrator, /actuator, /console, /shell.aspx, /config.json, /web.config.bak, /dump.sql, /backup.zip, /.aws, /api/debug, /server-status.", "Danh sách 16 mẫu URL bẫy: ")
    add_body(doc, "Hành vi xử lý: Middleware trích xuất toàn bộ HTTP Headers, IP nguồn, User-Agent, phương thức HTTP; ghi nhật ký vào C:\\Honeypot\\logs\\app_traps.log với action: web_probe_intercepted, alert_level: CRITICAL; sau đó ngắt pipeline trả về HTTP 403 Forbidden kèm body JSON {\"error\":\"Forbidden: Access denied.\"} mà không chuyển tiếp vào Controller nghiệp vụ.")

    add_heading_2(doc, "3.3 Lớp Bẫy 2: Decoy Endpoints & Cổng Đăng nhập Quản trị Giả lập")
    add_body(doc, "Được điều khiển bởi DecoyController.cs phục vụ các endpoint /admin và /admin/login:")
    add_bullet(doc, "Trả về giao diện đăng nhập quản trị chân thực 'Vietnam Landmarks Internal Portal' (Views/Decoy/AdminLogin.cshtml) với đầy đủ form đăng nhập, logo và thông điệp bảo mật.", "Giao diện mồi (Decoy UI): ")
    add_bullet(doc, "Mỗi lượt truy cập GET vào cổng này đều được ghi nhận sự kiện cảnh báo mức HIGH với action: admin_portal_probe.", "Cảnh báo trinh sát: ")

    add_heading_2(doc, "3.4 Lớp Bẫy 3: Canary Accounts & Kỹ thuật Tarpit Chống Brute-force")
    add_body(doc, "Hệ thống duy trì danh sách các tài khoản quản trị mồi đặc biệt bên trong DecoyController.cs:")
    add_bullet(doc, "superadmin@vietnamlandmarks.vn, superadmin, admin, sysadmin, backup_root, backup_operator, canary_admin.", "Danh sách Canary Accounts: ")
    add_body(doc, "Cơ chế kích hoạt & Tarpit: Khi kẻ tấn công gửi request POST đăng nhập, nếu tên đăng nhập khớp với danh sách trên, sự kiện canary_account_bruteforce_detected mức CRITICAL sẽ được ghi lại kèm mật khẩu xem trước (2 ký tự đầu). Đồng thời, ứng dụng áp dụng kỹ thuật Tarpit thông qua lệnh await Task.Delay(1500) nhằm chủ động kéo dài thời gian phản hồi, làm giảm hiệu suất các công cụ brute-force tự động hàng chục lần.")

    add_heading_2(doc, "3.5 Lớp Bẫy 4: Honeypot Form Hidden Fields & Query Parameters")
    add_bullet(doc, "Trong form thêm danh lam mới (Views/Home/Index.cshtml), hệ thống chèn các trường nhập liệu ẩn bằng CSS (style=\"position:absolute; left:-9999px;\" tabindex=\"-1\"): is_admin_override và sql_debug_query. Người dùng bình thường không nhìn thấy các trường này nên sẽ để trống. Nếu công cụ tự động điền form (form scraper/bot) gửi kèm giá trị trong các trường này, Controller lập tức từ chối với HTTP 400 Bad Request và ghi log form_honeypot_parameter_tampering mức CRITICAL.", "Form Hidden Fields: ")
    add_bullet(doc, "Tự động phát hiện các tham số URL đáng ngờ trên các endpoint API: ?debug_mode=, ?admin_override=, ?sql_test=, ?cmd=, ?exec= và ghi cảnh báo honeypot_query_param_detected mức HIGH.", "Honeypot Query Parameters: ")

    add_heading_2(doc, "3.6 Lớp Bẫy 5: Invisible Crawler Trap - Thẻ Liên kết CSS Tàng hình")
    add_body(doc, "Tại chân trang web của layout chung (Views/Shared/_Layout.cshtml), một liên kết ngầm được chèn với định dạng CSS ẩn hoàn toàn:")
    add_code_block(doc,
"""<!-- Thẻ liên kết bẫy Crawler tàng hình chèn tại chân trang web -->
<a href="/admin/system-backup" style="display:none !important;" rel="nofollow">
    System Backup Archive (Internal Only)
</a>
""", caption="Mã nguồn HTML liên kết bẫy crawler trong _Layout.cshtml")
    add_body(doc, "Người dùng duyệt web thông thường sẽ không thể nhìn thấy hoặc bấm vào liên kết này. Chỉ có các công cụ thu thập dữ liệu web độc hại, crawler hoặc botnet quét toàn bộ thẻ HTML DOM mới kích hoạt đường dẫn /admin/system-backup. Khi đó, DecoyController lập tức ghi nhận cảnh báo web_crawler_trap_triggered với độ ưu tiên CRITICAL.")

    # ==============================================================================
    # CHƯƠNG 4
    # ==============================================================================
    add_heading_1(doc, "4 Giám sát Hệ thống Tầng Kernel với Microsoft Sysmon")

    add_heading_2(doc, "4.1 Vai trò Giám sát Nhân Kernel của Sysmon")
    add_body(doc, "Trong khi các bản ghi web IIS và Honeypot Middleware chỉ ghi nhận được các yêu cầu ở tầng ứng dụng HTTP, một kẻ tấn công tinh vi khi khai thác thành công (ví dụ tải lên webshell hoặc khai thác zero-day) sẽ chuyển sang thực thi mã trực tiếp trên hệ điều hành. Microsoft Sysmon (System Monitor) là driver tầng kernel của Microsoft Sysinternals, hoạt động bền bỉ để ghi lại các dấu hiệu xâm nhập sâu mà không thể bị che giấu:")
    add_bullet(doc, "Cung cấp khả năng hiển thị toàn diện các tiến trình con sinh ra từ IIS Worker Process (w3wp.exe).", "Tầm nhìn sâu: ")
    add_bullet(doc, "Tính toán băm mật mã học (SHA256, MD5) của mọi tệp thực thi ngay khi được tải hoặc chạy.", "Nhận diện mã độc: ")
    add_bullet(doc, "Ánh xạ trực tiếp hành vi hệ thống với ma trận chiến thuật MITRE ATT&CK.", "Chuẩn hóa điều tra: ")

    add_heading_2(doc, "4.2 Cài đặt Dịch vụ Sysmon64 và Nạp Bộ luật Olaf Hartong")
    add_body(doc, "Trên máy chủ Windows Trap ASP, dịch vụ Sysmon64 đã được cài đặt và vận hành ổn định tại đường dẫn C:\\Program Files\\Sysmon\\Sysmon64.exe. Cấu hình bảo mật sử dụng bộ luật mã nguồn mở hàng đầu thế giới sysmon-modular của Olaf Hartong (tệp sysmonconfig.xml, kích thước 360KB, hỗ trợ Sysmon Schema 4.91).")

    add_code_block(doc,
"""# Lệnh cài đặt dịch vụ Sysmon với bộ cấu hình sysmonconfig.xml
cd "C:\\Program Files\\Sysmon"
.\\Sysmon64.exe -i .\\sysmonconfig.xml

# Kiểm tra trạng thái dịch vụ Sysmon64 đang chạy
Get-Service Sysmon64

# Cập nhật cấu hình bộ luật mới khi có thay đổi
.\\Sysmon64.exe -c .\\sysmonconfig.xml
""", caption="Lệnh quản trị và nạp cấu hình Sysmon64")

    add_heading_2(doc, "4.3 Các Sự kiện An ninh Kernel Then chốt")
    add_bullet(doc, "Ghi nhận mọi tiến trình mới được khởi tạo kèm dòng lệnh thực thi (CommandLine), thư mục làm việc, mã băm và tiến trình cha (ParentProcessName). Đặc biệt phát hiện trường hợp w3wp.exe sinh ra cmd.exe, powershell.exe, whoami.exe, net.exe.", "Event ID 1 (Process Creation): ")
    add_bullet(doc, "Ghi nhận kết nối mạng TCP/UDP ra bên ngoài, giúp phát hiện hành vi kết nối Command & Control (C2) hoặc tải thêm công cụ tấn công.", "Event ID 3 (Network Connection): ")
    add_bullet(doc, "Giám sát nạp DLL vào tiến trình, phát hiện kỹ thuật DLL Hijacking hoặc DLL Injection vào IIS.", "Event ID 7 (Image Loaded): ")
    add_bullet(doc, "Giám sát việc tạo tệp tin trong thư mục webroot (C:\\inetpub\\wwwroot\\asp_app\\...), phát hiện tức thì việc đưa webshell (.aspx, .ashx) lên máy chủ.", "Event ID 11 (File Create): ")
    add_bullet(doc, "Giám sát can thiệp Registry, phát hiện kỹ thuật duy trì quyền truy cập (Persistence) vào Run Keys.", "Event ID 12/13 (Registry Event): ")

    # ==============================================================================
    # CHƯƠNG 5
    # ==============================================================================
    add_heading_1(doc, "5 Nguồn Log và Quy ước Nhận diện Dữ liệu")

    add_heading_2(doc, "5.1 Phân loại 5 Luồng Log trên Máy chủ Windows")
    add_body(doc, "Hệ thống trên máy chủ Windows được cấu hình để thu thập đồng thời 5 luồng dữ liệu độc lập, đáp ứng đầy đủ yêu cầu giám sát từ tầng ứng dụng đến tầng nhân:")

    add_styled_table(doc,
        ["Nguồn Dữ liệu", "Đường dẫn Tệp / Kênh Nhật ký", "Dataset Beats", "Cơ chế Xử lý & Điểm đến"],
        [
            ["Cảnh báo ASP Traps", "C:\\Honeypot\\logs\\app_traps.log", "aspnet.trap", "Filestream + ndjson parser; chuyển vào trap-events-* và hiển thị trên Hive Console"],
            ["IIS W3C Access Logs", "C:\\inetpub\\logs\\LogFiles\\W3SVC*\\*.log", "iis.access", "Filestream (loại bỏ dòng comment #); phân luồng vào asp-support-* trên Elasticsearch"],
            ["HTTP.sys Kernel Errors", "C:\\Windows\\System32\\LogFiles\\HTTPERR\\*.log", "iis.httperr", "Filestream bắt lỗi HTTP mức kernel; phân luồng vào asp-support-*"],
            ["ASP.NET Core Stdout", "C:\\inetpub\\wwwroot\\asp_app\\logs\\*.log", "aspnet.stdout", "Filestream bắt lỗi runtime và thông điệp khởi động; phân luồng vào asp-support-*"],
            ["Microsoft Sysmon Logs", "Kênh: Microsoft-Windows-Sysmon/Operational", "windows.sysmon", "Winlog input; thu thập sự kiện kernel, phân luồng vào trap-events-* phục vụ SOC"]
        ], col_widths=[1.5, 2.3, 1.2, 2.1])

    add_heading_2(doc, "5.2 Quy cách và Cấu trúc Tệp Nhật ký Bẫy C:\\Honeypot\\logs\\app_traps.log")
    add_body(doc, "Toàn bộ sự kiện bẫy được ghi nhận dưới định dạng chuẩn JSON Lines (NDJSON). Mỗi dòng là một đối tượng JSON độc lập, không ngắt dòng nội dung, giúp Filebeat phân tích cú pháp tức thì. Cơ chế ghi log trong HoneypotService.cs và HoneypotMiddleware.cs sử dụng cấu trúc lock (FileLock) thread-safe nhằm loại bỏ hoàn toàn hiện tượng xung đột I/O (file locking) khi máy chủ tiếp nhận hàng ngàn request cùng lúc:")

    add_code_block(doc,
"""{
  "@timestamp": "2026-11-16T00:01:09.184Z",
  "log_type": "honeypot",
  "trap_category": "web_decoy",
  "alert_level": "CRITICAL",
  "action": "web_probe_intercepted",
  "attacker_ip": "172.31.214.92",
  "request_method": "GET",
  "requested_url": "/.env?lab_marker=ASP_REMOTE_CHECK_20261116_000109",
  "user_agent": "ASP_REMOTE_CHECK_20261116_000109",
  "host": "WIN-L4JNGE96G9F",
  "headers": {
    "Host": "172.18.8.25",
    "User-Agent": "ASP_REMOTE_CHECK_20261116_000109",
    "Accept": "*/*"
  },
  "details": {
    "reason": "Direct sensitive file scan blocked by Honeypot Middleware"
  }
}
""", caption="Cấu trúc bản ghi NDJSON tại C:\\Honeypot\\logs\\app_traps.log")

    add_heading_2(doc, "5.3 Dạng Bản ghi Cảnh báo sau khi Chuẩn hóa tại Hive Console")
    add_body(doc, "Khi bản ghi bẫy trên được Filebeat vận chuyển qua Collector về Hive, pipeline Logstash trap_ingest sẽ tự động bao gói thành cấu trúc envelope chuẩn của T-Pot Hive:")

    add_code_block(doc,
"""{
  "event": {
    "dataset": "aspnet.trap",
    "kind": "alert"
  },
  "trap": {
    "host": "trap-win-asp",
    "id": "win-aspnet-trap"
  },
  "t-pot_hostname": "trap-win-asp",
  "t-pot_ip_ext": "172.30.25.5",
  "qtsc_site": "LAB ASP",
  "type": "ASPNET",
  "src_ip": "172.31.214.92",
  "eventid": "web_probe_intercepted",
  "message": "CRITICAL | web_probe_intercepted | /.env?lab_marker=ASP_REMOTE_CHECK_20261116_000109",
  "honeypot": {
    "timestamp": "2026-11-16T00:01:09.184Z",
    "action": "web_probe_intercepted",
    "alert_level": "CRITICAL",
    "attacker_ip": "172.31.214.92",
    "request_method": "GET",
    "requested_url": "/.env?lab_marker=ASP_REMOTE_CHECK_20261116_000109"
  }
}
""", caption="Dạng bản ghi sau khi chuẩn hóa bởi pipeline trap_ingest trên Hive")

    # ==============================================================================
    # CHƯƠNG 6
    # ==============================================================================
    add_heading_1(doc, "6 Cấu hình và Tối ưu hóa Filebeat trên Windows")

    add_heading_2(doc, "6.1 Khắc phục Triệt để Lỗi Windows Service Error 1053")
    add_body(doc, "Lỗi Error 1053 (The service did not respond to the start or control request in a timely fashion) xảy ra khi Filebeat service đăng ký trong Service Control Manager bị sai lệch đường dẫn thực thi hoặc không nhận diện đúng môi trường dịch vụ của Windows.")
    add_body(doc, "Để xử lý triệt để, dịch vụ cần được cài đặt bằng PowerShell script chính thức install-service-filebeat.ps1 đi kèm bộ cài đặt, với các tham số môi trường chỉ định rõ đường dẫn cấu hình, dữ liệu và logs:")

    add_code_block(doc,
"""# Khắc phục và cài đặt dịch vụ Filebeat chuẩn xác (chạy PowerShell Administrator)
cd "C:\\Program Files\\Filebeat"

# 1. Gỡ bỏ dịch vụ lỗi nếu có
.\\filebeat.exe -e --environment windows_service uninstall

# 2. Đăng ký dịch vụ mới với đầy đủ tham số môi trường
.\\install-service-filebeat.ps1

# 3. Kiểm tra đường dẫn PathName của dịch vụ trong WMI/CIM
Get-CimInstance Win32_Service -Filter "Name='filebeat'" | Format-List Name, State, PathName
# Kết quả chuẩn:
# "C:\\Program Files\\Filebeat\\filebeat.exe" --environment windows_service -c "C:\\Program Files\\Filebeat\\filebeat.yml" --path.home "C:\\Program Files\\Filebeat" --path.data "C:\\ProgramData\\filebeat" --path.logs "C:\\ProgramData\\filebeat\\logs"
""", caption="Quy trình sửa lỗi Error 1053 và cài đặt dịch vụ Filebeat")

    add_heading_2(doc, "6.2 Toàn văn Cấu hình 5 Luồng Log Inputs trong filebeat.yml")
    add_body(doc, "Tệp cấu hình chính C:\\Program Files\\Filebeat\\filebeat.yml được tối ưu hóa toàn diện để thu thập đầy đủ 5 luồng log và tích hợp chặt chẽ với Hive:")

    add_code_block(doc,
"""# ==============================================================================
# FILEBEAT CONFIGURATION FOR IIS, APPLICATION HONEYPOT TRAPS & SYSMON
# Target Logstash: 172.30.25.10:5044
# ==============================================================================

filebeat.inputs:
  # 1. LOG TRAP: Bẫy Honeypot, Decoy Endpoints, Canary Accounts & SQL Recon
  - type: filestream
    id: honeypot-traps-log
    enabled: true
    paths:
      - C:\\Honeypot\\logs\\*.log
    parsers:
      - ndjson:
          target: honeypot
          add_error_key: true
    fields_under_root: true
    fields:
      log_source: "honeypot_trap"
      log_category: "security_alert"
      app_name: "vietnam_landmarks_map"
      environment: "production"
      event:
        dataset: aspnet.trap
        kind: alert
      trap:
        id: win-aspnet-trap

  # 2. LOG IIS ACCESS: Toàn bộ W3C Web Access Logs của IIS Web Server
  - type: filestream
    id: iis-w3c-access-log
    enabled: true
    paths:
      - C:\\inetpub\\logs\\LogFiles\\W3SVC*\\*.log
    exclude_lines: ['^#']
    fields_under_root: true
    fields:
      log_source: "iis_access"
      log_category: "information"
      app_name: "vietnam_landmarks_map"
      environment: "production"
      event:
        dataset: iis.access
        kind: event
      trap:
        id: win-iis-access

  # 3. LOG IIS HTTP ERROR: Lỗi HTTP mức kernel (HTTP.sys)
  - type: filestream
    id: iis-httperr-log
    enabled: true
    paths:
      - C:\\Windows\\System32\\LogFiles\\HTTPERR\\*.log
    exclude_lines: ['^#']
    fields_under_root: true
    fields:
      log_source: "iis_httperr"
      log_category: "information"
      app_name: "vietnam_landmarks_map"
      environment: "production"
      event:
        dataset: iis.httperr
        kind: event
      trap:
        id: win-iis-httperr

  # 4. LOG ASP.NET CORE: Log stdout và lỗi hệ thống ứng dụng
  - type: filestream
    id: aspnet-stdout-log
    enabled: true
    paths:
      - C:\\inetpub\\wwwroot\\asp_app\\logs\\*.log
    fields_under_root: true
    fields:
      log_source: "aspnet_stdout"
      log_category: "information"
      app_name: "vietnam_landmarks_map"
      environment: "production"
      event:
        dataset: aspnet.stdout
        kind: event
      trap:
        id: win-aspnet-stdout

  # 5. LOG SYSMON: Giám sát Kernel, Tiến trình, Mạng, Registry, File
  - type: winlog
    id: winlog-sysmon-security
    enabled: true
    name: "Microsoft-Windows-Sysmon/Operational"
    fields_under_root: true
    fields:
      log_source: "sysmon"
      log_category: "security_audit"
      app_name: "windows_host_security"
      environment: "production"
      event:
        dataset: windows.sysmon
        kind: alert
      trap:
        id: win-sysmon-kernel

# ================================== Processors =================================
processors:
  - add_host_metadata:
      when.not.has_fields: ['host.name']
  - add_cloud_metadata: ~
  - add_fields:
      target: trap
      fields:
        host: trap-win-asp

# ================================== Outputs ===================================
output.logstash:
  hosts: ["172.30.25.10:5044"]
  worker: 2
  bulk_max_size: 2048
  ssl:
    enabled: true
    certificate_authorities: ["C:/Program Files/Filebeat/certs/tpot.crt"]
    verification_mode: "full"

# ================================== Logging ===================================
logging.level: info
logging.to_files: true
logging.files:
  path: C:\\ProgramData\\filebeat\\logs
  name: filebeat
  keepfiles: 7
  permissions: 0600
""", caption="Cấu hình hoàn chỉnh filebeat.yml trên Windows")

    add_heading_2(doc, "6.3 Quy trình Kiểm tra Cú pháp và Vận hành Filebeat")
    add_body(doc, "Mỗi khi thực hiện thay đổi cấu hình filebeat.yml, bắt buộc phải thực thi quy trình kiểm tra 2 bước trước khi khởi động lại dịch vụ:")
    add_code_block(doc,
"""cd "C:\\Program Files\\Filebeat"

# Bước 1: Kiểm tra cú pháp YAML
.\\filebeat.exe test config -c .\\filebeat.yml
# Yêu cầu: Config OK

# Bước 2: Kiểm tra kết nối mạng và bắt tay TLS tới Collector
.\\filebeat.exe test output -c .\\filebeat.yml
# Yêu cầu: Talk to server: OK

# Bước 3: Khởi động lại dịch vụ Filebeat
Restart-Service filebeat
Get-Service filebeat

# Bước 4: Kiểm tra log runtime mới nhất của Filebeat
$latestLog = (Get-ChildItem "C:\\ProgramData\\filebeat\\logs\\filebeat-*.ndjson" | 
    Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
Get-Content -LiteralPath $latestLog -Tail 30
""", caption="Lệnh kiểm tra và vận hành Filebeat")

    # ==============================================================================
    # CHƯƠNG 7
    # ==============================================================================
    add_heading_1(doc, "7 Collector Chuyển tiếp tới Hive Mới")

    add_heading_2(doc, "7.1 Trạng thái Collector 172.30.25.10")
    add_body(doc, "Máy chủ Collector hoạt động tại địa chỉ 172.30.25.10, chạy Logstash native tiếp nhận các kết nối Beats qua cổng 5044. Trên Collector, pipeline trap-collector tiếp nhận nguyên vẹn cấu trúc envelope từ Windows 172.30.25.5 và chuyển tiếp an toàn sang Hive mới:")
    add_code_block(doc,
"""# Kiểm tra cổng 5044 và phiên kết nối từ máy Windows Trap ASP (chạy trên Collector)
sudo ss -lntp '( sport = :5044 )'
sudo ss -ntp state established '( sport = :5044 )'
# Cần thấy phiên kết nối ESTAB từ địa chỉ 172.30.25.5:xxxx
""", caption="Kiểm tra kết nối trên Collector")

    add_heading_2(doc, "7.2 Cấu hình Output Chuyển tiếp sang Hive 172.30.25.4:9800")
    add_body(doc, "Tệp cấu hình /etc/logstash/conf.d/trap-collector.conf trên Collector sử dụng plugin logstash output chuyển tiếp dữ liệu đến cổng 9800 của Hive mới qua TLS:")
    add_code_block(doc,
"""output {
  logstash {
    id => "forward_to_hive"
    hosts => ["172.30.25.4:9800"]
    ssl_enabled => true
    ssl_certificate_authorities => ["/etc/logstash/certs/tpot-lab-ca.crt"]
    ssl_verification_mode => "full"
    username => "trap-collector"
    password => "${trap_ingest_password}"
  }
}
""", caption="Cấu hình output chuyển tiếp trên Collector")

    add_heading_2(doc, "7.3 Xác minh TLS Collector tới Hive")
    add_code_block(doc,
"""# Kiểm tra bắt tay TLS giữa Collector và Hive mới qua OpenSSL (chạy trên Collector)
timeout 10 openssl s_client -connect 172.30.25.4:9800 \
  -CAfile /etc/logstash/certs/tpot-lab-ca.crt \
  -verify_ip 172.30.25.4 -verify_return_error -brief </dev/null
# Yêu cầu: Verification OK và exit code bằng 0
""", caption="Xác minh bắt tay TLS tới Hive")

    # ==============================================================================
    # CHƯƠNG 8
    # ==============================================================================
    add_heading_1(doc, "8 Chuẩn hóa Cảnh báo và Phân luồng Index trên Hive")

    add_heading_2(doc, "8.1 Chuẩn hóa Dữ liệu Cảnh báo ASP trong trap_ingest.conf")
    add_body(doc, "Trên máy chủ Hive mới (172.18.8.28), tệp cấu hình /home/soc/tpotce/custom/trap-ingest/trap_ingest.conf tiếp nhận luồng dữ liệu tại cổng 9800 và áp dụng khối chuẩn hóa nhận diện danh tính ASP:")
    add_code_block(doc,
"""# QTSC ASP identity v1
filter {
  if [trap][host] == "trap-win-asp" and [event][dataset] == "aspnet.trap" {
    mutate {
      replace => {
        "t-pot_hostname" => "trap-win-asp"
        "t-pot_ip_ext"   => "172.30.25.5"
        "qtsc_site"       => "LAB ASP"
        "type"            => "ASPNET"
        "protocol"        => "http"
        "[event][kind]"   => "alert"
      }
    }
    if [honeypot][attacker_ip] {
      mutate { copy => { "[honeypot][attacker_ip]" => "src_ip" } }
    }
    if [honeypot][action] {
      mutate { copy => { "[honeypot][action]" => "eventid" } }
    } else {
      mutate { replace => { "eventid" => "aspnet.trap" } }
    }
    if [honeypot][request_method] {
      mutate { copy => { "[honeypot][request_method]" => "[http][request][method]" } }
    }
    mutate {
      replace => {
        "message" => "%{[honeypot][alert_level]} | %{[honeypot][action]} | %{[honeypot][requested_url]}"
      }
    }
  }
}
""", caption="Filter chuẩn hóa dữ liệu cảnh báo ASP trên Hive")

    add_heading_2(doc, "8.2 Chiến lược Phân luồng Dữ liệu Index Elasticsearch")
    add_body(doc, "Nhằm tránh việc các bản ghi truy cập thông thường (IIS raw access logs) làm loãng bảng cảnh báo an ninh trên Console, hệ thống tách index thông minh:")
    add_bullet(doc, "Tất cả các bản ghi có event.dataset != 'aspnet.trap' (như iis.access, iis.httperr, aspnet.stdout) được chuyển vào index asp-support-%{+yyyy.MM.dd}.", "Nhóm log hỗ trợ: ")
    add_bullet(doc, "Các cảnh báo bẫy thực thụ (aspnet.trap) và audit kernel Sysmon (windows.sysmon) được đưa vào index trap-events-%{+yyyy.MM.dd}, xuất hiện trực tiếp trên Console.", "Nhóm sự kiện bẫy & an ninh: ")

    add_code_block(doc,
"""output {
  if [trap][host] == "trap-win-asp" and [event][dataset] != "aspnet.trap" {
    elasticsearch {
      hosts => ["http://elasticsearch:9200"]
      index => "asp-support-%{+yyyy.MM.dd}"
      ilm_enabled => false
      manage_template => false
    }
  } else {
    elasticsearch {
      hosts => ["http://elasticsearch:9200"]
      index => "trap-events-%{+yyyy.MM.dd}"
      ilm_enabled => false
      manage_template => false
    }
  }
}
""", caption="Cấu hình phân luồng Elasticsearch Output trên Hive")

    # ==============================================================================
    # CHƯƠNG 9
    # ==============================================================================
    add_heading_1(doc, "9 Kịch bản Kiểm thử Toàn diện & Mô phỏng Lưu lượng (simulate_traffic.ps1)")

    add_heading_2(doc, "9.1 Mục đích và Bài toán Thực tế của Script test\\simulate_traffic.ps1")
    add_body(doc, "Một hệ thống Honeypot chỉ thực sự đáng tin cậy khi có khả năng phân biệt chính xác giữa người dùng bình thường và kẻ tấn công, đồng thời chứng minh luồng cảnh báo hoạt động ổn định dưới tải thực tế. Script test\\simulate_traffic.ps1 được phát triển để mô phỏng một môi trường mạng sống động, trong đó lưu lượng truy cập web hợp lệ được phát liên tục xen kẽ với 6 kỹ thuật tấn công bẫy theo tỷ lệ ngẫu nhiên.")

    add_heading_2(doc, "9.2 Bảng Tham số Điều khiển Script")
    add_styled_table(doc,
        ["Tham số", "Kiểu Dữ liệu", "Giá trị Mặc định", "Mô tả Chức năng"],
        [
            ["-Count", "Integer", "25", "Số lượng yêu cầu cần phát trong một phiên kiểm thử"],
            ["-Continuous", "Switch", "False", "Chế độ chạy liên tục không dừng mô phỏng môi trường sản xuất thực tế"],
            ["-DelayMinMs", "Integer", "150", "Khoảng thời gian trễ ngẫu nhiên tối thiểu giữa các request (mili-giây)"],
            ["-DelayMaxMs", "Integer", "800", "Khoảng thời gian trễ ngẫu nhiên tối đa giữa các request (mili-giây)"],
            ["-TrapPercent", "Integer", "40", "Tỷ lệ phần trăm các request cố tình kích hoạt vào các tầng bẫy Trap"],
            ["-BaseUrl", "String", "http://localhost", "Địa chỉ URL gốc của máy chủ web mục tiêu (ví dụ: http://172.18.8.25)"]
        ], col_widths=[1.5, 1.1, 1.2, 3.3])

    add_heading_2(doc, "9.3 Cơ chế Giả lập Danh tính Ngẫu nhiên (Identity Spoofing)")
    add_bullet(doc, "Xoay vòng danh sách các trình duyệt hiện đại (Chrome 128, Firefox 130, Safari 17.5, Edge, Mobile Safari) đối với request hợp lệ; chuyển đổi sang các User-Agent của công cụ quét mã độc (sqlmap 1.8.8, Nikto 2.1.6, DirBuster, Gobuster, curl, python-requests) đối với request tấn công.", "User-Agent Spoofing: ")
    add_bullet(doc, "Tự động chèn header X-Forwarded-For với các địa chỉ IP công cộng ngẫu nhiên trong và ngoài nước (113.161.45.89, 14.226.12.190, 45.33.32.156, 185.220.101.5...), mô phỏng lưu lượng truy cập đa dạng qua proxy hoặc mạng Internet.", "IP Spoofing: ")

    add_heading_2(doc, "9.4 Chi tiết 6 Kịch bản Lưu lượng Người dùng và 6 Kịch bản Tấn công")
    add_body(doc, "A. 6 Kịch bản Lưu lượng Người dùng Hợp lệ (Normal Traffic - Tỷ lệ 60%):")
    add_bullet(doc, "Truy cập trang chủ web GET / (Status 200 OK).", "1. Trang chủ: ")
    add_bullet(doc, "Gọi API tìm kiếm danh lam thắng cảnh hợp lệ GET /api/landmarks?search=... (Status 200 OK).", "2. Tìm kiếm API: ")
    add_bullet(doc, "Lọc danh lam theo danh mục GET /api/landmarks?category=... (Status 200 OK).", "3. Lọc danh mục: ")
    add_bullet(doc, "Xem chi tiết một danh lam thắng cảnh theo định danh ID GET /api/landmarks/{id} (Status 200 OK).", "4. Xem chi tiết: ")
    add_bullet(doc, "Xem trang giới thiệu hệ thống GET /Home/About (Status 200 OK).", "5. Giới thiệu: ")
    add_bullet(doc, "Gửi form thêm mới danh lam với đầy đủ dữ liệu chuẩn xác POST /api/landmarks (Status 201 Created).", "6. Đăng ký hợp lệ: ")

    add_body(doc, "B. 6 Kịch bản Tấn công Kích hoạt Bẫy Trap (Trap Traffic - Tỷ lệ 40%):")
    add_bullet(doc, "Gửi request tải trộm các tệp cấu hình và mã nguồn nhạy cảm (/.env, /.git/config, /appsettings.bak, /web.config.bak, /db_backup.sql, /shell.aspx, /phpmyadmin) -> Bị HoneypotMiddleware chặn đứng, trả về HTTP 403, ghi log web_probe_intercepted.", "1. Quét tệp nhạy cảm: ")
    add_bullet(doc, "Kích hoạt liên kết ngầm GET /admin/system-backup (Invisible Crawler Trap) -> Trả về HTTP 403, ghi log web_crawler_trap_triggered.", "2. Bẫy Web Crawler: ")
    add_bullet(doc, "Thăm dò các endpoint API nội bộ giả lập (/api/v1/auth/admin-token, /api/v1/internal/config) -> Trả về HTTP 401 Unauthorized, ghi log decoy_api_probe_intercepted.", "3. Thăm dò Decoy API: ")
    add_bullet(doc, "Tấn công vét cạn mật khẩu trên cổng quản trị mồi POST /admin/login sử dụng danh sách Canary Accounts (superadmin, backup_root, admin) -> Bị làm chậm bởi Tarpit (1500ms), ghi log canary_account_bruteforce_detected.", "4. Vét cạn Canary Account: ")
    add_bullet(doc, "Chèn các tham số dò lỗi và thao túng đặc quyền vào URL (?debug_mode=true, ?admin_override=1, ?sql_test=1, ?cmd=whoami) -> Ghi log honeypot_query_param_detected.", "5. Thao túng tham số: ")
    add_bullet(doc, "Truy vấn API tìm kiếm kèm các payload SQLi thăm dò bảng mồi CSDL (?search=1' UNION SELECT * FROM tbl_canary_admin_credentials--) -> Ghi log sql_recon_canary_triggered.", "6. Bẫy trinh sát CSDL: ")

    add_heading_2(doc, "9.5 Hướng dẫn Thực thi và Kiểm tra Kết quả Xuyên suốt")
    add_code_block(doc,
"""# Lệnh chạy 25 request kiểm thử nhanh (PowerShell Administrator)
powershell -ExecutionPolicy Bypass -File .\\test\\simulate_traffic.ps1 -Count 25 -BaseUrl "http://172.18.8.25"

# Lệnh chạy liên tục mô phỏng môi trường thực tế (nhấn Ctrl+C để dừng)
powershell -ExecutionPolicy Bypass -File .\\test\\simulate_traffic.ps1 -Continuous -DelayMinMs 200 -DelayMaxMs 1000 -TrapPercent 35 -BaseUrl "http://172.18.8.25"
""", caption="Cú pháp thực thi script kiểm thử simulate_traffic.ps1")

    # ==============================================================================
    # CHƯƠNG 10
    # ==============================================================================
    add_heading_1(doc, "10 Kiểm tra Trên Giao diện Hive Console và Kibana")

    add_heading_2(doc, "10.1 Kiểm tra Giao diện Hive Console")
    add_body(doc, "Mở trình duyệt truy cập: https://172.18.8.28:64297 (tài khoản quản trị SOC).")
    add_bullet(doc, "Nhấn Ctrl+Shift+R để làm mới cache giao diện.", "Bước 1: ")
    add_bullet(doc, "Trên thanh bộ chọn node, chọn node trap-win-asp · LAB ASP.", "Bước 2: ")
    add_bullet(doc, "Xác nhận bảng điều khiển hiển thị đầy đủ thông tin: IP node 172.30.25.5, loại tấn công ASPNET, hành vi web_probe_intercepted hoặc canary_account_bruteforce_detected, cùng địa chỉ IP nguồn thực tế.", "Bước 3: ")

    add_heading_2(doc, "10.2 Hướng dẫn Cấu hình Data Views trên Kibana Discover")
    add_body(doc, "Truy cập Kibana (Kibana menu trên Console) -> Management -> Data Views -> Create data view. Cấu hình 2 Data View phục vụ vận hành:")
    add_bullet(doc, "Index pattern: trap-events-*; Time field: @timestamp. Xem toàn bộ cảnh báo an ninh bẫy Honeypot và sự kiện nhân Sysmon.", "Data View 1 (Trap Events): ")
    add_bullet(doc, "Index pattern: asp-support-*; Time field: @timestamp. Xem nhật ký raw IIS access, stdout và lỗi HTTP.sys.", "Data View 2 (Trap Support Logs): ")

    add_styled_table(doc,
        ["Trường Dữ liệu Cần Thêm (Selected Fields)", "Ý nghĩa và Giá trị Điều tra An ninh"],
        [
            ["@timestamp", "Thời gian bản ghi được ghi nhận hoặc thu thập"],
            ["t-pot_hostname", "Tên máy chủ bẫy trong mạng (giá trị: trap-win-asp)"],
            ["qtsc_site", "Phân vùng địa điểm triển khai (giá trị: LAB ASP)"],
            ["src_ip", "Địa chỉ IP nguồn của bên gửi yêu cầu tấn công"],
            ["eventid", "Mã định danh hành vi bẫy (ví dụ: web_probe_intercepted, canary_account_bruteforce_detected)"],
            ["honeypot.alert_level", "Mức độ đe dọa (CRITICAL, HIGH, WARNING)"],
            ["honeypot.trap_category", "Phân loại tầng bẫy (web_decoy, canary_account, honeypot_parameter, sql_canary)"],
            ["honeypot.requested_url", "URL chi tiết kèm tham số mà attacker đã gửi"],
            ["honeypot.user_agent", "Chuỗi User-Agent của công cụ hoặc trình duyệt tấn công"],
            ["message", "Thông điệp tóm tắt tổng hợp chuẩn hóa phục vụ xem nhanh"],
            ["event.dataset", "Phân biệt luồng dữ liệu (aspnet.trap, windows.sysmon, iis.access)"]
        ], col_widths=[2.4, 4.7])

    add_heading_2(doc, "10.3 Giới hạn Thời gian Hiện tại và Khuyến nghị Đồng bộ Giờ NTP")
    add_body(doc, "Hiện tại máy chủ Windows sử dụng Local CMOS Clock, các máy chủ Linux Collector và Hive chưa được cấu hình đồng bộ NTP chung. Nhật ký IIS W3C ghi theo giờ chuẩn UTC, trong khi Kibana hiển thị theo múi giờ trình duyệt (UTC+7), và trường @timestamp hiện phản ánh thời điểm Filebeat thu thập dữ liệu. Khuyến nghị trong giai đoạn sản xuất cần thiết lập NTP Server nội bộ chung cho cả 3 máy chủ (Windows Trap, Collector và Hive) để đảm bảo tính toàn vẹn thời gian pháp lý khi điều tra sự cố.")

    # ==============================================================================
    # CHƯƠNG 11
    # ==============================================================================
    add_heading_1(doc, "11 Xử lý Lỗi, Khắc phục Sự cố và Bàn giao Vận hành")

    add_heading_2(doc, "11.1 Bảng Xử lý Sự cố Thường gặp")
    add_styled_table(doc,
        ["Hiện tượng Sự cố", "Nguyên nhân Gốc rễ", "Quy trình Kiểm tra & Khắc phục Chuẩn"],
        [
            ["Timeout cổng 80 từ máy test ngoài", "Định tuyến sai card mạng hoặc Firewall Windows chặn", "Kiểm tra xem máy test có gọi đúng IP 172.18.8.25 không. Kiểm tra lệnh route print 172.31.214.* và mở cổng 80 trong Windows Defender Firewall. Lưu ý RDP cổng 3389 thông không đồng nghĩa cổng 80 đã mở."],
            ["Lỗi Filebeat Service Error 1053", "Dịch vụ đăng ký sai tham số môi trường trong SCM", "Gỡ dịch vụ lỗi bằng filebeat.exe --environment windows_service uninstall. Chạy lại install-service-filebeat.ps1 và kiểm tra PathName qua Get-CimInstance."],
            ["Filebeat báo TLS/certificate error", "Chứng chỉ CA không khớp hoặc đường dẫn sai", "Kiểm tra đường dẫn certificate_authorities: [\"C:/Program Files/Filebeat/certs/tpot.crt\"]. Đảm bảo tệp tồn tại và SAN của chứng chỉ bao gồm IP 172.30.25.10. Tuyệt đối không tắt verification_mode: full."],
            ["Service Running nhưng không thấy log", "File log rỗng hoặc Filebeat trỏ sai đường dẫn", "Kiểm tra tệp C:\\Honeypot\\logs\\app_traps.log có dòng mới không. Chạy lệnh simulate_traffic.ps1 để tạo log mẫu. Đọc tệp C:\\ProgramData\\filebeat\\logs\\filebeat-*.ndjson."],
            ["Trigger SQL Server chặn nhầm", "Câu lệnh quản trị chứa từ khóa xp_cmdshell", "DDL Server Trigger trg_Block_XpCmdShell_Tampering được thiết kế để ROLLBACK mọi can thiệp bật xp_cmdshell. Nếu cần bảo trì đặc biệt, quản trị viên sa phải chủ động DISABLE TRIGGER trg_Block_XpCmdShell_Tampering ON ALL SERVER."],
            ["Console trống dù Elasticsearch có log", "Thiếu metadata chuẩn hóa hoặc sai Data View", "Kiểm tra bản ghi trong Elasticsearch có đủ các trường type: ASPNET, t-pot_hostname: trap-win-asp, qtsc_site: LAB ASP chưa. Nhấn Ctrl+Shift+R trên trình duyệt để xóa cache Console."],
            ["curl localhost trả HTTP 403 Squid", "Hệ thống đang cấu hình HTTP Proxy toàn máy", "Thêm cờ --noproxy \"*\" khi chạy curl hoặc PowerShell WebRequest để gửi trực tiếp vào loopback/IIS thay vì qua proxy."]
        ], col_widths=[1.8, 1.8, 3.5])

    add_heading_2(doc, "11.2 Checklist Bàn giao Vận hành Hệ thống")
    add_bullet(doc, "Ứng dụng Vietnam Landmarks Map chạy ổn định trên IIS (AspAppPool Started, trả HTTP 200).", "Check 1 - Ứng dụng & IIS: ")
    add_bullet(doc, "xp_cmdshell đã tắt hoàn toàn, Server DDL Trigger đang hoạt động, tài khoản CSDL tuân thủ Least Privilege.", "Check 2 - Bảo mật CSDL: ")
    add_bullet(doc, "Bảng mồi tbl_canary_admin_credentials và Trigger an ninh hoạt động chính xác.", "Check 3 - Bẫy CSDL Canary: ")
    add_bullet(doc, "5 lớp bẫy ứng dụng hoạt động, ghi nhận chính xác NDJSON vào C:\\Honeypot\\logs\\app_traps.log.", "Check 4 - Bẫy Honeypot: ")
    add_bullet(doc, "Dịch vụ Sysmon64 chạy ổn định, nạp bộ luật Olaf Hartong, ghi nhận sự kiện kernel vào Event Log.", "Check 5 - Microsoft Sysmon: ")
    add_bullet(doc, "Filebeat chạy dưới dạng service tự động, thu thập 5 luồng log, test config và test output đạt OK.", "Check 6 - Filebeat Agent: ")
    add_bullet(doc, "Collector 172.30.25.10 nhận log từ Windows và chuyển tiếp thành công sang Hive 172.30.25.4:9800.", "Check 7 - Collector: ")
    add_bullet(doc, "Cảnh báo hiển thị chuẩn xác trên Hive Console https://172.18.8.28:64297 và Kibana Discover.", "Check 8 - Console & Kibana: ")
    add_bullet(doc, "Script simulate_traffic.ps1 phát lưu lượng mẫu và lưu lượng bẫy thành công.", "Check 9 - Kiểm thử Mô phỏng: ")

    add_heading_2(doc, "11.3 Quy trình Sao lưu, Hoàn tác và Tài liệu Tham chiếu")
    add_body(doc, "Trên máy chủ Windows: Luôn sao lưu tệp cấu hình C:\\Program Files\\Filebeat\\filebeat.yml và thư mục C:\\Honeypot\\logs trước khi thực hiện nâng cấp. Nếu cấu hình mới gặp lỗi, khôi phục bản sao lưu gần nhất, chạy filebeat.exe test config và Restart-Service filebeat.")
    add_body(doc, "Trên máy chủ Hive: Luôn tạo bản sao tệp trap_ingest.conf trước khi chỉnh sửa. Sau khi sửa tệp ứng viên, bắt buộc kiểm tra cú pháp bằng container Docker Logstash (với cờ --config.test_and_exit) trước khi ghi đè vào tệp đang chạy.")
    add_body(doc, "Tài liệu kỹ thuật gốc liên quan đi kèm dự án:")
    add_bullet(doc, "Tài liệu thiết kế ứng dụng, bẫy bảo mật và cấu hình Filebeat cơ sở.", "Tai_Lieu_Ung_Dung_Trap_Va_Filebeat.docx: ")
    add_bullet(doc, "Tài liệu báo cáo chi tiết toàn diện kiến trúc triển khai, hardening và kiểm thử.", "Tai_Lieu_Chi_Tiet_Trien_Khai_He_Thong_Va_Traps.docx: ")
    add_bullet(doc, "Hướng dẫn nhanh cấu hình các lớp bẫy và mẫu Filebeat.", "HONEYPOT_AND_FILEBEAT_GUIDE.md: ")
    add_bullet(doc, "Hướng dẫn triển khai chi tiết trên môi trường Web Server IIS.", "README_IIS_DEPLOY.md: ")

    # Lưu tài liệu
    doc.save(output_path)
    print(f"[+] Tài liệu đã được tạo thành công tại: {output_path}")

if __name__ == "__main__":
    out_file = r"c:\Users\Administrator\Documents\asp_app\docs\Trap_ASP_Hive_172.18.8.28_Brief_Ban_Giao.docx"
    generate_handover_brief(out_file)
