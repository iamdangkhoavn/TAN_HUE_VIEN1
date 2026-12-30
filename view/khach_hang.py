import os
import html
import streamlit as st
from database import (lay_menu, tao_don, lay_don,
                      lay_chi_tiet_don, thanh_toan_don)
from giao_dien import ap_dung_giao_dien, anh_b64
from xuat_excel import tao_hoa_don_excel

ap_dung_giao_dien()
esc = html.escape

# ============ THÔNG TIN QUÁN VÀ TÀI KHOẢN NHẬN TIỀN (SỬA Ở ĐÂY) ============
QUAN = {
    "ten": "TÂN HUÊ VIÊN",
    "dia_chi": "153 Quốc lộ 1A, ấp Phụng Hiệp, xã An Ninh, TP. Cần Thơ",
    "hotline": "0857646406",
    "email": "tanhuevien@gmail.com",
    "fanpage": "facebook.com/tanhuevien",
    "loi_chuc": "Cảm ơn quý khách, chúc quý khách luôn dồi dào sức khỏe và ngon miệng!",
}
TAI_KHOAN = {"bin": "970436", "so_tk": "0123456789", "ten_tk": "TAN HUE VIEN"}  # đổi thành tài khoản thật

# ============ GHI CHÚ NHANH THEO NHÓM MÓN ============
GHI_CHU_NHANH = {
    "Món ăn": ["Ít cay", "Không cay", "Thêm ớt", "Không hành", "Không rau", "Ít mặn"],
    "Đồ uống": ["Ít đá", "Nhiều đá", "Không đá", "Ít đường", "Không đường"],
    "Tráng miệng": ["Ít ngọt", "Ít đá", "Nhiều đá"],
}

