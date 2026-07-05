"""
services/mrs.py
===============
M4 — Minimum Ratio Scaling (MRS)

Hanya dijalankan pada Top-N resep setelah ranking M1-M3.

Rumus:
  ρ_i = q_u / q_r            (Rasio Ketersediaan Bahan)
  CR = n_C / n_T            (Coverage Ratio)
  P_eff = min(ρ_i) * P₀     (Porsi Efektif)
  Bahan Penentu = argmin(ρ_i)
"""

import json
import math


def compute_mrs(resep: dict, stok_user: dict, B_u: set) -> dict:
    """
    Hitung MRS untuk satu resep.
    
    Args:
        resep      : dict data resep dari DB
        stok_user  : {nama: {jumlah, satuan}} — HANYA bahan_ada_jumlah
        B_u        : set nama SEMUA bahan user (termasuk tanpa jumlah)
    """
    P0 = resep.get('porsi_dasar', 4) or 4
    
    # Parse B_r_T dari database
    bt_json = resep.get('bahan_terukur', '[]') or '[]'
    try:
        B_r_T = json.loads(bt_json) if isinstance(bt_json, str) else bt_json
    except:
        B_r_T = []
    
    # Parse B_r (semua nama bahan resep)
    B_str = resep.get('bahan_processed', '') or ''
    B_r = set(b.strip() for b in B_str.split(',') if b.strip())
    
    # Bahan belum ada (B - A)
    bahan_belum_ada = sorted(list(B_r - B_u))
    
    n_T = len(B_r_T)
    
    if n_T == 0:
        return _result(
            kondisi='C1',
            pesan='Resep tidak memiliki bahan terukur.',
            P0=P0, tabel_rasio=[], bahan_belum_ada=bahan_belum_ada,
            n_C=0, n_T=0
        )
    
    # ── Tahap 1: Hitung ρ_i untuk B_r^C ──
    tabel_rasio = []
    rho_values = []   # [(ρ_i, nama_bahan), ...]
    n_C = 0
    
    for bt in B_r_T:
        nama = bt.get('nama', '')
        q_r  = bt.get('jumlah')
        s_r  = bt.get('satuan')
        
        row = {
            'nama': nama, 'q_resep': q_r, 's_resep': s_r,
            'q_user': None, 's_user': None, 'rho': None,
            'status': 'tidak ada',
        }
        
        if nama in stok_user:
            stok = stok_user[nama]
            row['q_user'] = stok.get('jumlah')
            row['s_user'] = stok.get('satuan')
            
            # Syarat 3: satuan sama + q_r > 0
            if stok.get('satuan') == s_r and q_r and q_r > 0:
                rho = stok.get('jumlah') / q_r
                row['rho'] = round(rho, 4)
                row['status'] = 'cocok'
                rho_values.append((rho, nama))
                n_C += 1
            else:
                row['status'] = 'satuan beda'
        elif nama in B_u:
            row['status'] = 'ada (tanpa jumlah)'
        
        tabel_rasio.append(row)
    
    # ── Tahap 2: Coverage Ratio + Kondisi ──
    CR = n_C / n_T
    
    total_ingredients = len(B_r)
    matched_ingredients = len(B_r & B_u)
    IM = matched_ingredients / total_ingredients if total_ingredients > 0 else 0.0
    
    # C1: tidak ada bahan yang bisa dihitung (n_C == 0)
    if n_C == 0:
        return _result(
            kondisi='C1',
            pesan='Masukkan jumlah bahan untuk mendapatkan estimasi porsi.',
            P0=P0, tabel_rasio=tabel_rasio, bahan_belum_ada=bahan_belum_ada,
            n_C=n_C, n_T=n_T, CR=CR
        )
    
    # ── Tahap 3 + 4: P_eff dan Bahan Penentu ──
    min_rho, bahan_penentu = min(rho_values, key=lambda x: x[0])
    P_eff = round(min_rho * P0, 1)
    
    # C2: IM < 80% atau CR < 80%
    if IM < 0.8 or CR < 0.8:
        return _result(
            kondisi='C2',
            pesan='Data takaran atau bahan belum cukup lengkap. Lengkapi bahan dan takaran untuk melihat estimasi porsi.',
            P0=P0, P_eff=None, min_rho=round(min_rho, 4),
            bahan_penentu=bahan_penentu, tabel_rasio=tabel_rasio,
            bahan_belum_ada=bahan_belum_ada, n_C=n_C, n_T=n_T, CR=CR,
            teks_porsi=None
        )
    
    # C3: IM >= 80% dan CR >= 80%
    return _result(
        kondisi='C3',
        pesan=f'Estimasi ±{_konversi_teks_porsi(P_eff)} (resep asli {P0} porsi).',
        P0=P0, P_eff=P_eff, min_rho=round(min_rho, 4),
        bahan_penentu=bahan_penentu, tabel_rasio=tabel_rasio,
        bahan_belum_ada=bahan_belum_ada, n_C=n_C, n_T=n_T, CR=CR,
        teks_porsi=_konversi_teks_porsi(P_eff)
    )


def _konversi_teks_porsi(P_eff: float) -> str:
    """Tahap 5: Konversi P_eff ke output teks porsi."""
    if P_eff < 1.0:
        return "kurang dari 1 porsi"
    frac = P_eff - math.floor(P_eff)
    if frac < 0.5:
        return f"{math.floor(P_eff)} porsi"
    else:
        return f"{math.floor(P_eff)}–{math.ceil(P_eff)} porsi"


def _result(**kwargs) -> dict:
    """Helper: bangun dict result MRS dengan default values."""
    defaults = {
        'kondisi': 'C1', 'pesan': '', 'P0': 4,
        'P_eff': None, 'min_rho': None, 'bahan_penentu': None,
        'teks_porsi': None,
        'CR': 0.0, 'n_C': 0, 'n_T': 0,
        'tabel_rasio': [], 'bahan_belum_ada': [],
    }
    defaults.update(kwargs)
    if 'CR' in kwargs and kwargs['CR'] is not None:
        defaults['CR'] = round(kwargs['CR'], 4)
    return defaults
