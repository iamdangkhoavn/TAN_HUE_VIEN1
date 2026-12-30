import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.worksheet.properties import PageSetupProperties

# Màu cùng tông với giao diện quán
DO_DAM, CAM, KEM, VANG, XANH = "B71C1C", "FF8F00", "FFF8E1", "FFE0B2", "2E7D32"
TIEN = '#,##0" đ"'
_canh = Side(style="thin", color="C9A27A")
VIEN = Border(left=_canh, right=_canh, top=_canh, bottom=_canh)


def _nen(mau):
    return PatternFill("solid", start_color=mau, end_color=mau)


def ghi(ws, o, gt, bold=False, size=11, chu="000000", nen=None, canh="left",
        wrap=False, vien=False, fmt=None, italic=False):
    """Ghi 1 ô kèm định dạng."""
    c = ws[o]
    c.value = gt
    c.font = Font(name="Arial", bold=bold, italic=italic, size=size, color=chu)
    c.alignment = Alignment(horizontal=canh, vertical="center", wrap_text=wrap)
    if nen:
        c.fill = _nen(nen)
    if vien:
        c.border = VIEN
    if fmt:
        c.number_format = fmt
    return c


def gop(ws, rng, gt, **kw):
    """Gộp ô rồi ghi, tô viền và nền cho cả vùng gộp."""
    ws.merge_cells(rng)
    ghi(ws, rng.split(":")[0], gt, **kw)
    for hang in ws[rng]:
        for c in hang:
            if kw.get("nen"):
                c.fill = _nen(kw["nen"])
            if kw.get("vien"):
                c.border = VIEN