# ============ THÔNG TIN MÓN: (nguồn gốc, hương vị, nguyên liệu, gợi ý) ============
THONG_TIN = {
    "Phở bò": ("Nam Định – Hà Nội, miền Bắc", "Nước dùng ngọt thanh từ xương ninh, thơm quế hồi, thịt bò mềm", "Bánh phở, thịt bò, hành lá, gừng nướng, quế, hồi", "Vắt thêm chanh, thêm ớt và ăn kèm quẩy"),
    "Cơm tấm sườn": ("Sài Gòn, miền Nam", "Sườn nướng thơm mật, đậm đà, chan nước mắm chua ngọt", "Gạo tấm, sườn heo nướng, đồ chua, trứng ốp la, mỡ hành", "Thêm bì và chả trứng cho đủ vị"),
    "Bún chả": ("Hà Nội, miền Bắc", "Thịt nướng than hoa thơm lừng, nước chấm chua ngọt thanh", "Bún tươi, thịt viên, thịt ba chỉ nướng, rau sống, đu đủ ngâm", "Ăn kèm nem cua bể càng ngon"),
    "Bánh mì thịt": ("Sài Gòn, du nhập từ bánh mì Pháp", "Vỏ giòn rụm, nhân thịt đậm vị, đồ chua giòn giòn", "Bánh mì, thịt nướng, pate, dưa leo, đồ chua, ngò", "Ăn nóng khi vỏ bánh còn giòn"),
    "Mì xào hải sản": ("Ảnh hưởng ẩm thực Hoa, phổ biến ở miền Nam", "Sợi mì giòn dai, nước sốt đậm đà, ngọt vị hải sản", "Mì trứng, tôm, mực, cải, cà rốt, hành", "Ăn ngay khi còn nóng để mì giữ độ giòn"),
    "Gỏi cuốn": ("Miền Nam, Sài Gòn – miền Tây", "Thanh mát, ngọt tôm thịt, chấm tương đậu phộng béo bùi", "Bánh tráng, tôm, thịt luộc, bún, rau thơm, hẹ", "Hợp để khai vị, nhẹ bụng không ngán"),
    "Cơm gà xối mỡ": ("Sài Gòn, bắt nguồn từ ẩm thực người Hoa", "Da gà giòn rụm, thịt mềm ngọt, cơm chiên thơm bùi", "Gà, cơm chiên, dưa leo, nước mắm gừng", "Chấm nước mắm gừng để đỡ ngấy"),
    "Bún bò Huế": ("Huế, miền Trung", "Cay nồng sả ớt, đậm vị mắm ruốc, nước dùng ngọt xương", "Bún sợi to, bắp bò, giò heo, sả, mắm ruốc, ớt", "Ăn kèm rau sống, bắp chuối và chanh"),
    "Trà đá": ("Thức uống dân dã khắp Việt Nam", "Thanh mát, nhẹ vị chát, giải khát ngày nóng", "Lá trà, nước, đá", "Uống kèm món nhiều dầu mỡ rất hợp"),
    "Cà phê sữa": ("Việt Nam, pha bằng phin", "Vị đắng đậm của cà phê hòa cùng sữa đặc béo ngọt", "Cà phê phin, sữa đặc, đá", "Khuấy đều để vị ngọt đắng hòa quyện"),
    "Nước cam": ("Cam tươi vắt nguyên chất", "Chua ngọt tự nhiên, giàu vitamin C", "Cam tươi, đường, đá", "Uống ngay để giữ độ tươi"),
    "Trà đào": ("Trà trái cây hiện đại, được giới trẻ ưa chuộng", "Hương đào thơm, vị trà dịu, ngọt thanh", "Trà, đào miếng, siro đào, đá", "Ăn miếng đào ngâm giòn giòn bên trong"),
    "Sinh tố bơ": ("Làm từ bơ Tây Nguyên", "Béo ngậy, mịn như kem, ngọt dịu", "Bơ sáp, sữa đặc, đá xay", "Thức uống bổ dưỡng thay bữa phụ"),
    "Nước dừa": ("Bến Tre, xứ dừa miền Tây", "Ngọt mát tự nhiên, giải nhiệt rất tốt", "Dừa tươi", "Cạo thêm cơm dừa non ăn cùng"),
    "Trà sữa": ("Đài Loan", "Trà thơm hòa vị sữa béo, ngọt vừa phải", "Trà đen, sữa, đường, đá", "Có thể thêm topping tùy thích"),
    "Chè khúc bạch": ("Du nhập từ ẩm thực Hoa, được yêu thích ở Sài Gòn", "Mát lạnh, béo nhẹ vị sữa, thơm hạnh nhân", "Viên khúc bạch từ sữa, hạnh nhân, trái cây", "Ăn lạnh để cảm nhận độ mềm mịn"),
    "Bánh flan": ("Gốc Tây Ban Nha – Pháp, quen thuộc ở Việt Nam", "Mềm mịn tan trong miệng, béo ngậy, caramel ngọt đắng nhẹ", "Trứng, sữa, đường caramel", "Rưới thêm cà phê là ngon nhất"),
    "Kem dừa": ("Vùng sông nước miền Tây", "Mát lạnh, béo thơm nước cốt dừa", "Kem, cơm dừa, nước cốt dừa, đậu phộng", "Dùng tráng miệng sau bữa ăn nóng"),
}
MAC_DINH = ("Đang cập nhật", "Đang cập nhật", "Đang cập nhật", "Hỏi nhân viên để biết thêm")

NHOM = [("Món ăn", "🍜"), ("Đồ uống", "🧋"), ("Tráng miệng", "🍮")]

