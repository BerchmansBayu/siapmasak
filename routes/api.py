"""
routes/api.py
=============
JSON API endpoints — Response Formatter untuk AJAX requests.
Semua response dalam format JSON.

Endpoints:
  User:
  - POST /api/search              → Pipeline rekomendasi resep
  - GET  /api/resep/<id>          → Data resep by ID

  Admin (login required):
  - GET/POST/PUT/DELETE /api/recipes    → CRUD resep
  - POST /api/upload/preview            → Preview Excel (5 baris)
  - POST /api/upload/import             → Import Excel + preprocessing
"""

import os
import io
import json
import uuid
import tempfile
import pandas as pd
from flask import Blueprint, request, jsonify, session, current_app

from models.recipe import (
    get_all_resep, get_resep_by_id, insert_resep,
    bulk_insert_resep, update_resep, delete_resep, count_resep,
    check_nama_resep_exists
)
from services.pipeline import run_recommendation_pipeline
from services.preprocessing import (
    preprocess_bahan, preprocess_resep_with_log,
    set_to_string, STEP_META
)

api_bp = Blueprint('api', __name__, url_prefix='/api')


# ── Helper ────────────────────────────────────────────────────────────────────

def admin_required_api():
    """Cek autentikasi admin untuk API, return error JSON jika tidak login."""
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'error': 'Unauthorized. Silakan login sebagai admin.'}), 401
    return None


# ── USER ENDPOINTS ────────────────────────────────────────────────────────────
@api_bp.route('/search', methods=['POST'])
def search():
    """
    Pipeline utama: terima bahan user → return hasil rekomendasi terurut.
    Mendukung input string (lama) atau list triplet (baru).
    """
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Input tidak boleh kosong.'}), 400

    bahan_input = data.get('bahan')
    if bahan_input is None:
        return jsonify({'success': False, 'error': 'Input bahan tidak boleh kosong.'}), 400

    # Validasi input
    if isinstance(bahan_input, list):
        if not bahan_input:
            return jsonify({'success': False, 'error': 'Input bahan tidak boleh kosong.'}), 400
    elif isinstance(bahan_input, str):
        if not bahan_input.strip():
            return jsonify({'success': False, 'error': 'Input bahan tidak boleh kosong.'}), 400
    else:
        return jsonify({'success': False, 'error': 'Format input tidak valid.'}), 400

    # Ambil semua resep
    semua_resep = get_all_resep()
    if not semua_resep:
        return jsonify({'success': False, 'error': 'Belum ada resep di database.'}), 404

    # Jalankan pipeline
    result = run_recommendation_pipeline(bahan_input, semua_resep)

    # Simpan bahan user dan stok_user ke session untuk halaman detail
    session['bahan_user'] = result.get('bahan_user', [])
    session['stok_user'] = result.get('stok_user', {})

    return jsonify({
        'success': True,
        'bahan_user': result['bahan_user'],
        'total': result['total_resep'],
        'hasil': result['hasil'],
    })


@api_bp.route('/resep/<int:id_resep>', methods=['GET'])
def get_resep(id_resep):
    """Ambil data satu resep by ID."""
    resep = get_resep_by_id(id_resep)
    if not resep:
        return jsonify({'success': False, 'error': 'Resep tidak ditemukan.'}), 404
    return jsonify({'success': True, 'data': resep})


@api_bp.route('/satuan-registry', methods=['GET'])
def satuan_registry():
    """Ambil daftar satuan default per bahan dari SATUAN_KANONIK + frekuensi DB."""
    from services.preprocessing import build_satuan_registry
    semua_resep = get_all_resep()
    registry = build_satuan_registry(list(semua_resep))
    return jsonify({'success': True, 'data': registry})


@api_bp.route('/bahan-list', methods=['GET'])
def bahan_list():
    """Ambil daftar semua bahan unik yang sudah dipreprocess dari database."""
    semua_resep = get_all_resep()
    bahan_set = set()
    for resep in semua_resep:
        B_str = resep.get('bahan_processed', '') or ''
        for b in B_str.split(','):
            b_clean = b.strip()
            if b_clean:
                bahan_set.add(b_clean)
    return jsonify({'success': True, 'data': sorted(list(bahan_set))})
# ── ADMIN: CRUD RESEP ─────────────────────────────────────────────────────────

