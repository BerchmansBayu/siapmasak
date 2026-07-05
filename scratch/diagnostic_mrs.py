"""Diagnostic: analyze bahan_terukur data in database for MRS planning."""
import sys, json
from collections import Counter
sys.path.insert(0, '.')
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# We'll simulate by running preprocessing on sample data from test
from services.preprocessing import (
    preprocess_resep_with_log, SATUAN_KANONIK, SATUAN_VALID, 
    SINONIM_MAP, NO_QTY_KW, FREE_QTY_SUFFIX
)

# ── 1. Analyze SATUAN_KANONIK coverage ──
print("=" * 60)
print("1. SATUAN_KANONIK — Bahan yang punya satuan default")
print("=" * 60)
for nama, satuan in sorted(SATUAN_KANONIK.items()):
    print(f"  {nama:40s} → {satuan}")
print(f"\nTotal: {len(SATUAN_KANONIK)} bahan\n")

# ── 2. SATUAN_VALID — Semua satuan yang dikenali sistem ──
print("=" * 60)
print("2. SATUAN_VALID — Satuan yang dikenali")
print("=" * 60)
for s in sorted(SATUAN_VALID):
    print(f"  {s}")
print(f"\nTotal: {len(SATUAN_VALID)} satuan\n")

# ── 3. Simulate a recipe to show B_r_T vs B_r_F structure ──
print("=" * 60)
print("3. Contoh output preprocessing → B_r_T vs B_r_F")
print("=" * 60)
test_row = {
    'nama_resep': 'Sayur Asam Kangkung',
    'bahan_mentah': (
        "6 butir bawang merah, iris tipis\n"
        "3 siung bawang putih, geprek\n"
        "2 ruas lengkuas, memarkan\n"
        "150 gr kacang merah\n"
        "2 mata asam jawa\n"
        "1 sdm gula merah\n"
        "1 ikat kangkung\n"
        "0.5 butir tomat\n"
        "2 lembar daun salam\n"
        "Garam secukupnya\n"
    ),
    'porsi': '4 orang',
}
result, _ = preprocess_resep_with_log(test_row)

print(f"\nNama: {result['nama_resep']}")
print(f"P0: {result['P0']}")
print(f"B_r (semua): {sorted(result['B_r'])}")
print(f"\nB_r_T (terukur) — {len(result['B_r_T'])} bahan:")
for bt in result['B_r_T']:
    print(f"  {bt['nama']:30s} | {bt['jumlah']:8.1f} | {bt['satuan']}")

print(f"\nB_r_F (bebas) — {len(result['B_r_F'])} bahan:")
for bf in result['B_r_F']:
    print(f"  {bf}")

# ── 4. Show JSON format that goes into database ──
print(f"\nbahan_terukur JSON (disimpan di DB):")
bahan_terukur_json = json.dumps(result['B_r_T'], ensure_ascii=False, indent=2)
print(bahan_terukur_json)

# ── 5. Simulate MRS calculation manually ──
print("\n" + "=" * 60)
print("4. SIMULASI MRS — Sayur Asam vs Stok User")
print("=" * 60)

stok_user = {
    'bawang merah': {'jumlah': 4.0, 'satuan': 'butir'},
    'lengkuas':     {'jumlah': 2.0, 'satuan': 'cm'},
    'kacang merah': {'jumlah': 200.0, 'satuan': 'gr'},
    'gula merah':   {'jumlah': 0.5, 'satuan': 'sdm'},
    'kangkung':     {'jumlah': 1.0, 'satuan': 'ikat'},
    # garam: ada tapi tanpa jumlah → tidak masuk stok_user
}

B_u = {'bawang merah', 'lengkuas', 'kacang merah', 'gula merah', 'kangkung', 'garam'}

n_C = 0
n_T = len(result['B_r_T'])
rho_values = []

print(f"\n{'Bahan':<25s} {'q_u':>8s} {'s_u':>8s} {'q_r':>8s} {'s_r':>8s} {'ρi':>8s} {'Status'}")
print("-" * 85)

