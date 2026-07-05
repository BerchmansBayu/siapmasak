"""
services/similarity.py
=======================
Menghitung metrik kemiripan antara himpunan bahan pengguna dan bahan resep.

Metrik:
- Jaccard Similarity  : J(A,B) = |A∩B| / |A∪B|
- Ingredient Matching : IM(A,B) = |A∩B| / |B|
- Hybrid Score        : HS = α × J + β × IM  (default α=0.5, β=0.5)
"""


def jaccard_similarity(A: set, B: set) -> float:
    """
    Menghitung Jaccard Similarity antara dua himpunan.

    J(A,B) = |A ∩ B| / |A ∪ B|

    Args:
        A: Himpunan bahan pengguna
        B: Himpunan bahan resep

    Returns:
        float antara 0.0 – 1.0
    """
    if not A and not B:
        return 0.0
    union = A | B
    intersection = A & B
    return len(intersection) / len(union)


def ingredient_matching(A: set, B: set) -> float:
    """
    Menghitung Ingredient Matching antara bahan pengguna dan bahan resep.

    IM(A,B) = |A ∩ B| / |B|

    Args:
        A: Himpunan bahan pengguna
        B: Himpunan bahan resep

    Returns:
        float antara 0.0 – 1.0
    """
    if not B:
        return 0.0
    intersection = A & B
    return len(intersection) / len(B)


def hybrid_score(A: set, B: set, alpha: float = 0.5, beta: float = 0.5) -> dict:
    """
    Menghitung Hybrid Score — gabungan Jaccard dan Ingredient Matching.

    HS = α × J(A,B) + β × IM(A,B)

    Args:
        A     : Himpunan bahan pengguna
        B     : Himpunan bahan resep
        alpha : Bobot untuk Jaccard Similarity (default 0.5)
        beta  : Bobot untuk Ingredient Matching (default 0.5)

    Returns:
        dict dengan keys: intersection, jaccard, ingredient_matching, hybrid_score
    """
    intersection = A & B
    j = jaccard_similarity(A, B)
    im = ingredient_matching(A, B)
    hs = alpha * j + beta * im

    return {
        'bahan_cocok': list(intersection),
        'jumlah_cocok': len(intersection),
        'jaccard': round(j, 4),
        'ingredient_matching': round(im, 4),
        'hybrid_score': round(hs, 4),
    }
