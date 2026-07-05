"""
routes/user.py
==============
Route untuk halaman pengguna (user-facing).
Tidak memerlukan autentikasi.

Routes:
- GET  /           → Dashboard user dengan card resep + filter
- GET  /search     → Halaman input bahan
- POST /result     → Halaman hasil rekomendasi
- GET  /detail/<id>→ Detail resep
"""

from flask import Blueprint, render_template, request, redirect, url_for, session
from models.recipe import get_resep_filtered, get_resep_by_id, get_all_resep

user_bp = Blueprint('user', __name__)


@user_bp.route('/')
def dashboard():
    """
    Halaman utama user: dashboard dengan card resep dan filter nama.
    """
    # Ambil parameter filter dari query string
    nama = request.args.get('nama', '').strip()

    # Query dengan filter
    resep_list = get_resep_filtered(nama=nama)

    filter_aktif = {
        'nama': nama,
    }

    return render_template(
        'user/dashboard.html',
        resep_list=resep_list,
        filter_aktif=filter_aktif,
        total=len(resep_list)
    )


@user_bp.route('/search')
def search():
    """
    Halaman input bahan: user memilih/memasukkan bahan yang dimiliki.
    """
    restore = request.args.get('restore') == '1'
    if not restore:
        session.pop('bahan_user', None)
        session.pop('stok_user', None)
    return render_template('user/search.html')


@user_bp.route('/detail/<int:id_resep>')
def detail(id_resep):
    """
    Halaman detail resep: tampilkan bahan cocok (highlight) dan cara masak.
    """
    resep = get_resep_by_id(id_resep)
    if not resep:
        return redirect(url_for('user.dashboard'))

    source = request.args.get('source', '').strip()
    is_dashboard = (source == 'dashboard')

    if is_dashboard:
        bahan_user = []
        stok_user = {}
        bahan_user_set = set()
        bahan_resep = []
        bahan_cocok = []
        bahan_kurang = []
        mrs_data = None
    else:
        # Ambil bahan user dari session (jika ada, dari hasil pencarian sebelumnya)
        bahan_user = session.get('bahan_user', [])
        stok_user = session.get('stok_user', {})
        bahan_user_set = set(bahan_user)

        # Parse bahan resep dari field processed
        B_str = resep.get('bahan_processed', '') or ''
        bahan_resep = [b.strip() for b in B_str.split(',') if b.strip()]

        bahan_cocok = [b for b in bahan_resep if b in bahan_user_set]
        bahan_kurang = [b for b in bahan_resep if b not in bahan_user_set]

        # Hitung MRS jika stok_user tersedia
        mrs_data = None
        if stok_user:
            from services.mrs import compute_mrs
            mrs_data = compute_mrs(resep, stok_user, bahan_user_set)

    return render_template(
        'user/detail.html',
        resep=resep,
        bahan_user=bahan_user,
        bahan_resep=sorted(bahan_resep),
        bahan_cocok=sorted(bahan_cocok),
        bahan_kurang=sorted(bahan_kurang),
        mrs=mrs_data,
        is_dashboard=is_dashboard,
    )
