import sqlite3

DB = "quan_an.db"


def get_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS mon_an (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ten TEXT NOT NULL,
        loai TEXT NOT NULL,          -- 'Món ăn' | 'Đồ uống' | 'Tráng miệng'
        gia INTEGER NOT NULL,
        hinh TEXT,                   -- đường dẫn ảnh
        con_ban INTEGER DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS don_hang (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ten_khach TEXT NOT NULL,
        loai_don TEXT NOT NULL,      -- 'Ăn tại quán' | 'Online mang về'
        so_ban TEXT,                 -- dùng khi ăn tại quán
        sdt TEXT,                    -- dùng khi online
        dia_chi TEXT,
        tong_tien INTEGER DEFAULT 0,
        trang_thai TEXT DEFAULT 'Chờ xử lý',
        thoi_gian TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS chi_tiet_don (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        don_id INTEGER NOT NULL,
        mon_id INTEGER NOT NULL,
        so_luong INTEGER NOT NULL,
        don_gia INTEGER NOT NULL,
        FOREIGN KEY (don_id) REFERENCES don_hang(id),
        FOREIGN KEY (mon_id) REFERENCES mon_an(id)
    );
    """)
    # nạp menu mẫu nếu bảng trống
    if c.execute("SELECT COUNT(*) FROM mon_an").fetchone()[0] == 0:
        menu = [
            ("Phở bò", "Món ăn", 45000), ("Cơm tấm sườn", "Món ăn", 40000),
            ("Bún chả", "Món ăn", 42000), ("Bánh mì thịt", "Món ăn", 25000),
            ("Mì xào hải sản", "Món ăn", 55000), ("Gỏi cuốn", "Món ăn", 30000),
            ("Cơm gà xối mỡ", "Món ăn", 45000), ("Bún bò Huế", "Món ăn", 48000),
            ("Trà đá", "Đồ uống", 5000), ("Cà phê sữa", "Đồ uống", 20000),
            ("Nước cam", "Đồ uống", 25000), ("Trà đào", "Đồ uống", 28000),
            ("Sinh tố bơ", "Đồ uống", 30000), ("Nước dừa", "Đồ uống", 20000),
            ("Trà sữa", "Đồ uống", 30000),
            ("Chè khúc bạch", "Tráng miệng", 25000), ("Bánh flan", "Tráng miệng", 15000),
            ("Kem dừa", "Tráng miệng", 22000),
        ]
        c.executemany("INSERT INTO mon_an (ten, loai, gia) VALUES (?,?,?)", menu)
    conn.commit()
    conn.close()


def lay_menu(chi_con_ban=True):
    conn = get_conn()
    sql = "SELECT * FROM mon_an" + (" WHERE con_ban=1" if chi_con_ban else "")
    rows = conn.execute(sql).fetchall()
    conn.close()
    return rows


def tao_don(ten_khach, loai_don, gio_hang, so_ban=None, sdt=None, dia_chi=None):
    """gio_hang: list of (mon_id, so_luong, don_gia, ghi_chu). Có thể bỏ ghi_chu."""
    tong = sum(it[1] * it[2] for it in gio_hang)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO don_hang (ten_khach, loai_don, so_ban, sdt, dia_chi, tong_tien) VALUES (?,?,?,?,?,?)",
        (ten_khach, loai_don, so_ban, sdt, dia_chi, tong))
    don_id = cur.lastrowid
    cur.executemany(
        "INSERT INTO chi_tiet_don (don_id, mon_id, so_luong, don_gia, ghi_chu) VALUES (?,?,?,?,?)",
        [(don_id, it[0], it[1], it[2], (it[3] if len(it) > 3 else "") or None) for it in gio_hang])
    conn.commit()
    conn.close()
    return don_id


def lay_don_hang():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM don_hang ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def cap_nhat_trang_thai(don_id, trang_thai):
    conn = get_conn()
    conn.execute("UPDATE don_hang SET trang_thai=? WHERE id=?", (trang_thai, don_id))
    conn.commit()
    conn.close()


def doanh_thu():
    conn = get_conn()
    r = conn.execute("SELECT COALESCE(SUM(tong_tien),0) FROM don_hang WHERE trang_thai='Hoàn thành'").fetchone()[0]
    conn.close()
    return r


# ===================== THANH TOÁN =====================
def lay_don(don_id):
    conn = get_conn()
    d = conn.execute("SELECT * FROM don_hang WHERE id=?", (don_id,)).fetchone()
    conn.close()
    return d


def lay_don_theo_ma(don_id, ten_khach):
    """Chỉ trả về đơn khi mã đơn và tên khách khớp nhau."""
    d = lay_don(don_id)
    if d and d["ten_khach"].strip().lower() == ten_khach.strip().lower():
        return d
    return None


def lay_chi_tiet_don(don_id):
    conn = get_conn()
    rows = conn.execute("""
        SELECT m.ten, m.loai, c.so_luong, c.don_gia, c.ghi_chu
        FROM chi_tiet_don c JOIN mon_an m ON m.id = c.mon_id
        WHERE c.don_id = ?
        ORDER BY c.id""", (don_id,)).fetchall()
    conn.close()
    return rows


def thanh_toan_don(don_id, phuong_thuc):
    conn = get_conn()
    conn.execute(
        "UPDATE don_hang SET phuong_thuc=?, da_thanh_toan=1, "
        "thoi_gian_tt=datetime('now','localtime') WHERE id=?",
        (phuong_thuc, don_id))
    conn.commit()
    conn.close()


# ===================== CHI NHÁNH =====================
def lay_chi_nhanh():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM chi_nhanh ORDER BY khu_vuc, id").fetchall()
    conn.close()
    return rows


# ===================== TỰ NÂNG CẤP DATABASE =====================
def nang_cap_db():
    """Tự thêm cột và bảng còn thiếu. Chạy nhiều lần vẫn an toàn."""
    conn = get_conn()

    cot = [r["name"] for r in conn.execute("PRAGMA table_info(don_hang)").fetchall()]
    if "phuong_thuc" not in cot:
        conn.execute("ALTER TABLE don_hang ADD COLUMN phuong_thuc TEXT")
    if "da_thanh_toan" not in cot:
        conn.execute("ALTER TABLE don_hang ADD COLUMN da_thanh_toan INTEGER DEFAULT 0")
    if "thoi_gian_tt" not in cot:
        conn.execute("ALTER TABLE don_hang ADD COLUMN thoi_gian_tt TEXT")

    cot_ct = [r["name"] for r in conn.execute("PRAGMA table_info(chi_tiet_don)").fetchall()]
    if "ghi_chu" not in cot_ct:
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

    # Chỉ nạp 4 chi nhánh MẪU khi bảng còn trống (sửa lại bằng dữ liệu thật sau)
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


nang_cap_db()   # chạy tự động mỗi khi chương trình khởi động