@api_bp.route('/recipes', methods=['GET'])
def recipes_list():
    """GET: Ambil semua resep (admin)."""
    err = admin_required_api()
    if err:
        return err

    resep_list = get_all_resep()
    total = count_resep()
    return jsonify({'success': True, 'data': list(resep_list), 'total': total})


@api_bp.route('/recipes', methods=['POST'])
def recipes_create():
    """POST: Tambah resep baru."""
    err = admin_required_api()
    if err:
        return err

    data = request.get_json()
    nama_resep = data.get('nama_resep', '').strip()
    if not data or not nama_resep:
        return jsonify({'success': False, 'error': 'Nama resep wajib diisi.'}), 400

    if check_nama_resep_exists(nama_resep):
        return jsonify({'success': False, 'error': f'Resep dengan nama "{nama_resep}" sudah ada di database.'}), 400

    # Preprocessing bahan
    bahan_raw = data.get('bahan_mentah', '')
    row = {'bahan_mentah': bahan_raw, 'nama_resep': nama_resep, 'porsi': ''}
    result, _ = preprocess_resep_with_log(row)

    data['bahan_processed'] = set_to_string(result['B_r'])
    data['porsi_dasar'] = result['P0']
    data['bahan_terukur'] = json.dumps(result['B_r_T'], ensure_ascii=False)

    new_id = insert_resep(data)
    return jsonify({'success': True, 'id_resep': new_id, 'message': 'Resep berhasil ditambahkan.'})


@api_bp.route('/recipes/<int:id_resep>', methods=['PUT'])
def recipes_update(id_resep):
    """PUT: Update resep."""
    err = admin_required_api()
    if err:
        return err

    data = request.get_json()
    nama_resep = data.get('nama_resep', '').strip() if data else ''
    if not data or not nama_resep:
        return jsonify({'success': False, 'error': 'Data tidak valid atau nama resep kosong.'}), 400

    if check_nama_resep_exists(nama_resep, exclude_id=id_resep):
        return jsonify({'success': False, 'error': f'Resep dengan nama "{nama_resep}" sudah ada di database.'}), 400

    # Re-preprocessing bahan
    bahan_raw = data.get('bahan_mentah', '')
    row = {'bahan_mentah': bahan_raw, 'nama_resep': nama_resep, 'porsi': ''}
    result, _ = preprocess_resep_with_log(row)

    data['bahan_processed'] = set_to_string(result['B_r'])
    data['porsi_dasar'] = result['P0']
    data['bahan_terukur'] = json.dumps(result['B_r_T'], ensure_ascii=False)

    ok = update_resep(id_resep, data)
    if not ok:
        return jsonify({'success': False, 'error': 'Resep tidak ditemukan.'}), 404
    return jsonify({'success': True, 'message': 'Resep berhasil diperbarui.'})


@api_bp.route('/recipes/<int:id_resep>', methods=['DELETE'])
def recipes_delete(id_resep):
    """DELETE: Hapus resep."""
    err = admin_required_api()
    if err:
        return err

    ok = delete_resep(id_resep)
    if not ok:
        return jsonify({'success': False, 'error': 'Resep tidak ditemukan.'}), 404
    return jsonify({'success': True, 'message': 'Resep berhasil dihapus.'})


# ── ADMIN: UPLOAD EXCEL (.xlsx) ───────────────────────────────────────────────

