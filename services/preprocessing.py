"""
services/preprocessing.py
==========================
Pipeline preprocessing bahan resep masakan Indonesia (6 Tahap Display + 1 Tahap Non-display).
"""
import re
import unicodedata

# ═══════════════════════════════════════════════════════════════════════════════
# CONSTANTS & CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

# 36 known labels for spice grouping
KNOWN_LABELS = {
    "Adonan, aduk jadi satu:", "Aduk menjadi satu:", "Ayak jadi satu:",
    "Ayak menjadi satu:", "Ayak:", "Bahan pelapis:",
    "Bahan pencelup:", "Bola ayam:", "Bola daging:",
    "Bola udang:", "Bumbu pecel:", "Cincang halus:",
    "Cincang:", "Haluskan:", "Iris halus:",
    "Iris tipis:", "Isi Haluskan:", "Isi:",
    "Kremesan:", "Kuah:", "Kulit:",
    "Minyak bawang putih:", "Pangsit:", "Pelapis:",
    "Pelengkap:", "Perendam:", "Rollade:",
    "Sambal Pelecing:", "Sambal kecap:", "Sambal lado:",
    "Sambal:", "Saus kacang:", "Saus tomat:",
    "Saus:", "Sup:", "Tumbuk kasar:"
}

# 21 valid units
UNITS = {
    "butir", "lembar", "biji",
    "sdt", "batang", "utas",
    "sdm", "potong", "cm",
    "gr", "ikat", "papan",
    "buah", "blok", "kuntum",
    "ml", "ekor", "bungkus",
    "ruas", "tongkol", "mata"
}

# Metadata for displayed preprocessing steps (T1-T6)
STEP_META = [
    {
        'kode': 'T1', 
        'nama': 'Hapus Label Kelompok Bumbu',
        'deskripsi': 'Membuang baris/paragraf yang merupakan judul pengelompokan bumbu dalam resep (bukan bahan sungguhan), serta mendeteksi anomali label tak dikenal.'
    },
    {
        'kode': 'T2', 
        'nama': 'Segmentasi Per Baris',
        'deskripsi': 'Memecah teks bahan mentah menjadi baris-baris bahan individual, baik dalam kondisi normal (newline tersedia) maupun kondisi darurat (tanpa newline, berdasarkan pola [kuantitas][satuan]).'
    },
    {
        'kode': 'T3', 
        'nama': 'Case Folding',
        'deskripsi': 'Menyeragamkan seluruh huruf menjadi huruf kecil agar pencocokan nama bahan tidak terganggu perbedaan kapitalisasi.'
    },
    {
        'kode': 'T4', 
        'nama': 'Ekstraksi Triplet [Jumlah, Satuan, Nama]',
        'deskripsi': 'Memecah setiap baris menjadi tiga komponen: jumlah, satuan pengukuran, dan nama bahan, serta mendeteksi anomali satuan tidak dikenal.'
    },
    {
        'kode': 'T5', 
        'nama': 'Normalisasi Angka',
        'deskripsi': 'Mengubah seluruh bentuk pecahan yang ditemukan di dataset (unicode combo, unicode standalone, bilangan bulat polos, desimal, slash) menjadi angka desimal/float.'
    },
    {
        'kode': 'T6', 
        'nama': 'Parsing Porsi Dasar',
        'deskripsi': 'Mengubah teks kolom Porsi menjadi angka bulat (P₀) sebagai pengali dalam rumus Minimum Ratio Scaling.'
    },
]

# ═══════════════════════════════════════════════════════════════════════════════
# PREPROCESSING INDIVIDUAL FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def is_simbol_pecahan(char: str) -> bool:
    """Memeriksa apakah karakter adalah simbol pecahan unicode."""
    try:
        name = unicodedata.name(char)
        return 'FRACTION' in name
    except (TypeError, ValueError):
        return False

def get_simbol_pecahan_val(char: str) -> float:
    """Mengembalikan nilai numerik dari simbol pecahan unicode."""
    return unicodedata.numeric(char)


