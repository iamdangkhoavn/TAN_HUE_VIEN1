import os, io, glob, base64, html
import streamlit as st
import folium
from streamlit_folium import st_folium
from PIL import Image
from database import (lay_menu, lay_don, lay_don_theo_ma, lay_chi_tiet_don,
                      thanh_toan_don, lay_chi_nhanh)

# ================== THÔNG TIN QUÁN (SỬA Ở ĐÂY) ==================
TEN_QUAN    = " TÂN HUÊ VIÊN "
SLOGAN      = "Ngon như nhà làm · Ấm lòng mỗi bữa ăn"
HOTLINE     = "0857646406"
DIA_CHI     = "153 Quốc lộ 1A, ấp Phụng Hiệp, xã An Ninh, TP. Cần Thơ (địa chỉ cũ: xã An Hiệp, huyện Châu Thành, tỉnh Sóc Trăng)"
GIO_MO_CUA  = "06:30 – 22:00 (Thứ 2 – Chủ nhật)"
EMAIL       = "tanhuevien@gmail.com"
FANPAGE     = "facebook.com/tanhuevien"
LOI_CHUC    = "Chúc quý khách luôn dồi dào sức khỏe, bình an và ngon miệng! 🌿"
MON_NOI_BAT = ["Phở bò", "Cơm tấm sườn", "Bún bò Huế", "Trà đào"]
BANNER      = "images/banner.jpg"
NGAN_HANG_BIN = "970436"          # mã ngân hàng (970436 là Vietcombank)
SO_TAI_KHOAN  = "0123456789"      # đổi thành số tài khoản của quán
TEN_TAI_KHOAN = "TAN HUE VIEN"    # tên chủ tài khoản, viết hoa không dấu
CHU_CHAY = [
    "🎉 Chào mừng quý khách đến với " + TEN_QUAN,
    "🍜 Nước dùng ninh xương 12 tiếng, đậm đà chuẩn vị",
    "🛵 Giao hàng nhanh trong 30 phút – Hotline " + HOTLINE,
    "💚 Nguyên liệu tươi mỗi ngày, vệ sinh an toàn thực phẩm",
]
# =================================================================

esc = html.escape


@st.cache_data
def anh_b64(path, rong=500):
    """Đọc ảnh, thu nhỏ cho nhẹ rồi mã hóa để nhúng vào HTML."""
    img = Image.open(path).convert("RGB")
    h = int(img.height * rong / img.width)
    img = img.resize((rong, h))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=80)
    return base64.b64encode(buf.getvalue()).decode()


def tim_trang(tu_khoa):
    """Tự tìm file trong view/ theo từ khóa trong tên file."""
    for f in sorted(glob.glob("view/*.py")):
        if tu_khoa in f.lower():
            return f.replace("\\", "/")
    return None


def tao_hoa_don(d, chi_tiet):
    """Tạo hóa đơn dạng HTML để hiển thị và tải về."""
    dong = "".join(
        f"<tr><td>{esc(r['ten'])}</td><td style='text-align:center'>{r['so_luong']}</td>"
        f"<td style='text-align:right'>{r['don_gia']:,}đ</td>"
        f"<td style='text-align:right'>{r['so_luong'] * r['don_gia']:,}đ</td></tr>"
        for r in chi_tiet)
    if d["loai_don"] == "Ăn tại quán":
        noi = f"Bàn: {esc(str(d['so_ban'] or ''))}"
    else:
        noi = f"ĐT: {esc(d['sdt'] or '')} - {esc(d['dia_chi'] or '')}"
    return f"""<html><head><meta charset="utf-8"><style>
      body {{ font-family: Arial; width: 380px; margin: 20px auto; color:#222; }}
      h2, p {{ text-align:center; margin:4px; }}
      table {{ width:100%; border-collapse:collapse; margin-top:10px; }}
      th, td {{ border-bottom:1px dashed #999; padding:5px 3px; font-size:14px; }}
      .tong {{ text-align:right; font-size:18px; font-weight:bold; margin-top:10px; }}
      .stamp {{ text-align:center; margin-top:12px; color:#2e7d32; font-weight:bold; font-size:20px;
               border:3px solid #2e7d32; border-radius:8px; padding:6px; }}
    </style></head><body>
      <h2>🍜 {esc(TEN_QUAN.strip())}</h2>
      <p>{esc(DIA_CHI.split('(')[0].strip())}</p>
      <p>Hotline: {HOTLINE}</p>
      <hr>
      <p><b>HÓA ĐƠN #{d['id']}</b></p>
      <p>{esc(str(d['thoi_gian']))} - {esc(d['loai_don'])}</p>
      <p>Khách: {esc(d['ten_khach'])} - {noi}</p>
      <table><tr><th align='left'>Món</th><th>SL</th><th align='right'>Đơn giá</th><th align='right'>Thành tiền</th></tr>{dong}</table>
      <div class="tong">TỔNG: {d['tong_tien']:,}đ</div>
      <p>Hình thức: {esc(d['phuong_thuc'] or '')}</p>
      <p>Thanh toán lúc: {esc(str(d['thoi_gian_tt'] or ''))}</p>
      <div class="stamp">✔ ĐÃ THANH TOÁN</div>
      <p style="margin-top:12px">Cảm ơn quý khách, hẹn gặp lại!</p>
    </body></html>"""