st.markdown("""
<style>
@keyframes popIn  { 0%{opacity:0; transform:scale(.6)} 100%{opacity:1; transform:scale(1)} }
@keyframes fadeUp { 0%{opacity:0; transform:translateY(30px)} 100%{opacity:1; transform:translateY(0)} }
@keyframes glow   { 0%,100%{text-shadow:0 0 10px #ffd54f, 0 3px 12px rgba(0,0,0,.5)} 50%{text-shadow:0 0 28px #ffeb3b, 0 3px 12px rgba(0,0,0,.5)} }
@keyframes floaty { 0%,100%{transform:translateY(0) rotate(-6deg)} 50%{transform:translateY(-12px) rotate(6deg)} }
@keyframes chay   { 0%{transform:translateX(0)} 100%{transform:translateX(-100%)} }
@keyframes chayMau{ 0%{background-position:0% 0} 100%{background-position:200% 0} }
@keyframes vienSang{ 0%,100%{box-shadow:0 0 12px #ffca28} 50%{box-shadow:0 0 34px #ffeb3b} }

.hero-nho { position:relative; z-index:1; text-align:center; padding:40px 20px; border-radius:22px; margin-bottom:16px;
    background: linear-gradient(120deg, #bf360c, #ff6f00, #ffb300); border:2px solid rgba(255,213,79,.7); box-shadow:0 12px 30px rgba(0,0,0,.45); }
.hero-nho h1 { margin:0; font-size:3rem; color:#fff; animation: popIn .9s ease both, glow 3s ease-in-out infinite 1s; }
.hero-nho p { margin:8px 0 0; color:#fff3e0; font-style:italic; font-size:1.15rem; }
.bay { display:inline-block; animation: floaty 3s ease-in-out infinite; }

.marquee { position:relative; z-index:1; background:rgba(40,8,8,.85); color:#ffe082; border-radius:14px; overflow:hidden; white-space:nowrap; padding:12px 0; margin-bottom:20px; border:1px solid rgba(255,213,79,.5); }
.marquee-track { display:inline-block; padding-left:100%; animation: chay 30s linear infinite; font-weight:700; font-size:1.05rem; }

.tieude { position:relative; z-index:1; display:inline-block; margin:26px 0 14px; padding:10px 26px; border-radius:50px; font-weight:900; font-size:1.5rem; color:#4e0d0d;
    background: linear-gradient(90deg, #ffd600, #ff9100, #ffd600); background-size:200% 100%; animation: chayMau 4s linear infinite; box-shadow:0 6px 16px rgba(0,0,0,.4); }

/* ===== Thẻ món ăn ===== */
.mon-card { position:relative; z-index:1; background:linear-gradient(160deg, #fff8e1, #ffe0b2); border:3px solid #ffb300; border-radius:20px; overflow:hidden;
    box-shadow:0 8px 20px rgba(0,0,0,.35); transition: transform .3s, box-shadow .3s; animation: fadeUp .8s ease both; }
.mon-card:hover { transform:translateY(-8px) scale(1.03); box-shadow:0 18px 34px rgba(0,0,0,.55), 0 0 22px rgba(255,213,79,.8); }
.mon-card .khung { position:relative; height:230px; overflow:hidden; outline:none; cursor:pointer; background:#ffcc80; }
.mon-card img { width:100%; height:100%; object-fit:cover; transition: transform .6s, filter .6s; }
.mon-card:hover img, .mon-card .khung:focus img { transform:scale(1.15); filter:blur(2px) brightness(.4); }
.mon-card .tag { position:absolute; top:10px; left:10px; z-index:2; padding:3px 12px; border-radius:20px; font-size:.8rem; font-weight:800; color:#fff;
    background:linear-gradient(135deg, #d50000, #ff6d00); transition:opacity .3s; }
.mon-card:hover .tag, .mon-card .khung:focus .tag { opacity:0; }
.mon-card .goi-y { position:absolute; bottom:8px; right:10px; z-index:2; font-size:.75rem; font-weight:700; color:#fff; background:rgba(0,0,0,.55); padding:2px 10px; border-radius:12px; transition:opacity .3s; }
.mon-card:hover .goi-y, .mon-card .khung:focus .goi-y { opacity:0; }
.info { position:absolute; inset:0; z-index:3; padding:12px 14px; display:flex; flex-direction:column; justify-content:center; gap:6px;
    color:#fff; font-size:.86rem; line-height:1.35; text-align:left; opacity:0; transform:translateY(24px); transition: opacity .4s, transform .4s; }
.mon-card:hover .info, .mon-card .khung:focus .info { opacity:1; transform:translateY(0); }
.info .ten-info { color:#ffd54f; font-size:1.15rem; font-weight:900; border-bottom:1px solid rgba(255,213,79,.7); padding-bottom:4px; margin-bottom:2px; }
.info b { color:#ffca28; }
.mon-card .ten { display:block; text-align:center; color:#b71c1c; font-weight:900; font-size:1.15rem; padding:10px 6px 0; }
.mon-card .gia { display:block; text-align:center; color:#e65100; font-weight:800; font-size:1.08rem; padding:2px 0 12px; }

/* ===== Giỏ hàng ===== */
.gio { position:relative; z-index:1; background:rgba(40,8,8,.85); border:2px solid #ffca28; border-radius:16px; padding:16px 20px; color:#ffe0b2; animation: vienSang 2.5s ease-in-out infinite; }
.gio.rong { text-align:center; font-weight:700; }
.gio-dong { display:flex; justify-content:space-between; gap:10px; padding:5px 0; border-bottom:1px dashed rgba(255,213,79,.4); }
.gio-dong b { color:#ffd54f; white-space:nowrap; }
.gio-dong small { color:#ffcc80; font-weight:600; }
.gio-tong { text-align:right; padding-top:10px; font-size:1.2rem; font-weight:800; }
.gio-tong b { color:#ffeb3b; font-size:1.6rem; }
.phan-thong-tin { position:relative; z-index:1; color:#ffe082; font-weight:900; font-size:1.3rem; margin:6px 0 4px; }
.ghi-chu-nho { position:relative; z-index:1; color:#ffe0b2; font-weight:600; margin-bottom:10px; }

/* ===== Ô chọn ghi chú và nút tải ===== */
[data-testid="stMultiSelect"] div[data-baseweb="select"] > div { background:#fff8e1 !important; border:2px solid #ffb300 !important; border-radius:12px !important; }
[data-testid="stDownloadButton"] > button {
    position:relative; overflow:hidden; border-radius:60px; padding:.6rem 2rem; background:linear-gradient(135deg,#ffd600,#ff6d00);
    border:3px solid #fff3e0; box-shadow:0 8px 20px rgba(0,0,0,.45); transition:transform .25s, box-shadow .25s; }
[data-testid="stDownloadButton"] > button p { color:#4e0d0d !important; font-weight:900; font-size:1.1rem; }
[data-testid="stDownloadButton"] > button:hover { transform:translateY(-4px) scale(1.04); box-shadow:0 14px 28px rgba(0,0,0,.6); }

/* ===== Khung thanh toán ===== */
.tt-box { position:relative; z-index:1; background:rgba(40,8,8,.8); border:2px solid #ffca28; border-radius:16px; padding:16px 20px; color:#ffe0b2; margin:10px 0; line-height:1.7; }
.tt-box b { color:#ffd54f; }
.tt-box small { color:#ffcc80; }
.tt-tag { display:inline-block; padding:3px 14px; border-radius:20px; font-weight:800; color:#fff; }
.tt-tag.da { background:#2e7d32; }
.tt-tag.chua { background:#ff8f00; }
</style>
""", unsafe_allow_html=True)