@api_bp.route('/upload/preview', methods=['POST'])
def upload_preview():
    """
    POST: Preview 5 baris pertama file Excel (.xlsx) yang diunggah.
    """
    err = admin_required_api()
    if err:
        return err

    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'File tidak ditemukan.'}), 400

    file = request.files['file']
    if not file.filename.endswith('.xlsx'):
        return jsonify({'success': False, 'error': 'File harus berformat Excel (.xlsx).'}), 400

    try:
        file_bytes = file.read()
        df = pd.read_excel(io.BytesIO(file_bytes), engine='openpyxl')

        # Normalize kolom names
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]

        required_cols = ['nama_resep', 'bahan_mentah']
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            return jsonify({
                'success': False,
                'error': f'Kolom wajib tidak ditemukan: {", ".join(missing)}'
            }), 400

        # Preview 5 baris pertama
        preview_df = df.head(5)
        preview_data = preview_df.fillna('').to_dict(orient='records')

        # Simpan file ke file sementara (binary untuk xlsx)
        upload_dir = current_app.config.get('UPLOAD_FOLDER', tempfile.gettempdir())
        os.makedirs(upload_dir, exist_ok=True)
        temp_filename = f"xlsx_import_{uuid.uuid4().hex}.xlsx"
        temp_path = os.path.join(upload_dir, temp_filename)
        with open(temp_path, 'wb') as f:
            f.write(file_bytes)

        # Hapus file temp lama kalau ada
        old_temp = session.get('xlsx_temp_file')
        if old_temp and os.path.exists(old_temp):
            try:
                os.remove(old_temp)
            except Exception:
                pass

        session['xlsx_temp_file'] = temp_path
        session['xlsx_columns'] = list(df.columns)
        session['xlsx_total_rows'] = len(df)

        return jsonify({
            'success': True,
            'columns': list(df.columns),
            'preview': preview_data,
            'total_rows': len(df),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': f'Gagal membaca file: {str(e)}'}), 500


@api_bp.route('/upload/import', methods=['POST'])
def upload_import():
    """
    POST: Import Excel + preprocessing → simpan ke database.
    Mengembalikan 5 sample data per tahap preprocessing yang ditampilkan.
    """
    err = admin_required_api()
    if err:
        return err

    xlsx_temp_file = session.get('xlsx_temp_file')
    if not xlsx_temp_file or not os.path.exists(xlsx_temp_file):
        return jsonify({
            'success': False,
            'error': 'Tidak ada data Excel yang siap diimport. Upload file terlebih dahulu.'
        }), 400

    try:
        df = pd.read_excel(xlsx_temp_file, engine='openpyxl')
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
        df = df.fillna('')

        # ── Preprocessing semua resep dengan log untuk 5 pertama ─────────
        batch = []
        SAMPLE_COUNT = 5

        # Struktur: 12 steps, masing-masing berisi samples
        preprocessing_steps = []
        for meta in STEP_META:
            preprocessing_steps.append({
                'tahap': meta['kode'],
                'nama': meta['nama'],
                'deskripsi': meta['deskripsi'],
                'samples': [],
            })

        for idx, row in df.iterrows():
            row_dict = dict(row)
            bahan_raw = str(row_dict.get('bahan_mentah', ''))
            porsi_raw = str(row_dict.get('porsi', ''))

            # Build row for preprocessing
            preprocess_row = {
                'nama_resep': str(row_dict.get('nama_resep', '')).strip(),
                'bahan_mentah': bahan_raw,
                'porsi': porsi_raw,
            }

            # Jalankan pipeline preprocessing dengan log
            result, step_logs = preprocess_resep_with_log(preprocess_row)

            bahan_processed_str = set_to_string(result['B_r'])
            bahan_terukur_json = json.dumps(result['B_r_T'], ensure_ascii=False)

            batch.append({
                'nama_resep': preprocess_row['nama_resep'],
                'bahan_mentah': bahan_raw.strip(),
                'cara_masak': str(row_dict.get('cara_masak', '')).strip(),
                'porsi_dasar': result['P0'],
                'bahan_processed': bahan_processed_str,
                'bahan_terukur': bahan_terukur_json,
            })

            # Kumpulkan sample untuk 5 resep pertama
            if idx < SAMPLE_COUNT:
                nama_resep = preprocess_row['nama_resep']
                for step_idx, step_log in enumerate(step_logs):
                    if step_idx < len(preprocessing_steps):
                        preprocessing_steps[step_idx]['samples'].append({
                            'no': idx + 1,
                            'nama_resep': nama_resep,
                            'input': str(step_log.get('input', '')),
                            'output': str(step_log.get('output', '')),
                        })

        # ── Insert ke database ────────────────────────────────────────────
        inserted = bulk_insert_resep(batch)

        # Hapus file temp setelah import selesai
        if xlsx_temp_file and os.path.exists(xlsx_temp_file):
            try:
                os.remove(xlsx_temp_file)
            except Exception:
                pass
        session.pop('xlsx_temp_file', None)

        return jsonify({
            'success': True,
            'message': f'Berhasil mengimport {inserted} resep ke database.',
            'inserted': inserted,
            'total_processed': len(batch),
            'preprocessing_steps': preprocessing_steps,
        })

    except Exception as e:
        return jsonify({'success': False, 'error': f'Gagal mengimport: {str(e)}'}), 500


