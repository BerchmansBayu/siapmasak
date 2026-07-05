"""Test suite for the new preprocessing pipeline (4 stages displayed + 3 stages backend)."""
import sys
sys.path.insert(0, '.')
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from services.preprocessing import (
    preprocess_resep_with_log, preprocess_bahan,
    preprocess_user_input, preprocess_user_input_mrs,
    build_satuan_registry, STEP_META
)

print(f"STEP_META: {len(STEP_META)} steps loaded")
print()

# --- Test Case 1: Normal Condition ---
print("=== Test Case 1: Normal Condition ===")
test_row_normal = {
    'nama_resep': 'Ayam Kunyit Spesial',
    'bahan_mentah': (
        "Haluskan:\n"
        "1⅗ ruas kunyit\n"
        "½ sdt garam\n"
        "1500 ml air\n"
        "Bumbu Rendaman Spesial:\n"
        "5 butir bawang putih\n"
        "daun salam"
    ),
    'porsi': '4-5 orang',
}

result, steps = preprocess_resep_with_log(test_row_normal)

print(f"Nama Resep: {result['nama_resep']}")
print(f"P0: {result['P0']}")
print(f"B_r (set bahan): {sorted(result['B_r'])}")
print(f"B_r_T (terukur): {result['B_r_T']}")
print(f"B_r_F (bebas):   {result['B_r_F']}")
print()

print("=== Step-by-Step Log (Normal) ===")
for i, step in enumerate(steps):
    meta = STEP_META[i]
    print(f"\n{meta['kode']} - {meta['nama']}:")
    print(f"  Input:\n{step['input']}")
    print(f"  Output:\n{step['output']}")

# --- Assertions for Case 1 ---
assert result['P0'] == 4, "Expected P0 = 4"
assert "kunyit" in result['B_r'], "Expected 'kunyit' in B_r"
assert "garam" in result['B_r'], "Expected 'garam' in B_r"
assert "air" in result['B_r'], "Expected 'air' in B_r"
assert "bawang putih" in result['B_r'], "Expected 'bawang putih' in B_r"
assert "daun salam" in result['B_r'], "Expected 'daun salam' in B_r"

# kunyit: 1.6 ruas
# garam: 0.5 sdt
# air: 1500.0 ml
# bawang putih: 5.0 butir
measured = {t['nama']: (t['jumlah'], t['satuan']) for t in result['B_r_T']}
assert measured['kunyit'] == (1.6, 'ruas'), f"Expected (1.6, 'ruas') but got {measured.get('kunyit')}"
assert measured['garam'] == (0.5, 'sdt'), f"Expected (0.5, 'sdt') but got {measured.get('garam')}"
assert measured['air'] == (1500.0, 'ml'), f"Expected (1500.0, 'ml') but got {measured.get('air')}"
assert measured['bawang putih'] == (5.0, 'butir'), f"Expected (5.0, 'butir') but got {measured.get('bawang putih')}"

# daun salam has no unit (anomaly / free) -> should be in B_r_F
assert "daun salam" in result['B_r_F'], "Expected 'daun salam' in B_r_F"
print("\n✓ Case 1 normal condition verified successfully!")


# --- Test Case 2: Emergency Condition (No Newlines) ---
print("\n\n=== Test Case 2: Emergency Condition (No Newlines) ===")
test_row_emergency = {
    'nama_resep': 'Tumis Sayur Darurat',
    'bahan_mentah': "16 potong tempe Sambal: 100 ml air 5 butir bawang putih Bumbu Rendaman Spesial: 1½ sdt ketumbar",
    'porsi': '5 orang',
}

result_e, steps_e = preprocess_resep_with_log(test_row_emergency)

print(f"Nama Resep: {result_e['nama_resep']}")
print(f"P0: {result_e['P0']}")
print(f"B_r (set bahan): {sorted(result_e['B_r'])}")
print(f"B_r_T (terukur): {result_e['B_r_T']}")
print(f"B_r_F (bebas):   {result_e['B_r_F']}")
print()

print("=== Step-by-Step Log (Emergency) ===")
for i, step in enumerate(steps_e):
    meta = STEP_META[i]
    print(f"\n{meta['kode']} - {meta['nama']}:")
    print(f"  Input:\n{step['input']}")
    print(f"  Output:\n{step['output']}")

# --- Assertions for Case 2 ---
assert result_e['P0'] == 5, "Expected P0 = 5"
assert "tempe" in result_e['B_r'], "Expected 'tempe' in B_r"
assert "air" in result_e['B_r'], "Expected 'air' in B_r"
assert "bawang putih bumbu rendaman spesial:" in result_e['B_r'], "Expected 'bawang putih bumbu rendaman spesial:' in B_r"
assert "ketumbar" in result_e['B_r'], "Expected 'ketumbar' in B_r"

measured_e = {t['nama']: (t['jumlah'], t['satuan']) for t in result_e['B_r_T']}
assert measured_e['tempe'] == (16.0, 'potong'), f"Expected (16.0, 'potong') but got {measured_e.get('tempe')}"
assert measured_e['air'] == (100.0, 'ml'), f"Expected (100.0, 'ml') but got {measured_e.get('air')}"
# Wait, "bawang putih Bumbu Rendaman Spesial: 1½ sdt ketumbar"
# Under Example 3, "Bumbu Rendaman Spesial:" is kept in text but marked as an anomaly in log!
# So after splitting:
# "5 butir bawang putih Bumbu Rendaman Spesial: " is the line for bawang putih.
# Since Bumbu Rendaman Spesial: ends with :, in Step 4 when extracting triplet:
# The unit is "butir". Name is "bawang putih bumbu rendaman spesial: ".
# Let's verify this!
assert "bawang putih bumbu rendaman spesial:" in measured_e, f"Expected 'bawang putih bumbu rendaman spesial:' in measured_e but got {list(measured_e.keys())}"
print("\n✓ Case 2 emergency condition verified successfully!")

print("\n\nALL TESTS PASSED!")
