import html
from datetime import datetime
import streamlit as st
from database import get_conn
from giao_dien import ap_dung_giao_dien

# ================== CẤU HÌNH ==================
MAT_KHAU = "dangkhoa123"          # đổi mật khẩu ở đây
TRANG_THAI = ["Chờ xử lý", "Đang chế biến", "Hoàn thành", "Đã hủy"]
ICON_TT = {"Chờ xử lý": "🕒", "Đang chế biến": "🔥", "Hoàn thành": "✅", "Đã hủy": "❌"}
CLASS_TT = {"Chờ xử lý": "cho", "Đang chế biến": "dang", "Hoàn thành": "xong", "Đã hủy": "huy"}
# ==============================================

ap_dung_giao_dien()
esc = html.escape

st.markdown("""
<style>
@keyframes popIn  { 0%{opacity:0; transform:scale(.6)} 100%{opacity:1; transform:scale(1)} }
@keyframes fadeUp { 0%{opacity:0; transform:translateY(30px)} 100%{opacity:1; transform:translateY(0)} }
@keyframes glow   { 0%,100%{text-shadow:0 0 10px #ffd54f, 0 3px 12px rgba(0,0,0,.5)} 50%{text-shadow:0 0 28px #ffeb3b, 0 3px 12px rgba(0,0,0,.5)} }
@keyframes floaty { 0%,100%{transform:translateY(0) rotate(-6deg)} 50%{transform:translateY(-12px) rotate(6deg)} }
@keyframes lac    { 0%,100%{transform:rotate(-14deg)} 50%{transform:rotate(14deg)} }
@keyframes chayMau{ 0%{background-position:0% 0} 100%{background-position:200% 0} }
@keyframes vienSang{ 0%,100%{box-shadow:0 0 12px #ffca28} 50%{box-shadow:0 0 34px #ffeb3b} }
@keyframes rung   { 0%,100%{transform:translateX(0)} 10%,30%,50%,70%,90%{transform:translateX(-5px)} 20%,40%,60%,80%{transform:translateX(5px)} }
@keyframes lon    { from{width:0} }
@keyframes nhay   { 0%,100%{opacity:1} 50%{opacity:.55} }

.hero-ql { position:relative; z-index:1; text-align:center; padding:34px 20px; border-radius:22px; margin-bottom:16px;
    background:linear-gradient(120deg, #bf360c, #ff6f00, #ffb300); border:2px solid rgba(255,213,79,.7); box-shadow:0 12px 30px rgba(0,0,0,.45); }
.hero-ql h1 { margin:0; font-size:2.8rem; color:#fff; animation: popIn .9s ease both, glow 3s ease-in-out infinite 1s; }
.hero-ql p { margin:8px 0 0; color:#fff3e0; font-style:italic; font-size:1.1rem; }
.bay { display:inline-block; animation: floaty 3s ease-in-out infinite; }

/* ===== Màn hình đăng nhập ===== */
.khoa { position:relative; z-index:1; text-align:center; padding:36px 20px 20px; }
.o-khoa { font-size:5rem; display:inline-block; animation: lac 2.4s ease-in-out infinite; transform-origin:top center; }
.khoa h1 { color:#fff; margin:6px 0; animation: glow 3s ease-in-out infinite; }
.khoa p { color:#ffe0b2; font-size:1.1rem; }
[data-testid="stForm"] { background:rgba(40,8,8,.7); border:2px solid #ffca28; border-radius:20px; padding:24px; animation: vienSang 2.5s ease-in-out infinite; }
[data-testid="stFormSubmitButton"] > button {
    position:relative; overflow:hidden; border-radius:60px; padding:.7rem 2.4rem; width:100%;
    background:linear-gradient(135deg, #ffd600, #ff6d00); border:3px solid #fff3e0; box-shadow:0 8px 20px rgba(0,0,0,.45); transition:transform .25s, box-shadow .25s; }
[data-testid="stFormSubmitButton"] > button p { color:#4e0d0d !important; font-weight:900; font-size:1.25rem; }
[data-testid="stFormSubmitButton"] > button:hover { transform:translateY(-4px) scale(1.04); box-shadow:0 14px 28px rgba(0,0,0,.6); }

/* ===== Thẻ thống kê ===== */
.stat { position:relative; z-index:1; border-radius:20px; padding:20px 16px; text-align:center; color:#fff; overflow:hidden;
    box-shadow:0 10px 24px rgba(0,0,0,.4); border:2px solid rgba(255,255,255,.35); animation: fadeUp .8s ease both; transition:transform .3s, box-shadow .3s; }
.stat:hover { transform:translateY(-8px) scale(1.04); box-shadow:0 18px 34px rgba(0,0,0,.55); }
.stat .ic { font-size:2.6rem; display:inline-block; animation: floaty 3s ease-in-out infinite; }
.stat .so { font-size:2.1rem; font-weight:900; margin:4px 0 0; text-shadow:0 2px 10px rgba(0,0,0,.4); }
.stat .nhan { font-size:1rem; font-weight:700; opacity:.95; }
.s1 { background:linear-gradient(135deg, #ff6f00, #ff8f00); }
.s2 { background:linear-gradient(135deg, #d50000, #ff5252); }
.s3 { background:linear-gradient(135deg, #2e7d32, #66bb6a); }
.s4 { background:linear-gradient(135deg, #6a1b9a, #ab47bc); }
.s2.canh-bao { animation: fadeUp .8s ease both, vienSang 1.6s ease-in-out infinite 1s; }

.chuong { position:relative; z-index:1; text-align:center; background:rgba(213,0,0,.85); color:#fff; font-weight:800; font-size:1.15rem;
    border:2px solid #ffeb3b; border-radius:14px; padding:12px; margin:16px 0; animation: rung .8s ease 1, nhay 1.4s infinite 1s; }

/* ===== Tab ===== */
button[data-baseweb="tab"] p { color:#ffe0b2 !important; font-weight:800; font-size:1.15rem; }
button[data-baseweb="tab"][aria-selected="true"] p { color:#ffeb3b !important; text-shadow:0 0 12px rgba(255,235,59,.7); }
[data-baseweb="tab-highlight"] { background:#ffd54f !important; height:4px !important; border-radius:4px; }
[data-baseweb="tab-border"] { background:rgba(255,213,79,.3) !important; }

/* ===== Đơn hàng ===== */
[data-testid="stExpander"] { border:none !important; background:transparent !important; }
[data-testid="stExpander"] details { background:rgba(40,8,8,.78); border:2px solid #ffca28 !important; border-radius:14px; margin-bottom:10px; transition:box-shadow .3s; }
[data-testid="stExpander"] details:hover { box-shadow:0 0 22px rgba(255,213,79,.6); }
[data-testid="stExpander"] summary p { color:#ffe082 !important; font-weight:800; font-size:1.05rem; }
[data-testid="stExpander"] summary svg { color:#ffe082 !important; fill:#ffe082 !important; }
[data-testid="stExpander"] .stButton > button { padding:.45rem 1.3rem; animation:none; }
[data-testid="stExpander"] .stButton > button p { font-size:1rem; }
[data-testid="stSidebar"] .stButton > button { padding:.5rem 1rem; animation:none; width:100%; }
[data-testid="stSidebar"] .stButton > button p { font-size:1rem; }

.ct { color:#ffe0b2; line-height:1.6; }
.ct .dong { display:flex; justify-content:space-between; gap:10px; padding:4px 0; border-bottom:1px dashed rgba(255,213,79,.4); }
.ct .dong b { color:#ffd54f; white-space:nowrap; }
.ct .tong { text-align:right; padding-top:8px; font-weight:800; font-size:1.1rem; }
.ct .tong b { color:#ffeb3b; font-size:1.4rem; }
.ct .thongtin { margin-bottom:8px; }
.badge { display:inline-block; padding:3px 14px; border-radius:20px; font-weight:800; font-size:.85rem; color:#fff; }
.badge.cho  { background:#ff8f00; }
.badge.dang { background:#1976d2; animation: nhay 1.2s infinite; }
.badge.xong { background:#2e7d32; }
.badge.huy  { background:#c62828; }

/* ===== Biểu đồ thanh chạy ===== */
.bar-box { position:relative; z-index:1; background:rgba(40,8,8,.78); border:2px solid #ffca28; border-radius:16px; padding:14px 18px; }
.bar-row { display:flex; align-items:center; gap:10px; margin:9px 0; }
.bar-nhan { width:130px; color:#ffe0b2; font-weight:700; font-size:.95rem; flex:none; }
.bar-nen { flex:1; height:22px; background:rgba(255,255,255,.12); border-radius:20px; overflow:hidden; }
.bar { height:100%; border-radius:20px; background:linear-gradient(90deg, #ffd600, #ff6d00, #d50000, #ffd600); background-size:200% 100%;
    animation: lon 1.2s ease both, chayMau 3s linear infinite; }
.bar-so { color:#ffeb3b; min-width:92px; text-align:right; font-size:.95rem; }

/* ===== Bảng thực đơn ===== */
.bang { position:relative; z-index:1; width:100%; border-collapse:collapse; background:rgba(40,8,8,.78); border-radius:14px; overflow:hidden; border:2px solid #ffca28; }
.bang th { background:linear-gradient(90deg, #ffd600, #ff9100); color:#4e0d0d; padding:10px; text-align:left; }
.bang td { color:#ffe0b2; padding:8px 10px; border-bottom:1px dashed rgba(255,213,79,.3); }
.bang tr:hover td { background:rgba(255,213,79,.12); }

.tieude { position:relative; z-index:1; display:inline-block; margin:22px 0 12px; padding:9px 24px; border-radius:50px; font-weight:900; font-size:1.3rem; color:#4e0d0d;
    background:linear-gradient(90deg, #ffd600, #ff9100, #ffd600); background-size:200% 100%; animation: chayMau 4s linear infinite; box-shadow:0 6px 16px rgba(0,0,0,.4); }
.rong { position:relative; z-index:1; text-align:center; background:rgba(40,8,8,.78); color:#ffe0b2; border:2px dashed #ffca28; border-radius:16px; padding:22px; font-weight:700; }
</style>
""", unsafe_allow_html=True)