def html_gio(chon):
    """chon: list (id, tên, số lượng, giá, ghi chú)"""
    if not chon:
        return '<div class="gio rong">🛒 Chưa chọn món nào, hãy chọn món bên dưới nhé!</div>'
    dong = ""
    for _, ten_mon, sl, gia, gc in chon:
        ghi = f'<br><small>📝 {esc(gc)}</small>' if gc else ""
        dong += f'<div class="gio-dong"><span>{esc(ten_mon)} × {sl}{ghi}</span><b>{sl * gia:,} đ</b></div>'
    tong = sum(sl * gia for _, _, sl, gia, _ in chon)
    return f'<div class="gio">{dong}<div class="gio-tong">TỔNG CỘNG: <b>{tong:,} đ</b></div></div>'


# ---------- Tiêu đề ----------
st.markdown('<div class="hero-nho"><h1><span class="bay">🛒</span> Đặt món</h1><p>Chọn món yêu thích, quán sẽ phục vụ ngay cho quý khách</p></div>', unsafe_allow_html=True)
st.markdown('<div class="marquee"><div class="marquee-track">👆 Rê chuột (hoặc chạm) vào món để xem nguồn gốc, hương vị &nbsp;&nbsp;•&nbsp;&nbsp; 📝 Chọn số lượng xong sẽ có ô ghi chú cho từng món &nbsp;&nbsp;•&nbsp;&nbsp; 🛵 Giao hàng nhanh trong 30 phút &nbsp;&nbsp;•&nbsp;&nbsp; 🌿 Chúc quý khách ngon miệng và dồi dào sức khỏe</div></div>', unsafe_allow_html=True)

# ---------- Thông tin khách ----------
st.markdown('<div class="phan-thong-tin">📝 Thông tin khách hàng</div>', unsafe_allow_html=True)
loai_don = st.radio("Hình thức", ["Ăn tại quán", "Online mang về"], horizontal=True)
ten = st.text_input("👤 Tên khách")
if loai_don == "Ăn tại quán":
    so_ban = st.text_input("🪑 Số bàn")
    sdt = dia_chi = None