def t1_hapus_label_kelompok_bumbu(bahan_mentah: str) -> tuple[str, list[str]]:
    """
    T1: Hapus Label Kelompok Bumbu.
    Mendeteksi dan menghapus 36 label kelompok bumbu.
    Mendeteksi sisa pola umum [Huruf besar][huruf kecil dan spasi/koma]*: sebagai anomali.
    """
    anomalies = []
    
    # Check if input has newlines (normal condition) or is a single paragraph
    lines = [line.strip() for line in bahan_mentah.split('\n') if line.strip()]
    has_newlines = len(lines) > 1 or '\n' in bahan_mentah
    
    if has_newlines:
        output_lines = []
        for line in lines:
            if line in KNOWN_LABELS:
                continue
            
            # Check for anomaly using the general pattern:
            # - Ends with colon (:)
            # - Contains no numbers (no digits or unicode fractions)
            # - Matches [Huruf besar][huruf kecil dan spasi/koma]*:
            if line.endswith(':') and not re.search(r'[\d\u00bd\u00bc\u00be\u2153\u2154\u2155\u2156\u2157\u2158\u2159\u215a\u215b\u215c\u215d\u215e]', line):
                if re.match(r'^[A-Z][a-zA-Z\s,]*:$', line):
                    anomalies.append(line)
            
            output_lines.append(line)
        cleaned_text = "\n".join(output_lines)
    else:
        # Emergency condition (single paragraph)
        # 1. Remove 36 known labels as whole words
        cleaned_text = bahan_mentah
        for label in KNOWN_LABELS:
            pattern = r'\b' + re.escape(label)
            cleaned_text = re.sub(pattern, '', cleaned_text)
            
        # 2. Search for remaining matches of general pattern:
        matches = re.finditer(r'\b([A-Z][a-zA-Z\s,]*:)', cleaned_text)
        for match in matches:
            matched_str = match.group(1).strip()
            if not re.search(r'[\d\u00bd\u00bc\u00be\u2153\u2154\u2155\u2156\u2157\u2158\u2159\u215a\u215b\u215c\u215d\u215e]', matched_str):
                anomalies.append(matched_str)
                
    return cleaned_text, anomalies


def t2_segmentasi_per_baris(cleaned_text: str) -> list[str]:
    """
    T2: Segmentasi Per Baris.
    Normal: pisahkan berdasarkan newline.
    Darurat: pisahkan berdasarkan pola [kuantitas][satuan].
    """
    if '\n' in cleaned_text:
        return [line.strip() for line in cleaned_text.split('\n') if line.strip()]
        
    # Emergency condition
    units_pattern = "|".join(UNITS)
    qty_pattern = r'(?:\d+\s*[\u00bd\u00bc\u00be\u2153\u2154\u2155\u2156\u2157\u2158\u2159\u215a\u215b\u215c\u215d\u215e]|[\u00bd\u00bc\u00be\u2153\u2154\u2155\u2156\u2157\u2158\u2159\u215a\u215b\u215c\u215d\u215e]|\d+)'
    pattern = r'\b(' + qty_pattern + r'\s*(?:' + units_pattern + r'))\b'
    
    matches = list(re.finditer(pattern, cleaned_text, re.IGNORECASE))
    if not matches:
        return [cleaned_text.strip()]
        
    start_indices = [m.start() for m in matches]
    lines = []
    for i in range(len(start_indices)):
        start = start_indices[i]
        end = start_indices[i+1] if i + 1 < len(start_indices) else len(cleaned_text)
        line = cleaned_text[start:end].strip()
        if line:
            lines.append(line)
    return lines


def normalisasi_angka(token: str) -> float | None:
    """
    Normalisasi Angka (backend/T5).
    Mengubah bentuk kuantitas menjadi float.
    Mendukung N4b, N4c, N4e, desimal, dan pecahan slash.
    """
    token = token.strip()
    if not token:
        return None
        
    # Baca dari kiri ke kanan, kumpulkan digit
    digits = []
    remainder = ""
    for idx, char in enumerate(token):
        if char.isdigit():
            digits.append(char)
        else:
            remainder = token[idx:]
            break
            
    # Jika tidak ada digit sama sekali
    if not digits:
        # N4c: unicode pecahan berdiri sendiri
        if len(token) == 1 and is_simbol_pecahan(token):
            return get_simbol_pecahan_val(token)
        return None
        
    # Digits are collected
    integer_val = int("".join(digits))
    
    if not remainder:
        # N4e: bilangan bulat polos
        return float(integer_val)
        
    if len(remainder) == 1 and is_simbol_pecahan(remainder):
        # N4b: combo integer + unicode fraction
        frac_val = get_simbol_pecahan_val(remainder)
        return float(integer_val + frac_val)
        
    # Tambahan desimal (dot/comma)
    if remainder.startswith('.') or remainder.startswith(','):
        dec_part = remainder.replace(',', '.')
        try:
            return float(f"{integer_val}{dec_part}")
        except ValueError:
            return None
            
    # Tambahan pecahan slash (misal /2)
    if remainder.startswith('/'):
        try:
            denom = float(remainder[1:])
            if denom != 0:
                return float(integer_val) / denom
        except ValueError:
            return None
            
    return None


