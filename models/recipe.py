"""
models/recipe.py
================
Query layer untuk tabel resep di MySQL.
Semua interaksi database terpusat di sini.

Kolom tabel resep:
  id_resep, nama_resep, bahan_mentah, cara_masak,
  porsi_dasar, bahan_processed, bahan_terukur,
  created_at, updated_at
"""

from flask import g


def get_db():
    """Mendapatkan koneksi database dari Flask's g object."""
    from flask import current_app
    import pymysql
    if 'db' not in g:
        g.db = pymysql.connect(
            host=current_app.config['MYSQL_HOST'],
            user=current_app.config['MYSQL_USER'],
            password=current_app.config['MYSQL_PASSWORD'],
            database=current_app.config['MYSQL_DB'],
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
    return g.db


def close_db(e=None):
    """Menutup koneksi database saat konteks aplikasi berakhir."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


# ── READ ──────────────────────────────────────────────────────────────────────

def get_all_resep() -> list:
    """Ambil semua resep dari database."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT * FROM resep ORDER BY id_resep DESC")
        return cur.fetchall()


def get_resep_by_id(id_resep: int) -> dict | None:
    """Ambil satu resep berdasarkan ID."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT * FROM resep WHERE id_resep = %s", (id_resep,))
        return cur.fetchone()


def count_resep() -> int:
    """Hitung jumlah total resep di database."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT COUNT(*) as total FROM resep")
        result = cur.fetchone()
        return result['total'] if result else 0


def check_nama_resep_exists(nama_resep: str, exclude_id: int = None) -> bool:
    """Cek apakah nama resep sudah ada di database."""
    db = get_db()
    query = "SELECT id_resep FROM resep WHERE nama_resep = %s"
    params = [nama_resep]

    if exclude_id is not None:
        query += " AND id_resep != %s"
        params.append(exclude_id)

    with db.cursor() as cur:
        cur.execute(query, params)
        return cur.fetchone() is not None


def get_resep_filtered(nama: str = '') -> list:
    """Ambil resep dengan filter nama (opsional)."""
    db = get_db()
    query = "SELECT * FROM resep WHERE 1=1"
    params = []

    if nama:
        query += " AND nama_resep LIKE %s"
        params.append(f"%{nama}%")

    query += " ORDER BY nama_resep ASC"

    with db.cursor() as cur:
        cur.execute(query, params)
        return cur.fetchall()


# ── CREATE ────────────────────────────────────────────────────────────────────

def insert_resep(data: dict) -> int:
    """
    Insert satu resep ke database.

    Args:
        data: dict dengan keys sesuai kolom tabel resep

    Returns:
        id_resep yang baru dibuat
    """
    db = get_db()
    sql = """
        INSERT INTO resep
            (nama_resep, bahan_mentah, cara_masak,
             porsi_dasar, bahan_processed, bahan_terukur)
        VALUES
            (%s, %s, %s, %s, %s, %s)
    """
    params = (
        data.get('nama_resep', ''),
        data.get('bahan_mentah', ''),
        data.get('cara_masak', ''),
        data.get('porsi_dasar', 4),
        data.get('bahan_processed', ''),
        data.get('bahan_terukur', '[]'),
    )
    with db.cursor() as cur:
        cur.execute(sql, params)
        return cur.lastrowid


def bulk_insert_resep(data_list: list) -> int:
    """
    Insert banyak resep sekaligus (batch insert).

    Returns:
        Jumlah baris yang berhasil diinsert
    """
    db = get_db()
    sql = """
        INSERT INTO resep
            (nama_resep, bahan_mentah, cara_masak,
             porsi_dasar, bahan_processed, bahan_terukur)
        VALUES
            (%s, %s, %s, %s, %s, %s)
    """
    rows = []
    for d in data_list:
        rows.append((
            d.get('nama_resep', ''),
            d.get('bahan_mentah', ''),
            d.get('cara_masak', ''),
            d.get('porsi_dasar', 4),
            d.get('bahan_processed', ''),
            d.get('bahan_terukur', '[]'),
        ))

    with db.cursor() as cur:
        cur.executemany(sql, rows)
        return cur.rowcount


# ── UPDATE ────────────────────────────────────────────────────────────────────

def update_resep(id_resep: int, data: dict) -> bool:
    """
    Update data resep berdasarkan ID.

    Returns:
        True jika berhasil
    """
    db = get_db()
    sql = """
        UPDATE resep SET
            nama_resep = %s,
            bahan_mentah = %s,
            cara_masak = %s,
            porsi_dasar = %s,
            bahan_processed = %s,
            bahan_terukur = %s
        WHERE id_resep = %s
    """
    params = (
        data.get('nama_resep', ''),
        data.get('bahan_mentah', ''),
        data.get('cara_masak', ''),
        data.get('porsi_dasar', 4),
        data.get('bahan_processed', ''),
        data.get('bahan_terukur', '[]'),
        id_resep,
    )
    with db.cursor() as cur:
        cur.execute(sql, params)
        return cur.rowcount > 0


# ── DELETE ────────────────────────────────────────────────────────────────────

def delete_resep(id_resep: int) -> bool:
    """
    Hapus resep berdasarkan ID.

    Returns:
        True jika berhasil
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute("DELETE FROM resep WHERE id_resep = %s", (id_resep,))
        return cur.rowcount > 0
