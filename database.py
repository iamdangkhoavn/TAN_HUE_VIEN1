# ===================== TỰ NÂNG CẤP DATABASE =====================
def nang_cap_db():
    """Tạo bảng nếu chưa có rồi tự thêm cột/bảng còn thiếu."""
    init_db()
    conn = get_conn()

    cot = [r["name"] for r in conn.execute("PRAGMA table_info(don_hang)").fetchall()]
    if cot:
        if "phuong_thuc" not in cot:
            conn.execute("ALTER TABLE don_hang ADD COLUMN phuong_thuc TEXT")
        if "da_thanh_toan" not in cot:
            conn.execute("ALTER TABLE don_hang ADD COLUMN da_thanh_toan INTEGER DEFAULT 0")
        if "thoi_gian_tt" not in cot:
            conn.execute("ALTER TABLE don_hang ADD COLUMN thoi_gian_tt TEXT")

    cot_ct = [r["name"] for r in conn.execute("PRAGMA table_info(chi_tiet_don)").fetchall()]
    if cot_ct and "ghi_chu" not in cot_ct:
        conn.execute("ALTER TABLE chi_tiet_don ADD COLUMN ghi_chu TEXT")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chi_nhanh (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten TEXT NOT NULL,
            khu_vuc TEXT,
            dia_chi TEXT NOT NULL,
            sdt TEXT,
            gio_mo_cua TEXT,
            lat REAL NOT NULL,
            lng REAL NOT NULL
        )""")

    if conn.execute("SELECT COUNT(*) FROM chi_nhanh").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO chi_nhanh (ten, khu_vuc, dia_chi, sdt, gio_mo_cua, lat, lng) VALUES (?,?,?,?,?,?,?)",
            [
                ("Tân Huê Viên - Cơ sở chính", "Cần Thơ", "153 Quốc lộ 1A, ấp Phụng Hiệp, xã An Ninh, TP. Cần Thơ", "0857646406", "06:30 – 22:00", 10.0341, 105.7872),
                ("Tân Huê Viên - Chi nhánh 2", "Cần Thơ", "Địa chỉ mẫu, thay bằng địa chỉ thật", "0857646406", "06:30 – 22:00", 10.0452, 105.7469),
                ("Tân Huê Viên - Chi nhánh 3", "Sóc Trăng", "Địa chỉ mẫu, thay bằng địa chỉ thật", "0857646406", "06:30 – 22:00", 9.6026, 105.9739),
                ("Tân Huê Viên - Chi nhánh 4", "Bạc Liêu", "Địa chỉ mẫu, thay bằng địa chỉ thật", "0857646406", "06:30 – 22:00", 9.2941, 105.7216),
            ])

    conn.commit()
    conn.close()


nang_cap_db()
```[cite: 2, 12, 13]
