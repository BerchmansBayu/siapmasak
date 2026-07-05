import sys
import os

# Append the project root to path
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/..'))

from services.mrs import compute_mrs
from services.preprocessing import preprocess_user_input_mrs, build_satuan_registry

def run_tests():
    print("Running MRS Tests...")

    # Test 1: preprocess_user_input_mrs
    print("\n--- Test 1: Preprocessing User Input ---")
    user_input = [
        {"nama": "cabai merah keriting", "jumlah": 5.0, "satuan": "buah"},
        {"nama": "bawang putih", "jumlah": 3, "satuan": "siung"},
        {"nama": "garam", "jumlah": None, "satuan": None}, # free qty
        {"nama": "minyak goreng", "jumlah": "", "satuan": ""}, # empty fields
    ]
    res = preprocess_user_input_mrs(user_input)
    print("B_u:", res['B_u'])
    print("stok_user:", res['stok_user'])
    assert "cabai merah keriting" in res['B_u']
    assert "bawang putih" in res['B_u']
    assert "garam" in res['B_u']
    assert res['stok_user']['cabai merah keriting'] == {"jumlah": 5.0, "satuan": "buah"}
    assert res['stok_user']['bawang putih'] == {"jumlah": 3.0, "satuan": "siung"}
    assert "garam" not in res['stok_user']
    print("Test 1 PASS!")

    # Test 2: compute_mrs
    print("\n--- Test 2: compute_mrs (Case E.1 Sayur Asam Kangkung) ---")
    resep = {
        "nama_resep": "Sayur Asam Kangkung",
        "porsi_dasar": 4,
        "bahan_processed": "bawang merah,bawang putih,lengkuas,kacang merah,asam jawa,gula merah,kangkung,tomat,daun salam,garam",
        "bahan_terukur": """[
            {"nama": "bawang merah", "jumlah": 6.0, "satuan": "butir"},
            {"nama": "bawang putih", "jumlah": 3.0, "satuan": "siung"},
            {"nama": "lengkuas", "jumlah": 2.0, "satuan": "ruas"},
            {"nama": "kacang merah", "jumlah": 150.0, "satuan": "gr"},
            {"nama": "asam jawa", "jumlah": 2.0, "satuan": "mata"},
            {"nama": "gula merah", "jumlah": 1.0, "satuan": "sdm"},
            {"nama": "kangkung", "jumlah": 1.0, "satuan": "ikat"},
            {"nama": "tomat", "jumlah": 0.5, "satuan": "butir"},
            {"nama": "daun salam", "jumlah": 2.0, "satuan": "lembar"}
        ]"""
    }
    
    stok_user = {
        "bawang merah": {"jumlah": 4.0, "satuan": "butir"},
        "lengkuas": {"jumlah": 2.0, "satuan": "cm"},      # satuan beda
        "kacang merah": {"jumlah": 200.0, "satuan": "gr"},
        "gula merah": {"jumlah": 0.5, "satuan": "sdm"},    # pembatas
        "kangkung": {"jumlah": 1.0, "satuan": "ikat"}
    }
    B_u = {"bawang merah", "lengkuas", "kacang merah", "gula merah", "kangkung", "garam"}
    
    mrs = compute_mrs(resep, stok_user, B_u)
    print("Kondisi:", mrs['kondisi'])
    print("Pesan:", mrs['pesan'])
    print("P_eff:", mrs['P_eff'])
    print("Teks porsi:", mrs['teks_porsi'])
    print("Bahan penentu:", mrs['bahan_penentu'])
    print("Bahan belum ada:", mrs['bahan_belum_ada'])
    
    assert mrs['kondisi'] == 'C2'  # CR = 4/9 = 0.4444 < 0.8
    assert mrs['P_eff'] is None    # Hidden for C2
    assert mrs['bahan_penentu'] == 'gula merah'
    # B - A should be: bawang putih, asam jawa, tomat, daun salam
    assert sorted(mrs['bahan_belum_ada']) == ["asam jawa", "bawang putih", "daun salam", "tomat"]
    
    # Check table rows status
    rows_by_name = {row['nama']: row for row in mrs['tabel_rasio']}
    assert rows_by_name['bawang merah']['status'] == 'cocok'
    assert rows_by_name['lengkuas']['status'] == 'satuan beda'
    assert rows_by_name['bawang putih']['status'] == 'tidak ada'
    assert rows_by_name['gula merah']['status'] == 'cocok'
    
    print("Test 2 PASS!")
 
    # Test 3: compute_mrs C3 (CR >= 0.8 and IM >= 0.8)
    print("\n--- Test 3: compute_mrs C3 (CR >= 0.8 and IM >= 0.8) ---")
    stok_user_c3 = {
        "bawang merah": {"jumlah": 6.0, "satuan": "butir"},
        "bawang putih": {"jumlah": 3.0, "satuan": "siung"},
        "lengkuas": {"jumlah": 2.0, "satuan": "ruas"},
        "kacang merah": {"jumlah": 150.0, "satuan": "gr"},
        "gula merah": {"jumlah": 1.0, "satuan": "sdm"},
        "kangkung": {"jumlah": 1.0, "satuan": "ikat"},
        "tomat": {"jumlah": 0.5, "satuan": "butir"},
        "daun salam": {"jumlah": 2.0, "satuan": "lembar"}
    }
    B_u_c3 = set(stok_user_c3.keys()) | {"garam"}
    mrs_c3 = compute_mrs(resep, stok_user_c3, B_u_c3)
    print("Kondisi C3:", mrs_c3['kondisi'])
    print("P_eff C3:", mrs_c3['P_eff'])
    print("Teks porsi C3:", mrs_c3['teks_porsi'])
    assert mrs_c3['kondisi'] == 'C3'
    assert mrs_c3['P_eff'] == 4.0
    assert mrs_c3['teks_porsi'] == "4 porsi"
    print("Test 3 PASS!")

    # Test 4: compute_mrs C1 (no calculated quantities)
    print("\n--- Test 4: compute_mrs C1 (no inputs) ---")
    mrs_c1 = compute_mrs(resep, {}, {"garam"})
    print("Kondisi C1:", mrs_c1['kondisi'])
    assert mrs_c1['kondisi'] == 'C1'
    assert mrs_c1['P_eff'] is None
    print("Test 4 PASS!")

    print("\nAll tests completed successfully!")

if __name__ == '__main__':
    run_tests()