# ---------- Hàm làm việc với database ----------
def chay(sql, tham_so=()):
    conn = get_conn()
    rows = conn.execute(sql, tham_so).fetchall()
    conn.close()
    return rows


def ghi(sql, tham_so=()):
    conn = get_conn()
    conn.execute(sql, tham_so)
    conn.commit()
    conn.close()


def doi_trang_thai(don_id, tt):
    ghi("UPDATE don_hang SET trang_thai=? WHERE id=?", (tt, don_id))
    st.session_state.tb = f"Đơn #{don_id} chuyển sang: {tt}"
    st.rerun()


def thanh_bieu_do(rows, don_vi=""):
    if not rows:
        return '<div class="rong">Chưa có dữ liệu</div>'
    cao = max(v for _, v in rows) or 1
    dong = "".join(
        f'<div class="bar-row"><span class="bar-nhan">{esc(str(n))}</span>'
        f'<div class="bar-nen"><div class="bar" style="width:{max(4, int(v * 100 / cao))}%; animation-delay:{i * 0.15}s"></div></div>'
        f'<b class="bar-so">{v:,}{don_vi}</b></div>'
        for i, (n, v) in enumerate(rows))
    return f'<div class="bar-box">{dong}</div>'


# ---------- Đăng nhập ----------
if "da_dang_nhap" not in st.session_state:
    st.session_state.da_dang_nhap = False