else:
    so_ban = None
    cc1, cc2 = st.columns(2)
    sdt = cc1.text_input("📞 Số điện thoại")
    dia_chi = cc2.text_input("📍 Địa chỉ nhận hàng")

# ---------- Thực đơn ----------
menu = lay_menu()
chon = []   # (id, tên, số lượng, giá, ghi chú)

for loai, icon in NHOM:
    mon_loai = [m for m in menu if m["loai"] == loai]
    if not mon_loai:
        continue
    st.markdown(f'<div class="tieude">{icon} {loai}</div>', unsafe_allow_html=True)

    for i in range(0, len(mon_loai), 4):
        cols = st.columns(4)
        for j, (col, m) in enumerate(zip(cols, mon_loai[i:i + 4])):
            xuat_xu, huong_vi, nguyen_lieu, goi_y = THONG_TIN.get(m["ten"], MAC_DINH)
            if m["hinh"] and os.path.isfile(m["hinh"]):
                hinh = f'<img src="data:image/jpeg;base64,{anh_b64(m["hinh"], 500)}">'
            else:
                hinh = '<div style="font-size:4rem;text-align:center;padding-top:70px">🍽️</div>'
            col.markdown(
                f'<div class="mon-card" style="animation-delay:{j * 0.12}s">'
                f'<div class="khung" tabindex="0">{hinh}'
                f'<span class="tag">{loai}</span><span class="goi-y">👆 Xem chi tiết</span>'
                f'<div class="info"><div class="ten-info">{m["ten"]}</div>'
                f'<div>📍 <b>Nguồn gốc:</b> {xuat_xu}</div>'
                f'<div>👅 <b>Hương vị:</b> {huong_vi}</div>'
                f'<div>🥣 <b>Nguyên liệu:</b> {nguyen_lieu}</div>'
                f'<div>💡 <b>Gợi ý:</b> {goi_y}</div></div></div>'
                f'<span class="ten">{m["ten"]}</span><span class="gia">{m["gia"]:,} đ</span></div>',
                unsafe_allow_html=True)

            sl = col.number_input("🛒 Số lượng", 0, 20, 0, key=f"sl_{m['id']}")
            ghi_chu = ""
            if sl > 0:
                nhanh = col.multiselect("⚡ Ghi chú nhanh", GHI_CHU_NHANH.get(loai, []), key=f"gn_{m['id']}")
                them = col.text_input("📝 Ghi chú thêm", key=f"gc_{m['id']}", max_chars=80,
                                      placeholder="VD: nhiều rau, cắt đôi...").strip()
                ghi_chu = ", ".join(nhanh + ([them] if them else []))
                chon.append((m["id"], m["ten"], sl, m["gia"], ghi_chu))

# ---------- Giỏ hàng và nút đặt ----------
st.markdown('<div class="tieude">🧾 Đơn của bạn</div>', unsafe_allow_html=True)
st.markdown(html_gio(chon), unsafe_allow_html=True)
st.write("")

if st.button("🍽️ ĐẶT MÓN NGAY"):
    if not ten.strip() or not chon:
        st.error("Vui lòng nhập tên và chọn ít nhất 1 món")
    elif loai_don == "Ăn tại quán" and not so_ban.strip():
        st.error("Vui lòng nhập số bàn")
    elif loai_don == "Online mang về" and not (sdt.strip() and dia_chi.strip()):
        st.error("Vui lòng nhập số điện thoại và địa chỉ")
    else:
        gio_hang = [(mid, sl, gia, gc) for mid, _, sl, gia, gc in chon]
        don_id = tao_don(ten.strip(), loai_don, gio_hang, so_ban, sdt, dia_chi)
        st.session_state.tt_don_id = don_id
     
       