# ======================= GIAO DIỆN (CSS) =======================
st.markdown("""
<style>
/* ===== Nền toàn trang chuyển màu ===== */
@keyframes bgMove { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }
[data-testid="stAppViewContainer"], .stApp {
    background: linear-gradient(-45deg, #7f0000, #b71c1c, #e65100, #ff8f00, #b71c1c, #4e0d0d);
    background-size: 400% 400%; animation: bgMove 16s ease infinite;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; max-width: 1250px; }
h2, h3 { color: #fff3e0 !important; text-shadow: 0 2px 8px rgba(0,0,0,.4); }

/* ===== Icon món ăn bay lơ lửng khắp nền ===== */
@keyframes rise { 0%{transform:translateY(0) rotate(0deg); opacity:0} 10%{opacity:.45} 90%{opacity:.45} 100%{transform:translateY(-115vh) rotate(360deg); opacity:0} }
.fall { position: fixed; bottom: -70px; font-size: 2.2rem; z-index: 0; pointer-events: none; animation: rise linear infinite; }

/* ===== Hero ===== */
@keyframes kenburns { 0%{background-size:100% auto; background-position:50% 40%} 100%{background-size:118% auto; background-position:50% 60%} }
@keyframes popIn  { 0%{opacity:0; transform:scale(.6)} 100%{opacity:1; transform:scale(1)} }
@keyframes fadeUp { 0%{opacity:0; transform:translateY(30px)} 100%{opacity:1; transform:translateY(0)} }
@keyframes floaty { 0%,100%{transform:translateY(0) rotate(-6deg)} 50%{transform:translateY(-14px) rotate(6deg)} }
@keyframes glow   { 0%,100%{text-shadow:0 0 10px #ffd54f, 0 3px 12px rgba(0,0,0,.5)} 50%{text-shadow:0 0 28px #ffeb3b, 0 3px 12px rgba(0,0,0,.5)} }
.hero { position: relative; z-index: 1; text-align: center; color: #fff; padding: 70px 24px; border-radius: 22px; margin-bottom: 18px; box-shadow: 0 12px 34px rgba(0,0,0,.45); border: 2px solid rgba(255,213,79,.6); overflow: hidden; }
.hero.co-anh { animation: kenburns 18s ease-in-out infinite alternate; }
.hero.khong-anh { background: linear-gradient(120deg, #bf360c, #ff6f00, #ffb300); }
.hero h1 { font-size: 3.4rem; margin: 0; color: #fff; animation: popIn 1s ease both, glow 3s ease-in-out infinite 1s; }
.hero p { font-size: 1.3rem; margin: 10px 0 0; color: #fff3e0; font-style: italic; animation: fadeUp 1.2s ease .4s both; text-shadow: 0 2px 8px rgba(0,0,0,.6); }
.bay { display: inline-block; animation: floaty 3s ease-in-out infinite; }

/* ===== Chữ chạy ngang ===== */
@keyframes chay { 0%{transform:translateX(0)} 100%{transform:translateX(-100%)} }
.marquee { position: relative; z-index: 1; background: rgba(40,8,8,.85); color: #ffe082; border-radius: 14px; overflow: hidden; white-space: nowrap; padding: 13px 0; margin-bottom: 22px; border: 1px solid rgba(255,213,79,.5); }
.marquee-track { display: inline-block; padding-left: 100%; animation: chay 32s linear infinite; font-size: 1.1rem; font-weight: 700; }
.marquee:hover .marquee-track { animation-play-state: paused; }

/* ===== Thẻ thông tin ===== */
@keyframes pulse { 0%{box-shadow:0 0 0 0 rgba(255,193,7,.7)} 70%{box-shadow:0 0 0 18px rgba(255,193,7,0)} 100%{box-shadow:0 0 0 0 rgba(255,193,7,0)} }
.card { position: relative; z-index: 1; background: linear-gradient(145deg, #fff8e1, #ffe0b2); border: 2px solid #ffb300; border-radius: 16px; padding: 22px 16px; text-align: center; height: 100%; animation: fadeUp .9s ease both; transition: transform .3s, box-shadow .3s; }
.card:hover { transform: translateY(-10px) scale(1.03); box-shadow: 0 16px 30px rgba(0,0,0,.4); }
.card h4 { margin: 0 0 8px; color: #b71c1c; font-size: 1.2rem; }
.card p { margin: 0; color: #3e2723; font-size: 1.02rem; }
.card.hot { animation: fadeUp .9s ease both, pulse 2s infinite 1s; }

/* ===== Nút bấm HTML (gọi ngay) ===== */
@keyframes shine { 0%{left:-80%} 100%{left:130%} }
@keyframes wiggle { 0%,90%,100%{transform:rotate(0)} 92%{transform:rotate(-8deg)} 94%{transform:rotate(8deg)} 96%{transform:rotate(-8deg)} 98%{transform:rotate(8deg)} }
a.nut { position: relative; display: inline-block; margin-top: 12px; padding: 10px 26px; border-radius: 50px; font-weight: 800; text-decoration: none !important; color: #fff !important; background: linear-gradient(135deg, #d50000, #ff6d00); box-shadow: 0 6px 16px rgba(213,0,0,.5); overflow: hidden; transition: transform .25s, box-shadow .25s; animation: wiggle 3s infinite; }
a.nut::before { content: ""; position: absolute; top: 0; left: -80%; width: 50%; height: 100%; background: linear-gradient(120deg, transparent, rgba(255,255,255,.65), transparent); transform: skewX(-20deg); animation: shine 2.6s infinite; }
a.nut:hover { transform: translateY(-4px) scale(1.08); box-shadow: 0 12px 24px rgba(213,0,0,.7); }

/* ===== Nút chuyển trang (st.page_link) ===== */
[data-testid="stPageLink"] a { position: relative; z-index: 1; overflow: hidden; justify-content: center; padding: 18px 10px; border-radius: 60px; background: linear-gradient(135deg, #ffd600, #ff9100); border: 3px solid #fff3e0; box-shadow: 0 8px 20px rgba(0,0,0,.4); transition: transform .25s, box-shadow .25s; animation: pulse 2.4s infinite; }
[data-testid="stPageLink"] a p { color: #4e0d0d !important; font-weight: 900; font-size: 1.25rem; }
[data-testid="stPageLink"] a::before { content: ""; position: absolute; top: 0; left: -80%; width: 50%; height: 100%; background: linear-gradient(120deg, transparent, rgba(255,255,255,.8), transparent); transform: skewX(-20deg); animation: shine 2.8s infinite; }
[data-testid="stPageLink"] a:hover { transform: translateY(-5px) scale(1.05); box-shadow: 0 14px 28px rgba(0,0,0,.55); }
[data-testid="stPageLink"] a:active { transform: scale(.96); }

/* ===== Món nổi bật ===== */
@keyframes bob { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }
.mon { position: relative; z-index: 1; background: #fff8e1; border: 3px solid #ffb300; border-radius: 18px; overflow: hidden; text-align: center; animation: bob 3.5s ease-in-out infinite; transition: transform .3s, box-shadow .3s; }
.mon:hover { transform: scale(1.07) !important; box-shadow: 0 16px 30px rgba(0,0,0,.5); animation-play-state: paused; }
.mon .khung { overflow: hidden; height: 190px; }
.mon img { width: 100%; height: 100%; object-fit: cover; transition: transform .6s; }
.mon:hover img { transform: scale(1.18) rotate(1.5deg); }
.mon b { display: block; color: #b71c1c; font-size: 1.1rem; padding-top: 10px; }
.mon span { display: block; color: #e65100; font-weight: 800; padding-bottom: 12px; }

/* ===== Băng chuyền ảnh toàn thực đơn ===== */
@keyframes bangchuyen { 0%{transform:translateX(0)} 100%{transform:translateX(-50%)} }
.bc { position: relative; z-index: 1; overflow: hidden; border-radius: 18px; background: rgba(40,8,8,.55); padding: 16px 0; border: 2px solid rgba(255,213,79,.5); }
.bc-track { display: flex; gap: 16px; width: max-content; animation: bangchuyen 45s linear infinite; }
.bc:hover .bc-track { animation-play-state: paused; }
.bc-item { position: relative; width: 210px; height: 150px; border-radius: 14px; overflow: hidden; flex: none; border: 3px solid #ffd54f; }
.bc-item img { width: 100%; height: 100%; object-fit: cover; transition: transform .5s; }
.bc-item:hover img { transform: scale(1.2); }
.bc-item div { position: absolute; bottom: 0; left: 0; right: 0; padding: 6px; text-align: center; color: #fff; font-weight: 700; background: linear-gradient(transparent, rgba(0,0,0,.85)); }

/* ===== Lời chúc ===== */
@keyframes vienSang { 0%,100%{box-shadow:0 0 12px #ffca28} 50%{box-shadow:0 0 34px #ffeb3b} }
.wish { position: relative; z-index: 1; text-align: center; background: rgba(40,8,8,.8); color: #ffe082; border: 2px solid #ffca28; border-radius: 16px; padding: 24px; font-size: 1.35rem; font-weight: 700; margin: 28px 0; animation: vienSang 2.5s ease-in-out infinite; }
.footer { position: relative; z-index: 1; text-align: center; color: #ffe0b2; padding: 12px 0 4px; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
/* ===== Giao diện cho mục thanh toán và chi nhánh ===== */
[data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label p { color:#fff3e0 !important; font-weight:700; }
[data-testid="stTextInput"] input { background:#fff8e1 !important; color:#3e2723 !important; font-weight:700; border:2px solid #ffb300 !important; border-radius:12px !important; }
[data-testid="stSelectbox"] div[data-baseweb="select"] > div { background:#fff8e1 !important; border:2px solid #ffb300 !important; border-radius:12px !important; }
[data-testid="stSelectbox"] div[data-baseweb="select"] * { color:#3e2723 !important; font-weight:700; }
[data-testid="stForm"] { background:rgba(40,8,8,.7); border:2px solid #ffca28; border-radius:18px; padding:18px; }
.stButton > button, [data-testid="stFormSubmitButton"] > button, [data-testid="stDownloadButton"] > button {
    position:relative; overflow:hidden; border-radius:60px; padding:.6rem 2rem; background:linear-gradient(135deg,#ffd600,#ff6d00);
    border:3px solid #fff3e0; box-shadow:0 8px 20px rgba(0,0,0,.45); transition:transform .25s, box-shadow .25s; }
.stButton > button p, [data-testid="stFormSubmitButton"] > button p, [data-testid="stDownloadButton"] > button p { color:#4e0d0d !important; font-weight:900; font-size:1.1rem; }
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover, [data-testid="stDownloadButton"] > button:hover { transform:translateY(-4px) scale(1.04); box-shadow:0 14px 28px rgba(0,0,0,.6); }

.cn-card { position:relative; z-index:1; background:linear-gradient(145deg,#fff8e1,#ffe0b2); border:2px solid #ffb300; border-radius:14px; padding:12px 14px; margin-bottom:10px; transition:transform .3s, box-shadow .3s; }
.cn-card:hover { transform:translateX(8px); box-shadow:0 10px 22px rgba(0,0,0,.4); }
.cn-card h4 { margin:0 0 4px; color:#b71c1c; font-size:1.05rem; }
.cn-card p { margin:2px 0; color:#3e2723; font-size:.92rem; }
.cn-card a { display:inline-block; margin-top:6px; padding:5px 16px; border-radius:30px; background:linear-gradient(135deg,#d50000,#ff6d00); color:#fff !important; font-weight:800; text-decoration:none !important; font-size:.9rem; }
.cn-card a:hover { filter:brightness(1.15); }
.tt-box { position:relative; z-index:1; background:rgba(40,8,8,.8); border:2px solid #ffca28; border-radius:16px; padding:16px 20px; color:#ffe0b2; margin:10px 0; }
.tt-box b { color:#ffd54f; }
.tt-tag { display:inline-block; padding:3px 14px; border-radius:20px; font-weight:800; color:#fff; }
.tt-tag.da { background:#2e7d32; }
.tt-tag.chua { background:#ff8f00; }
</style>
""", unsafe_allow_html=True)