if not st.session_state.da_dang_nhap:
    st.markdown('<div class="khoa"><div class="o-khoa">🔐</div><h1>Khu vực chủ quán</h1>'
                '<p>Nhập mật khẩu để quản lý đơn hàng, thực đơn và doanh thu</p></div>', unsafe_allow_html=True)
    _, giua, _ = st.columns([1, 2, 1])
    with giua:
        with st.form("dang_nhap"):
            mk = st.text_input("🔑 Mật khẩu chủ quán", type="password")
            ok = st.form_submit_button("🔓 ĐĂNG NHẬP")
        if ok:
            if mk == MAT_KHAU:
                st.session_state.da_dang_nhap = True
                st.rerun()
            else:
                st.error("❌ Sai mật khẩu, vui lòng thử lại")
    st.stop()

# ---------- Thanh bên ----------
with st.sidebar:
    st.markdown("### 👨‍🍳 Chủ quán")
    st.markdown(f"📅 {datetime.now().strftime('%d/%m/%Y')}")
    if st.button("🔄 Làm mới dữ liệu"):
        st.rerun()
    if st.button("🚪 Đăng xuất"):
        st.session_state.da_dang_nhap = False
        st.rerun()

if "tb" in st.session_state:
    st.toast(st.session_state.pop("tb"), icon="✅")

