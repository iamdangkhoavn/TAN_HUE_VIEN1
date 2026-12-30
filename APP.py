import streamlit as st

st.set_page_config(page_title="TÂN HUÊ VIÊN", page_icon="🍜", layout="wide")

# Nạp giao diện: menu trước, màu chung của các trang sau
for ten_file in ("menu.css", "theme.css"):
    with open(ten_file, encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Khai báo 3 nút menu
trang_chu  = st.Page("view/Trang_Chu.py",  title="Trang chủ",       icon="🏠", default=True)
khach_hang = st.Page("view/khach_hang.py", title="Khách hàng",      icon="🛒")
chu_quan   = st.Page("view/chu_quan.py",   title="Quản lý quán ăn", icon="👨‍🍳")

pg = st.navigation([trang_chu, khach_hang, chu_quan])
pg.run()