# ---------- Icon bay khắp nền ----------
icons = ["🍜", "🥢", "☕", "🍚", "🥖", "🍲", "🧋", "🍮", "🥗", "🍧", "🍤", "🍋"]
bay = "".join(
    f'<span class="fall" style="left:{(i * 8 + 3) % 97}%; animation-duration:{14 + (i * 3) % 11}s; animation-delay:{(i * 2) % 13}s">{ic}</span>'
    for i, ic in enumerate(icons)
)
st.markdown(bay, unsafe_allow_html=True)

# ---------- Hero ----------
if os.path.isfile(BANNER):
    b = anh_b64(BANNER, 1600)
    nen = f"background-image: linear-gradient(rgba(74,36,16,.45), rgba(255,159,104,.30)), url(data:image/jpeg;base64,{b});"
    st.markdown(
        f'<div class="hero co-anh" style="{nen}"><h1><span class="bay">🍜</span> {TEN_QUAN}</h1><p>{SLOGAN}</p></div>',
        unsafe_allow_html=True)
else:
    st.markdown(
        f'<div class="hero khong-anh"><h1><span class="bay">🍜</span> {TEN_QUAN}</h1><p>{SLOGAN}</p></div>',
        unsafe_allow_html=True)

# ---------- Chữ chạy ngang ----------
chay = " &nbsp;&nbsp;&nbsp;•&nbsp;&nbsp;&nbsp; ".join(CHU_CHAY)
st.markdown(f'<div class="marquee"><div class="marquee-track">{chay}</div></div>', unsafe_allow_html=True)