# ---------- Tiêu đề ----------
st.markdown('<div class="hero-ql"><h1><span class="bay">👨‍🍳</span> Bảng điều khiển chủ quán</h1>'
            '<p>Theo dõi đơn hàng, thực đơn và doanh thu ngay trong một màn hình</p></div>', unsafe_allow_html=True)

# ---------- Thẻ thống kê ----------
so_don = chay("SELECT COUNT(*) FROM don_hang")[0][0]
cho_xu_ly = chay("SELECT COUNT(*) FROM don_hang WHERE trang_thai='Chờ xử lý'")[0][0]
doanh_thu = chay("SELECT COALESCE(SUM(tong_tien),0) FROM don_hang WHERE trang_thai='Hoàn thành'")[0][0]
mon_ban = chay("SELECT COUNT(*) FROM mon_an WHERE con_ban=1")[0][0]

k1, k2, k3, k4 = st.columns(4)
k1.markdown(f'<div class="stat s1"><div class="ic">📦</div><div class="so">{so_don}</div><div class="nhan">Tổng số đơn</div></div>', unsafe_allow_html=True)
k2.markdown(f'<div class="stat s2{" canh-bao" if cho_xu_ly else ""}"><div class="ic">🕒</div><div class="so">{cho_xu_ly}</div><div class="nhan">Đơn chờ xử lý</div></div>', unsafe_allow_html=True)
k3.markdown(f'<div class="stat s3"><div class="ic">💰</div><div class="so">{doanh_thu:,} đ</div><div class="nhan">Doanh thu (đơn hoàn thành)</div></div>', unsafe_allow_html=True)
k4.markdown(f'<div class="stat s4"><div class="ic">🍽️</div><div class="so">{mon_ban}</div><div class="nhan">Món đang bán</div></div>', unsafe_allow_html=True)

