"""
services/pipeline.py
====================
IPO Pipeline — Orkestrasi alur kerja utama sistem rekomendasi resep.

Input  → Preprocessing → Similarity Computation → Decision Support → Output

Alur:
1. Terima input bahan dari user (string)
2. Preprocessing: tokenisasi + set conversion
3. Query semua resep dari database
4. Hitung Jaccard, IM, Hybrid Score per resep
5. Build decision support output per resep
6. Ranking descending by hybrid score
7. Return hasil terformat (JSON-ready)
"""

from services.preprocessing import preprocess_user_input, preprocess_user_input_mrs
from services.similarity import hybrid_score
from services.decision_support import build_result, ranking
from services.mrs import compute_mrs

TOP_N = 5  # MRS hanya dihitung untuk top-N resep


def run_recommendation_pipeline(bahan_input, semua_resep: list) -> dict:
    """
    Pipeline utama: dari input bahan user hingga hasil rekomendasi terurut.
    Mendukung format string (tanpa MRS) dan list triplet (dengan MRS).

    Args:
        bahan_input  : string bahan atau list triplet [{nama, jumlah, satuan}, ...]
        semua_resep  : list dict resep dari database (sudah include bahan_processed)

    Returns:
        dict berisi:
            - bahan_user     : list bahan user setelah preprocessing
            - stok_user      : dict stok user yang valid
            - total_resep    : jumlah resep yang diproses
            - hasil          : list hasil rekomendasi terurut (descending hybrid_score)
    """
    # ── Tahap 1: Preprocessing input bahan user ──────────────────────────────
    if isinstance(bahan_input, str):
        A = preprocess_user_input(bahan_input)
        stok_user = {}
    elif isinstance(bahan_input, list):
        mrs_data = preprocess_user_input_mrs(bahan_input)
        A = mrs_data['B_u']
        stok_user = mrs_data['stok_user']
    else:
        return {
            'bahan_user': [],
            'total_resep': 0,
            'hasil': [],
            'error': 'Format input tidak valid.'
        }

    if not A:
        return {
            'bahan_user': [],
            'total_resep': 0,
            'hasil': [],
            'error': 'Input bahan tidak valid atau kosong.'
        }

    results = []

    # ── Tahap 2–5: Hitung kemiripan per resep ────────────────────────────────
    for resep in semua_resep:
        # Parse bahan resep dari string preprocessed
        B_str = resep.get('bahan_processed', '') or ''
        B = set([b.strip() for b in B_str.split(',') if b.strip()])

        if not B:
            continue

        # Hitung Jaccard + IM + Hybrid Score
        scores = hybrid_score(A, B)

        # Build output decision support
        result = build_result(resep, A, scores)
        results.append(result)

    # ── Tahap 6: Ranking ─────────────────────────────────────────────────────
    ranked = ranking(results)

    current_rank = 1
    for idx, r in enumerate(ranked):
        if idx > 0:
            prev = ranked[idx - 1]
            if (r['hybrid_score'] != prev['hybrid_score'] or 
                r['jaccard'] != prev['jaccard'] or 
                r['ingredient_matching'] != prev['ingredient_matching']):
                current_rank += 1
        r['rank'] = current_rank

        # MRS calculation (only for top-N)
        if idx < TOP_N:
            resep_data = _find_resep(r['id_resep'], semua_resep)
            if resep_data:
                r['mrs'] = compute_mrs(resep_data, stok_user, A)
            else:
                r['mrs'] = None
        else:
            r['mrs'] = None

    return {
        'bahan_user': sorted(list(A)),
        'stok_user': stok_user,
        'total_resep': len(ranked),
        'hasil': ranked[:5],
    }


def _find_resep(id_resep: int, semua_resep: list) -> dict | None:
    """Cari resep by ID dari list (untuk akses bahan_terukur)."""
    for r in semua_resep:
        if r.get('id_resep') == id_resep:
            return r
    return None