# ---------- Nút chuyển trang ----------
trang_khach = tim_trang("khach")
trang_chu = tim_trang("chu_quan")
n1, n2 = st.columns(2)
with n1:
    if trang_khach:
        st.page_link(trang_khach, label="🛒 ĐẶT MÓN NGAY")
with n2:
    if trang_chu:
        st.page_link(trang_chu, label="👨‍🍳 KHU VỰC CHỦ QUÁN")
st.write("")

# ---------- Thông tin liên hệ ----------
c1, c2, c3 = st.columns(3)
c1.markdown(f'<div class="card hot"><h4>📞 Hotline đặt món</h4><p><b style="font-size:1.3rem">{HOTLINE}</b></p><a class="nut" href="tel:{HOTLINE.replace(" ", "")}">📞 Gọi ngay</a></div>', unsafe_allow_html=True)
c2.markdown(f'<div class="card"><h4>📍 Địa chỉ</h4><p>{DIA_CHI}</p></div>', unsafe_allow_html=True)
c3.markdown(f'<div class="card"><h4>🕒 Giờ mở cửa</h4><p>{GIO_MO_CUA}</p></div>', unsafe_allow_html=True)

# ---------- Món nổi bật ----------
menu = lay_menu()
theo_ten = {m["ten"]: m for m in menu}
st.subheader("⭐ Món được yêu thích")
noi_bat = [theo_ten[t] for t in MON_NOI_BAT if t in theo_ten]
cols = st.columns(len(noi_bat) or 1)
for i, (col, m) in enumerate(zip(cols, noi_bat)):
    if m["hinh"] and os.path.isfile(m["hinh"]):
        img_html = f'<div class="khung"><img src="data:image/jpeg;base64,{anh_b64(m["hinh"], 500)}"></div>'
    else:
        img_html = '<div class="khung" style="font-size:4rem;padding-top:50px">🍽️</div>'
    col.markdown(
        f'<div class="mon" style="animation-delay:{i * 0.4}s">{img_html}<b>{m["ten"]}</b><span>{m["gia"]:,} đ</span></div>',
        unsafe_allow_html=True)