def t4_ekstraksi_triplet(line: str) -> tuple[dict, bool]:
    """
    T4: Ekstraksi Triplet.
    Memisahkan token jumlah (string), satuan (21 valid), dan nama bahan.
    """
    units_pattern = "|".join(UNITS)
    # Cari spasi diikuti oleh salah satu dari 21 satuan valid
    pattern = r'\s+(' + units_pattern + r')\b'
    match = re.search(pattern, line, re.IGNORECASE)
    
    if match:
        qty_token = line[:match.start()].strip()
        unit = match.group(1).strip()
        name = line[match.end():].strip()
        return {
            'nama': name,
            'satuan': unit,
            'qty_token_raw': qty_token
        }, False
    else:
        # Kandidat satuan tidak ditemukan pada daftar -> anomali
        words = line.split()
        candidate_unit = words[0] if words else ""
        return {
            'nama': line,
            'satuan': None,
            'candidate_unit': candidate_unit,
            'qty_token_raw': '',
            'anomali_tipe': f"Satuan '{candidate_unit}' tidak dikenali" if candidate_unit else "Bahan kosong"
        }, True


def parse_porsi_dasar(porsi_str: str) -> int:
    """
    Parsing Porsi Dasar.
    Ekstrak digit pertama dari teks porsi.
    """
    nums = re.findall(r'\d+', str(porsi_str) if porsi_str else '')
    return int(nums[0]) if nums else 4


# ═══════════════════════════════════════════════════════════════════════════════
# PIPELINE UTAMA
# ═══════════════════════════════════════════════════════════════════════════════

def preprocess_resep_with_log(row: dict) -> tuple:
    """
    Pipeline Preprocessing 6 Tahap Display + 1 Tahap Non-display.
    Returns:
        (result_dict, steps_log)
    """
    bahan_mentah = str(row.get('bahan_mentah', '') or '')
    porsi = row.get('porsi', '')
    steps = []
    
    # ── T1: Hapus Label Kelompok Bumbu ──
    cleaned_text, anomalies_t1 = t1_hapus_label_kelompok_bumbu(bahan_mentah)
    t1_output_lines = [cleaned_text]
    if anomalies_t1:
        t1_output_lines.append("\n[ANOMALI DIHADAPI (Perlu Tinjauan Manual)]:")
        for a in anomalies_t1:
            t1_output_lines.append(f"- {a}")
    steps.append({
        'input': bahan_mentah,
        'output': "\n".join(t1_output_lines)
    })
    
    # ── T2: Segmentasi Per Baris ──
    lines = t2_segmentasi_per_baris(cleaned_text)
    steps.append({
        'input': cleaned_text,
        'output': "\n".join(f"- {line}" for line in lines)
    })
    
    # ── T3: Case Folding ──
    folded_lines = [line.lower() for line in lines]
    steps.append({
        'input': "\n".join(f"- {line}" for line in lines),
        'output': "\n".join(f"- {line}" for line in folded_lines)
    })
    
    # ── T4: Ekstraksi Triplet ──
    triplets = []
    t4_output_list = []
    for line in folded_lines:
        triplet, is_anomali = t4_ekstraksi_triplet(line)
        triplets.append(triplet)
        if is_anomali:
            t4_output_list.append(f"- Jumlah: None | Satuan: None | Nama: '{triplet['nama']}'  <-- [ANOMALI: {triplet.get('anomali_tipe', '')}]")
        else:
            t4_output_list.append(f"- Jumlah (raw): '{triplet['qty_token_raw']}' | Satuan: '{triplet['satuan']}' | Nama: '{triplet['nama']}'")
            
    steps.append({
        'input': "\n".join(f"- {line}" for line in folded_lines),
        'output': "\n".join(t4_output_list)
    })
    
    # ── T5: Normalisasi Angka ──
    t5_input_list = []
    t5_output_list = []
    for t in triplets:
        qty_raw = t.get('qty_token_raw', '')
        if t.get('satuan') is None:
            t5_input_list.append(f"- Nama: '{t['nama']}' (Tanpa kuantitas/satuan)")
            t5_output_list.append(f"- Nama: '{t['nama']}' (Tanpa kuantitas/satuan)")
            t['jumlah'] = None
        else:
            t5_input_list.append(f"- Jumlah (raw): '{qty_raw}' | Satuan: '{t['satuan']}' | Nama: '{t['nama']}'")
            jumlah_float = normalisasi_angka(qty_raw)
            t['jumlah'] = jumlah_float
            if jumlah_float is not None:
                t5_output_list.append(f"- Jumlah (float): {jumlah_float} | Satuan: '{t['satuan']}' | Nama: '{t['nama']}'")
            elif qty_raw == "":
                t5_output_list.append(f"- Jumlah (float): None | Satuan: '{t['satuan']}' | Nama: '{t['nama']}'")
            else:
                t5_output_list.append(f"- Jumlah (float): None | Satuan: '{t['satuan']}' | Nama: '{t['nama']}'  <-- [ANOMALI: Bentuk kuantitas '{qty_raw}' tidak dikenali]")
                
    steps.append({
        'input': "\n".join(t5_input_list),
        'output': "\n".join(t5_output_list)
    })
    
    # ── T6: Parsing Porsi Dasar ──
    P0 = parse_porsi_dasar(porsi)
    t12_input = f"Teks kolom Porsi: '{porsi}'" if porsi else "Teks kolom Porsi: (kosong)"
    t12_output = f"P₀ = {P0}"
    steps.append({
        'input': t12_input,
        'output': t12_output,
    })
    
    # ── Build output ──
    B_r = set()
    B_r_T = []
    B_r_F = []
    
    for t in triplets:
        nama = t['nama'].strip()
        if not nama:
            continue
        B_r.add(nama)
        if t.get('satuan') is not None and t.get('jumlah') is not None:
            B_r_T.append({
                'nama': nama,
                'jumlah': t['jumlah'],
                'satuan': t['satuan']
            })
        else:
            B_r_F.append(nama)
            
    result = {
        'nama_resep': str(row.get('nama_resep', '')).strip(),
        'P0': P0,
        'B_r': B_r,
        'B_r_T': B_r_T,
        'B_r_F': B_r_F,
    }
    
    return result, steps