def tao_hoa_don_excel(don, chi_tiet, quan, tai_khoan=None):
    """
    don      : dòng bảng don_hang
    chi_tiet : các dòng (ten, loai, so_luong, don_gia, ghi_chu)
    quan     : dict thông tin quán
    tai_khoan: dict tài khoản nhận tiền (hiện khi chuyển khoản)
    Trả về nội dung file .xlsx (bytes).
    """
    da_tt = bool(don["da_thanh_toan"])
    ma_hd = f"HD{don['id']:06d}"
    pt = don["phuong_thuc"] or ""

    wb = Workbook()

    # ===================== SHEET 1: HÓA ĐƠN =====================
    ws = wb.active
    ws.title = "Hóa đơn"
    ws.sheet_view.showGridLines = False
    for cot, rong in zip("ABCDEFG", [7, 34, 14, 10, 15, 17, 34]):
        ws.column_dimensions[cot].width = rong

    gop(ws, "A1:G1", quan["ten"].strip().upper(), bold=True, size=20, chu="FFFFFF", nen=DO_DAM, canh="center")
    ws.row_dimensions[1].height = 38
    gop(ws, "A2:G2", quan["dia_chi"].split("(")[0].strip(), size=10, canh="center", nen=KEM)
    gop(ws, "A3:G3", f"Hotline: {quan['hotline']}   |   Email: {quan['email']}   |   {quan['fanpage']}",
        size=10, canh="center", nen=KEM)
    gop(ws, "A5:G5", "HÓA ĐƠN THANH TOÁN", bold=True, size=16, chu=DO_DAM, canh="center")
    ws.row_dimensions[5].height = 30

    # --- Thông tin đơn ---
    thong_tin = [
        ("Số hóa đơn", ma_hd),
        ("Mã đơn hàng", f"#{don['id']}"),
        ("Thời gian đặt", str(don["thoi_gian"])),
        ("Khách hàng", don["ten_khach"]),
        ("Hình thức", don["loai_don"]),
    ]
    if don["loai_don"] == "Ăn tại quán":
        thong_tin.append(("Số bàn", str(don["so_ban"] or "")))
    else:
        thong_tin.append(("Số điện thoại", don["sdt"] or ""))
        thong_tin.append(("Địa chỉ giao hàng", don["dia_chi"] or ""))
    thong_tin.append(("Trạng thái đơn", don["trang_thai"]))

    r = 7
    for nhan, gt in thong_tin:
        gop(ws, f"A{r}:B{r}", nhan, bold=True, nen=VANG, vien=True)
        gop(ws, f"C{r}:G{r}", gt, vien=True, wrap=True)
        r += 1

    # --- Bảng món ---
    r += 1
    for cot, t in zip("ABCDEFG", ["STT", "Tên món", "Nhóm", "SL", "Đơn giá", "Thành tiền", "Ghi chú"]):
        ghi(ws, f"{cot}{r}", t, bold=True, chu="FFFFFF", nen=DO_DAM, canh="center", vien=True)
    ws.row_dimensions[r].height = 24
    r += 1

    tong_sl = 0
    for i, m in enumerate(chi_tiet, 1):
        nen = KEM if i % 2 == 0 else None
        tong_sl += m["so_luong"]
        ghi(ws, f"A{r}", i, canh="center", nen=nen, vien=True)
        ghi(ws, f"B{r}", m["ten"], nen=nen, vien=True, wrap=True)
        ghi(ws, f"C{r}", m["loai"], canh="center", nen=nen, vien=True)
        ghi(ws, f"D{r}", m["so_luong"], canh="center", nen=nen, vien=True)
        ghi(ws, f"E{r}", m["don_gia"], canh="right", nen=nen, vien=True, fmt=TIEN)
        ghi(ws, f"F{r}", m["so_luong"] * m["don_gia"], canh="right", nen=nen, vien=True, fmt=TIEN)
        ghi(ws, f"G{r}", m["ghi_chu"] or "", nen=nen, vien=True, wrap=True)
        r += 1

    # --- Tổng ---
    gop(ws, f"A{r}:C{r}", "Tổng số phần", bold=True, canh="right", nen=VANG, vien=True)
    ghi(ws, f"D{r}", tong_sl, bold=True, canh="center", nen=VANG, vien=True)
    for cot in "EFG":
        ghi(ws, f"{cot}{r}", None, nen=VANG, vien=True)
    r += 1
    gop(ws, f"A{r}:E{r}", "TỔNG CỘNG", bold=True, size=13, canh="right", nen=VANG, vien=True)
    ghi(ws, f"F{r}", don["tong_tien"], bold=True, size=13, chu=DO_DAM, canh="right", nen=VANG, vien=True, fmt=TIEN)
    ghi(ws, f"G{r}", None, nen=VANG, vien=True)
    ws.row_dimensions[r].height = 26
    r += 2

    # --- Thanh toán ---
    gop(ws, f"A{r}:B{r}", "Hình thức thanh toán", bold=True, nen=VANG, vien=True)
    gop(ws, f"C{r}:G{r}", pt, vien=True)
    r += 1
    gop(ws, f"A{r}:B{r}", "Thời gian thanh toán", bold=True, nen=VANG, vien=True)
    gop(ws, f"C{r}:G{r}", str(don["thoi_gian_tt"] or ""), vien=True)
    r += 1
    gop(ws, f"A{r}:B{r}", "Số tiền đã thanh toán", bold=True, nen=VANG, vien=True)
    gop(ws, f"C{r}:G{r}", don["tong_tien"] if da_tt else 0, vien=True, fmt=TIEN)
    r += 2
    gop(ws, f"A{r}:G{r}", "✔ ĐÃ THANH TOÁN" if da_tt else "CHƯA THANH TOÁN",
        bold=True, size=16, chu="FFFFFF", nen=XANH if da_tt else CAM, canh="center")
    ws.row_dimensions[r].height = 32
    r += 2
    gop(ws, f"A{r}:G{r}", quan["loi_chuc"], italic=True, canh="center")

    ws.page_setup.orientation = "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_options.horizontalCentered = True

    # ============== SHEET 2: CHI TIẾT THANH TOÁN ==============
    w2 = wb.create_sheet("Chi tiết thanh toán")
    w2.sheet_view.showGridLines = False
    for cot, rong in zip("ABC", [30, 24, 24]):
        w2.column_dimensions[cot].width = rong

    gop(w2, "A1:C1", f"CHI TIẾT THANH TOÁN - ĐƠN #{don['id']}", bold=True, size=16,
        chu="FFFFFF", nen=DO_DAM, canh="center")
    w2.row_dimensions[1].height = 32

    # 1. Thông tin giao dịch
    r = 3
    gop(w2, f"A{r}:C{r}", "1. Thông tin giao dịch", bold=True, size=12, chu=DO_DAM)
    r += 1
    giao_dich = [
        ("Số hóa đơn", ma_hd, None),
        ("Mã đơn hàng", f"#{don['id']}", None),
        ("Khách hàng", don["ten_khach"], None),
        ("Hình thức dùng bữa", don["loai_don"], None),
        ("Phương thức thanh toán", pt, None),
        ("Số tiền thanh toán", don["tong_tien"], TIEN),
        ("Thời gian đặt", str(don["thoi_gian"]), None),
        ("Thời gian thanh toán", str(don["thoi_gian_tt"] or ""), None),
        ("Trạng thái thanh toán", "Đã thanh toán" if da_tt else "Chưa thanh toán", None),
    ]
    if tai_khoan and "Chuyển khoản" in pt:
        giao_dich += [
            ("Tài khoản nhận tiền", tai_khoan["so_tk"], None),
            ("Chủ tài khoản", tai_khoan["ten_tk"], None),
            ("Nội dung chuyển khoản", f"DON{don['id']}", None),
        ]
    for nhan, gt, fmt in giao_dich:
        ghi(w2, f"A{r}", nhan, bold=True, nen=VANG, vien=True)
        gop(w2, f"B{r}:C{r}", gt, vien=True, fmt=fmt)
        r += 1

    # 2. Tổng hợp theo nhóm món
    r += 1
    gop(w2, f"A{r}:C{r}", "2. Tổng hợp theo nhóm món", bold=True, size=12, chu=DO_DAM)
    r += 1
    for cot, t in zip("ABC", ["Nhóm", "Số lượng", "Thành tiền"]):
        ghi(w2, f"{cot}{r}", t, bold=True, chu="FFFFFF", nen=DO_DAM, canh="center", vien=True)
    r += 1
    nhom = {}
    for m in chi_tiet:
        sl, tien = nhom.get(m["loai"], (0, 0))
        nhom[m["loai"]] = (sl + m["so_luong"], tien + m["so_luong"] * m["don_gia"])
    cong_sl = 0
    cong_tien = 0
    for ten_nhom, (sl, tien) in nhom.items():
        ghi(w2, f"A{r}", ten_nhom, vien=True)
        ghi(w2, f"B{r}", sl, canh="center", vien=True)
        ghi(w2, f"C{r}", tien, canh="right", vien=True, fmt=TIEN)
        cong_sl += sl
        cong_tien += tien
        r += 1
    ghi(w2, f"A{r}", "Cộng", bold=True, nen=VANG, vien=True)
    ghi(w2, f"B{r}", cong_sl, bold=True, canh="center", nen=VANG, vien=True)
    ghi(w2, f"C{r}", cong_tien, bold=True, canh="right", nen=VANG, vien=True, fmt=TIEN)

    # 3. Ghi chú của khách
    r += 2
    gop(w2, f"A{r}:C{r}", "3. Ghi chú của khách theo món", bold=True, size=12, chu=DO_DAM)
    r += 1
    co_ghi_chu = [m for m in chi_tiet if m["ghi_chu"]]
    if co_ghi_chu:
        ghi(w2, f"A{r}", "Món", bold=True, chu="FFFFFF", nen=DO_DAM, canh="center", vien=True)
        gop(w2, f"B{r}:C{r}", "Ghi chú", bold=True, chu="FFFFFF", nen=DO_DAM, canh="center", vien=True)
        r += 1
        for m in co_ghi_chu:
            ghi(w2, f"A{r}", m["ten"], vien=True, wrap=True)
            gop(w2, f"B{r}:C{r}", m["ghi_chu"], vien=True, wrap=True)
            if len(m["ghi_chu"]) > 40:
                w2.row_dimensions[r].height = 32
            r += 1
    else:
        gop(w2, f"A{r}:C{r}", "Khách không ghi chú món nào.", italic=True)

    w2.page_setup.orientation = "portrait"
    w2.page_setup.paperSize = w2.PAPERSIZE_A4
    w2.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    w2.page_setup.fitToWidth = 1
    w2.page_setup.fitToHeight = 0

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()