# ---------- Băng chuyền toàn thực đơn ----------
st.subheader("🍽️ Thực đơn của quán")
items = ""
for m in menu:
    if m["hinh"] and os.path.isfile(m["hinh"]):
        items += f'<div class="bc-item"><img src="data:image/jpeg;base64,{anh_b64(m["hinh"], 320)}"><div>{m["ten"]} · {m["gia"]:,}đ</div></div>'
if items:
    st.markdown(f'<div class="bc"><div class="bc-track">{items}{items}</div></div>', unsafe_allow_html=True)

# =====================================================================
# ---------- MỤC 2: HỆ THỐNG CHI NHÁNH + BẢN ĐỒ ----------
st.subheader("📍 Hệ thống chi nhánh")

chi_nhanh = lay_chi_nhanh()
if not chi_nhanh:
    st.info("Chưa có dữ liệu chi nhánh.")
else:
    khu_vuc = ["Tất cả"] + sorted({c["khu_vuc"] for c in chi_nhanh if c["khu_vuc"]})
    b1, b2 = st.columns([1, 2])
    kv = b1.selectbox("📍 Khu vực", khu_vuc)
    tu_khoa = b2.text_input("🔍 Tìm chi nhánh theo tên hoặc địa chỉ").strip().lower()

    ds = [c for c in chi_nhanh
          if (kv == "Tất cả" or c["khu_vuc"] == kv)
          and (not tu_khoa or tu_khoa in f'{c["ten"]} {c["dia_chi"]}'.lower())]

    if not ds:
        st.markdown('<div class="tt-box">😢 Không tìm thấy chi nhánh phù hợp</div>', unsafe_allow_html=True)
    else:
        bando = folium.Map(location=[ds[0]["lat"], ds[0]["lng"]], zoom_start=13, tiles="OpenStreetMap")
        for c in ds:
            popup = (f'<div style="font-family:Arial;min-width:200px"><b style="color:#b71c1c">{esc(c["ten"])}</b><br>'
                     f'📍 {esc(c["dia_chi"])}<br>📞 {esc(c["sdt"] or "")}<br>🕒 {esc(c["gio_mo_cua"] or "")}</div>')
            folium.Marker(
                [c["lat"], c["lng"]],
                popup=folium.Popup(popup, max_width=280),
                tooltip=c["ten"],
                icon=folium.Icon(color="red", icon="cutlery", prefix="glyphicon"),
            ).add_to(bando)
        if len(ds) > 1:
            bando.fit_bounds([[min(c["lat"] for c in ds), min(c["lng"] for c in ds)],
                              [max(c["lat"] for c in ds), max(c["lng"] for c in ds)]], padding=(30, 30))

        m1, m2 = st.columns([3, 2])
        with m1:
            st_folium(bando, height=460, use_container_width=True, returned_objects=[])
        with m2:
            for c in ds:
                chi_duong = f'https://www.google.com/maps/dir/?api=1&destination={c["lat"]},{c["lng"]}'
                st.markdown(
                    f'<div class="cn-card"><h4>🍜 {esc(c["ten"])}</h4>'
                    f'<p>📍 {esc(c["dia_chi"])}</p><p>📞 {esc(c["sdt"] or "")} &nbsp;|&nbsp; 🕒 {esc(c["gio_mo_cua"] or "")}</p>'
                    f'<a href="{chi_duong}" target="_blank">🧭 Chỉ đường</a></div>',
                    unsafe_allow_html=True)
# =====================================================================

# ---------- Lời chúc ----------
st.markdown(f'<div class="wish">💌 {LOI_CHUC}</div>', unsafe_allow_html=True)

# ---------- Chân trang ----------
st.markdown(
    f'<div class="footer">✉️ {EMAIL} &nbsp;|&nbsp; 🌐 {FANPAGE}<br>© 2026 {TEN_QUAN}. Hân hạnh được phục vụ quý khách.</div>',
    unsafe_allow_html=True)