# =====================================================================
# ---------- THANH TOÁN + HÓA ĐƠN EXCEL (chỉ hiện sau khi đã đặt món) ----------
d = lay_don(st.session_state.tt_don_id) if "tt_don_id" in st.session_state else None
if d:
    st.markdown('<div class="tieude">🧾 Thanh toán </div>', unsafe_allow_html=True)
    chi_tiet = lay_chi_tiet_don(d["id"])
    da_tt = bool(d["da_thanh_toan"])

    dong_mon = ""
    for r in chi_tiet:
        gc = f' <small>📝 {esc(r["ghi_chu"])}</small>' if r["ghi_chu"] else ""
        dong_mon += f'<div>• {esc(r["ten"])} × {r["so_luong"]} = <b>{r["so_luong"] * r["don_gia"]:,} đ</b>{gc}</div>'
    nhan = '<span class="tt-tag da">✅ Đã thanh toán</span>' if da_tt else '<span class="tt-tag chua">⏳ Chưa thanh toán</span>'
    st.markdown(
        f'<div class="tt-box"><b>Đơn #{d["id"]}</b> · {esc(d["ten_khach"])} · {esc(d["loai_don"])} &nbsp; {nhan}<br>'
        f'{dong_mon}<div style="text-align:right;font-size:1.3rem;margin-top:6px">Tổng cộng: <b>{d["tong_tien"]:,} đ</b></div></div>',
        unsafe_allow_html=True)

    if d["trang_thai"] == "Đã hủy":
        st.error("Đơn này đã bị hủy nên không thể thanh toán.")

    elif not da_tt:
        st.markdown('<div class="ghi-chu-nho">Bước 1: chọn hình thức thanh toán. Bước 2: bấm xác nhận thanh toán. Bước 3: tải hóa đơn Excel.</div>', unsafe_allow_html=True)

        pt = st.radio("Chọn hình thức thanh toán",
                      ["💵 Tiền mặt tại quầy", "🏦 Chuyển khoản ngân hàng"],
                      index=None)

        if pt is None:
            st.info("Vui lòng chọn một hình thức thanh toán để tiếp tục.")
        else:
            if pt == "🏦 Chuyển khoản ngân hàng":
                noi_dung = f"DON{d['id']}"
                url_qr = (f"https://img.vietqr.io/image/{TAI_KHOAN['bin']}-{TAI_KHOAN['so_tk']}-compact2.png"
                          f"?amount={d['tong_tien']}&addInfo={noi_dung}&accountName={TAI_KHOAN['ten_tk'].replace(' ', '%20')}")
                q1, q2 = st.columns([1, 2])
                q1.image(url_qr, caption="Quét mã để chuyển khoản")
                q2.markdown(
                    f'<div class="tt-box">🏦 Số tài khoản: <b>{TAI_KHOAN["so_tk"]}</b><br>👤 Chủ tài khoản: <b>{TAI_KHOAN["ten_tk"]}</b><br>'
                    f'💰 Số tiền: <b>{d["tong_tien"]:,} đ</b><br>📝 Nội dung: <b>{noi_dung}</b></div>',
                    unsafe_allow_html=True)
            else:
                st.markdown(
                    f'<div class="tt-box">💵 Quý khách thanh toán tiền mặt tại quầy.<br>💰 Số tiền cần thanh toán: <b>{d["tong_tien"]:,} đ</b></div>',
                    unsafe_allow_html=True)

            if st.button("✅ XÁC NHẬN THANH TOÁN", key="xn_tt"):
                thanh_toan_don(d["id"], pt.split(" ", 1)[1])
                st.session_state.vua_thanh_toan = True
                st.rerun()

    else:
        if st.session_state.pop("vua_thanh_toan", False):
            st.balloons()
        st.success(f"Đơn đã thanh toán bằng {d['phuong_thuc']} lúc {d['thoi_gian_tt']}")
        file_xlsx = tao_hoa_don_excel(d, chi_tiet, QUAN, TAI_KHOAN)
        st.download_button(
            "📥 TẢI HÓA ĐƠN EXCEL (.xlsx)",
            data=file_xlsx,
            file_name=f"hoa_don_HD{d['id']:06d}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        st.markdown('<div class="ghi-chu-nho">File gồm 2 sheet: <b>Hóa đơn</b> và <b>Chi tiết thanh toán</b>.</div>', unsafe_allow_html=True)
# =====================================================================
# =====================================================================

# ---------- Giỏ hàng nhỏ ở thanh bên ----------
with st.sidebar:
    st.markdown("### 🛒 Giỏ hàng")
    st.markdown(html_gio(chon), unsafe_allow_html=True)