"""
services/decision_support.py
============================
Decision Support: menghasilkan output untuk mendukung keputusan pengguna.

Fungsi:
a. Identifikasi Bahan Kurang  — B − A
b. Persentase Kelengkapan     — IM × 100%
c. Perangkingan Resep         — descending by Hybrid Score
"""


def bahan_kurang(A: set, B: set) -> list:
    """
    Mengidentifikasi bahan yang kurang dimiliki pengguna.

    a. B − A = bahan yang diperlukan resep tapi tidak dimiliki pengguna.

    Args:
        A: Himpunan bahan pengguna
        B: Himpunan bahan resep

    Returns:
        list bahan yang kurang
    """
    return sorted(list(B - A))


def persentase_kelengkapan(im: float) -> float:
    """
    Konversi Ingredient Matching ke persentase.

    b. IM × 100%

    Returns:
        float persentase (0 – 100)
    """
    return round(im * 100, 1)


def ranking(results: list) -> list:
    """
    Mengurutkan resep secara menurun (descending) berdasarkan Hybrid Score,
    Jaccard Similarity, dan Ingredient Matching.

    c. Resep paling sesuai muncul di posisi teratas.

    Args:
        results: list dict hasil perhitungan per resep

    Returns:
        list diurutkan dari hybrid_score tertinggi
    """
    return sorted(
        results,
        key=lambda x: (x['hybrid_score'], x['jaccard'], x['ingredient_matching']),
        reverse=True
    )


def build_result(resep: dict, A: set, scores: dict) -> dict:
    """
    Menggabungkan semua output decision support untuk satu resep.

    Args:
        resep  : dict data resep dari database
        A      : himpunan bahan pengguna
        scores : output dari hybrid_score()

    Returns:
        dict lengkap siap ditampilkan ke user
    """
    B_str = resep.get('bahan_processed', '') or ''
    B = set([b.strip() for b in B_str.split(',') if b.strip()])

    im = scores['ingredient_matching']
    persen = persentase_kelengkapan(im)
    kurang = bahan_kurang(A, B)

    return {
        'id_resep': resep['id_resep'],
        'nama_resep': resep['nama_resep'],
        'cara_masak': resep.get('cara_masak', ''),
        'porsi_dasar': resep.get('porsi_dasar', 4),
        'bahan_resep': sorted(list(B)),
        'bahan_cocok': scores['bahan_cocok'],
        'bahan_kurang': kurang,
        'jumlah_cocok': scores['jumlah_cocok'],
        'jaccard': scores['jaccard'],
        'ingredient_matching': scores['ingredient_matching'],
        'hybrid_score': scores['hybrid_score'],
        'persentase': persen,
    }
