import io, base64
import streamlit as st
from PIL import Image


@st.cache_data
def anh_b64(path, rong=500):
    """Đọc ảnh, thu nhỏ cho nhẹ rồi mã hóa để nhúng vào HTML."""
    img = Image.open(path).convert("RGB")
    h = int(img.height * rong / img.width)
    img = img.resize((rong, h))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=80)
    return base64.b64encode(buf.getvalue()).decode()


def ap_dung_giao_dien():
    """Nền, ô nhập, nút bấm và icon bay dùng chung cho mọi trang."""
    st.markdown("""
<style>
@keyframes bgMove { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }
@keyframes rise { 0%{transform:translateY(0) rotate(0deg); opacity:0} 10%{opacity:.45} 90%{opacity:.45} 100%{transform:translateY(-115vh) rotate(360deg); opacity:0} }
@keyframes pulse { 0%{box-shadow:0 0 0 0 rgba(255,193,7,.7)} 70%{box-shadow:0 0 0 18px rgba(255,193,7,0)} 100%{box-shadow:0 0 0 0 rgba(255,193,7,0)} }
@keyframes shine { 0%{left:-80%} 100%{left:130%} }

/* Nền toàn trang */
[data-testid="stAppViewContainer"], .stApp {
    background: linear-gradient(-45deg, #7f0000, #b71c1c, #e65100, #ff8f00, #b71c1c, #4e0d0d);
    background-size: 400% 400%; animation: bgMove 16s ease infinite;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; max-width: 1250px; }
h2, h3 { color: #fff3e0 !important; text-shadow: 0 2px 8px rgba(0,0,0,.4); }

/* Icon bay khắp nền */
.fall { position: fixed; bottom: -70px; font-size: 2.2rem; z-index: 0; pointer-events: none; animation: rise linear infinite; }

/* Nhãn và ô nhập liệu */
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label { color: #fff3e0 !important; font-weight: 700; }
[data-testid="stRadio"] label p { color: #fff3e0 !important; font-weight: 700; font-size: 1.05rem; }
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input {
    background: #fff8e1 !important; color: #3e2723 !important; font-weight: 700;
    border: 2px solid #ffb300 !important; border-radius: 12px !important;
}
[data-testid="stTextInput"] input:focus, [data-testid="stNumberInput"] input:focus { box-shadow: 0 0 0 3px rgba(255,213,79,.8) !important; }
[data-testid="stNumberInput"] button { background: #ffb300 !important; color: #4e0d0d !important; border-radius: 10px; }
[data-testid="stNumberInput"] button:hover { background: #ffd54f !important; }

/* Nút bấm (chỉ ngoài thanh bên) */
.stButton > button {
    position: relative; overflow: hidden; border-radius: 60px; padding: .8rem 2.4rem;
    background: linear-gradient(135deg, #ffd600, #ff6d00); border: 3px solid #fff3e0;
    box-shadow: 0 8px 20px rgba(0,0,0,.45); transition: transform .25s, box-shadow .25s; animation: pulse 2.4s infinite;
}
.stButton > button p { color: #4e0d0d !important; font-weight: 900; font-size: 1.3rem; }
.stButton > button::before {
    content: ""; position: absolute; top: 0; left: -80%; width: 50%; height: 100%;
    background: linear-gradient(120deg, transparent, rgba(255,255,255,.85), transparent);
    transform: skewX(-20deg); animation: shine 2.6s infinite;
}
.stButton > button:hover { transform: translateY(-5px) scale(1.06); box-shadow: 0 14px 28px rgba(0,0,0,.6); }
.stButton > button:active { transform: scale(.95); }
</style>
""", unsafe_allow_html=True)

    icons = ["🍜", "🥢", "☕", "🍚", "🥖", "🍲", "🧋", "🍮", "🥗", "🍧", "🍤", "🍋"]
    bay = "".join(
        f'<span class="fall" style="left:{(i * 8 + 3) % 97}%; animation-duration:{14 + (i * 3) % 11}s; animation-delay:{(i * 2) % 13}s">{ic}</span>'
        for i, ic in enumerate(icons))
    st.markdown(bay, unsafe_allow_html=True)