def preprocess_resep(row: dict) -> dict:
    """Pipeline Preprocessing (tanpa log)."""
    result, _ = preprocess_resep_with_log(row)
    return result


# ═══════════════════════════════════════════════════════════════════════════════
# BACKWARD-COMPATIBLE WRAPPERS
# ═══════════════════════════════════════════════════════════════════════════════

def preprocess_bahan(text: str) -> tuple:
    """Wrapper untuk CRUD resep individual."""
    row = {'bahan_mentah': text, 'porsi': ''}
    result, steps = preprocess_resep_with_log(row)
    
    formatted_steps = []
    for meta, step in zip(STEP_META, steps):
        formatted_steps.append({
            'tahap': f"{meta['kode']} — {meta['nama']}",
            'hasil': step['output'],
        })
        
    return result['B_r'], formatted_steps


def preprocess_user_input(text: str) -> set:
    """Preprocessing input user."""
    tokens = [t.strip().lower() for t in text.split(',')]
    return set(t for t in tokens if t)


def preprocess_user_input_mrs(bahan_list: list) -> dict:
    """Preprocessing input user untuk MRS."""
    B_u = set()
    stok_user = {}
    for item in bahan_list:
        nama = item.get('nama', '').strip().lower()
        if not nama:
            continue
        B_u.add(nama)
        jumlah = item.get('jumlah')
        satuan = item.get('satuan')
        if jumlah is not None and satuan:
            try:
                stok_user[nama] = {'jumlah': float(jumlah), 'satuan': satuan.strip().lower()}
            except (ValueError, TypeError):
                pass
    return {'B_u': B_u, 'stok_user': stok_user}


def build_satuan_registry(semua_resep: list) -> dict:
    """Kamus Bahan & Satuan Otomatis berdasarkan frekuensi."""
    from collections import Counter
    import json
    
    freq = {}
    for resep in semua_resep:
        bt_json = resep.get('bahan_terukur', '[]') or '[]'
        try:
            bt_list = json.loads(bt_json) if isinstance(bt_json, str) else bt_json
        except:
            continue
        for bt in bt_list:
            nama = bt.get('nama', '')
            satuan = bt.get('satuan', '')
            if nama and satuan:
                if nama not in freq:
                    freq[nama] = Counter()
                freq[nama][satuan] += 1
                
    registry = {}
    for nama, counter in freq.items():
        registry[nama] = counter.most_common(1)[0][0]
        
    return registry


def set_to_string(bahan_set: set) -> str:
    """Konversi set ke string comma-separated."""
    return ','.join(sorted(bahan_set))