for bt in result['B_r_T']:
    nama = bt['nama']
    q_r = bt['jumlah']
    s_r = bt['satuan']
    
    if nama in stok_user:
        stok = stok_user[nama]
        q_u = stok['jumlah']
        s_u = stok['satuan']
        
        if s_u == s_r and q_r and q_r > 0:
            rho = q_u / q_r
            rho_values.append((rho, nama))
            n_C += 1
            marker = ' ← MIN' if rho <= min(r[0] for r in rho_values) else ''
            print(f"  {nama:<23s} {q_u:>8.1f} {s_u:>8s} {q_r:>8.1f} {s_r:>8s} {rho:>8.4f} ✓{marker}")
        else:
            print(f"  {nama:<23s} {q_u:>8.1f} {s_u:>8s} {q_r:>8.1f} {s_r:>8s} {'—':>8s} satuan beda")
    elif nama in B_u:
        print(f"  {nama:<23s} {'ada':>8s} {'—':>8s} {q_r:>8.1f} {s_r:>8s} {'—':>8s} tanpa jumlah")
    else:
        print(f"  {nama:<23s} {'—':>8s} {'—':>8s} {q_r:>8.1f} {s_r:>8s} {'—':>8s} tidak ada")

CR = n_C / n_T if n_T > 0 else 0
P0 = result['P0']

print(f"\nn_C = {n_C}, n_T = {n_T}, CR = {n_C}/{n_T} = {CR:.4f}")

if n_C == 0:
    print("Kondisi C1: Masukkan jumlah bahan untuk estimasi porsi")
elif CR < 0.5:
    min_rho, bp = min(rho_values, key=lambda x: x[0])
    P_eff = min_rho * P0
    print(f"Kondisi C2: Data takaran belum cukup ({n_C} dari {n_T} bahan terisi)")
    print(f"  P_eff = {min_rho:.4f} × {P0} = {P_eff:.1f}")
else:
    min_rho, bp = min(rho_values, key=lambda x: x[0])
    P_eff = min_rho * P0
    print(f"Kondisi C3: CR ≥ 0.5 → lanjut")
    print(f"  min(ρi) = {min_rho:.4f} (bahan penentu: {bp})")
    print(f"  P_eff = {min_rho:.4f} × {P0} = {P_eff:.1f} porsi")
    
    # Konversi ke teks
    import math
    if P_eff < 1.0:
        teks = "Kurang dari 1 porsi"
    else:
        frac = P_eff - math.floor(P_eff)
        if frac < 0.5:
            teks = f"±{math.floor(P_eff)} porsi"
        else:
            teks = f"±{math.floor(P_eff)}–{math.ceil(P_eff)} porsi"
    print(f"  Output teks: \"{teks}\"")

print(f"\nBahan belum ada (B-A): {sorted(result['B_r'] - B_u)}")

# ── 6. Kasus khusus: SATUAN_KANONIK bahan yang awalnya bebas ──
print("\n" + "=" * 60)
print("5. KASUS KHUSUS: Bahan bebas → terukur via SATUAN_KANONIK")
print("=" * 60)
test2 = {
    'nama_resep': 'Test Kanonik',
    'bahan_mentah': (
        "2 bawang putih\n"      # tanpa satuan → SATUAN_KANONIK → 2 siung
        "6 cabai merah besar\n"  # tanpa satuan → SATUAN_KANONIK → 6 buah
        "air\n"                  # tanpa digit → bebas? tapi ada di SATUAN_KANONIK
    ),
    'porsi': '4',
}
r2, _ = preprocess_resep_with_log(test2)
print(f"\nB_r_T: {r2['B_r_T']}")
print(f"B_r_F: {r2['B_r_F']}")
print("→ Bahan tanpa satuan eksplisit tetap bisa masuk B_r_T jika ada di SATUAN_KANONIK")

print("\n\nDIAGNOSTIC COMPLETE!")