if cho_xu_ly:
    st.markdown(f'<div class="chuong">🔔 Có {cho_xu_ly} đơn mới đang chờ xử lý, vào tab Đơn hàng để nhận đơn!</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📋 Đơn hàng", "🍽️ Thực đơn", "📊 Thống kê", "📦 Kho nguyên liệu", "👥 Khách hàng"])

# ================== TAB 1: ĐƠN HÀNG ==================
from quan_ly import don_hang

with tab1:
    don_hang.hien_thi()

# ================== TAB 2: THỰC ĐƠN ==================
from quan_ly import thuc_don

with tab2:
    thuc_don.hien_thi()

# ================== TAB 3: THỐNG KÊ ==================
with tab3:
    import plotly.express as px

    s1, s2 = st.columns(2)

    # 1. BIỂU ĐỒ ĐƯỜNG - DOANH THU 7 NGÀY
    with s1:
        st.markdown('<div class="tieude">💰 Doanh thu 7 ngày gần nhất</div>', unsafe_allow_html=True)

        ngay = chay("""
            SELECT date(thoi_gian) AS d, SUM(tong_tien) AS t
            FROM don_hang
            WHERE trang_thai='Hoàn thành'
            GROUP BY d
            ORDER BY d DESC LIMIT 7
        """)

        du_lieu = [
            {"Ngày": f'{r["d"][8:10]}/{r["d"][5:7]}', "Doanh thu": r["t"]}
            for r in reversed(ngay)
        ]

        if du_lieu:
            fig = px.line(
                du_lieu,
                x="Ngày",
                y="Doanh thu",
                markers=True,
                text="Doanh thu"
            )
            fig.update_traces(line=dict(width=3), texttemplate="%{y:,.0f} đ")
            fig.update_layout(
                height=350,
                margin=dict(l=20, r=20, t=30, b=20),
                yaxis_title="Doanh thu (VNĐ)",
                xaxis_title="Ngày"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu doanh thu.")

    # 2. BIỂU ĐỒ TRÒN - TOP 5 MÓN BÁN CHẠY
    with s2:
        st.markdown('<div class="tieude">🏆 Top 5 món bán chạy</div>', unsafe_allow_html=True)

        top = chay("""
            SELECT m.ten AS ten, SUM(c.so_luong) AS sl
            FROM chi_tiet_don c
            JOIN mon_an m ON m.id=c.mon_id
            JOIN don_hang d ON d.id=c.don_id
            WHERE d.trang_thai!='Đã hủy'
            GROUP BY m.id
            ORDER BY sl DESC LIMIT 5
        """)

        if top:
            fig = px.pie(
                values=[r["sl"] for r in top],
                names=[r["ten"] for r in top],
                hole=0.4
            )
            fig.update_layout(height=350, margin=dict(l=20, r=20, t=30, b=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu món bán.")

    s3, s4 = st.columns(2)

    # 3. BIỂU ĐỒ CỘT - DOANH THU THEO NHÓM MÓN
    with s3:
        st.markdown('<div class="tieude">🍱 Doanh thu theo nhóm món</div>', unsafe_allow_html=True)

        nhom = chay("""
            SELECT m.loai AS loai, SUM(c.so_luong * c.don_gia) AS t
            FROM chi_tiet_don c
            JOIN mon_an m ON m.id=c.mon_id
            JOIN don_hang d ON d.id=c.don_id
            WHERE d.trang_thai='Hoàn thành'
            GROUP BY m.loai
            ORDER BY t DESC
        """)

        if nhom:
            fig = px.bar(
                x=[r["loai"] for r in nhom],
                y=[r["t"] for r in nhom],
                text=[f'{r["t"]:,.0f} đ' for r in nhom]
            )
            fig.update_layout(
                height=350,
                xaxis_title="Nhóm món",
                yaxis_title="Doanh thu (VNĐ)",
                margin=dict(l=20, r=20, t=30, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu doanh thu theo nhóm.")

    # 4. BIỂU ĐỒ TRÒN - ĂN TẠI QUÁN VÀ ONLINE
    with s4:
        st.markdown('<div class="tieude">🛵 Ăn tại quán và Online</div>', unsafe_allow_html=True)

        loai = chay("""
            SELECT loai_don, COUNT(*) AS n
            FROM don_hang
            WHERE trang_thai!='Đã hủy'
            GROUP BY loai_don
        """)

        if loai:
            fig = px.pie(
                values=[r["n"] for r in loai],
                names=[r["loai_don"] for r in loai],
                hole=0.4
            )
            fig.update_layout(height=350, margin=dict(l=20, r=20, t=30, b=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu đơn hàng.")

    st.caption("Doanh thu chỉ tính các đơn ở trạng thái Hoàn thành.")
# ================== TAB 4: KHO NGUYÊN LIỆU ==================
from quan_ly import kho

with tab4:
    kho.hien_thi()


# ================== TAB 5: KHÁCH HÀNG ==================
from quan_ly import khach

with tab5:
    khach.hien_thi()