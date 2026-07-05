"""Diagnostic 2: Build complete satuan registry from SATUAN_KANONIK + SATUAN_VALID + BAHAN_KATEGORI."""
import sys, json
sys.path.insert(0, '.')
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from services.preprocessing import SATUAN_KANONIK, SATUAN_VALID, SATUAN_NORM

# The normalized satuan set (after T9 normalization)
NORMALIZED_SATUAN = set()
for s in SATUAN_VALID:
    normalized = SATUAN_NORM.get(s, s)
    NORMALIZED_SATUAN.add(normalized)

print("=" * 60)
print("SATUAN VALID setelah normalisasi T9 (unique)")
print("=" * 60)
for s in sorted(NORMALIZED_SATUAN):
    print(f"  {s}")
print(f"\nTotal unique normalized satuan: {len(NORMALIZED_SATUAN)}")

# The satuan that would be shown to user in dropdown
UI_SATUAN = sorted([
    'gr', 'ml', 'sdm', 'sdt',
    'butir', 'buah', 'siung', 'ikat', 'lembar', 'batang',
    'ekor', 'ruas', 'papan', 'mata', 'potong', 'bungkus',
    'keping', 'utas', 'pasang', 'tongkol', 'cm',
    'blok', 'biji', 'kuntum', 'tangkai',
])
print(f"\nSatuan untuk UI dropdown ({len(UI_SATUAN)}):")
for s in UI_SATUAN:
    print(f"  {s}")

# Analyze which bahan in BAHAN_KATEGORI are in SATUAN_KANONIK
print("\n" + "=" * 60)
print("Bahan di BAHAN_KATEGORI yang ada di SATUAN_KANONIK")
print("=" * 60)

# Recreate BAHAN_KATEGORI bahan list
BAHAN_KATEGORI_FLAT = [
    # Ikan & Seafood
    "ikan","teri","sarden","udang","cumi","kerang","kepiting","ebi",
    "udang jerbung","udang rebon","daging kerang","juhi","belut","rajungan",
    "petis udang","nori","daging sukiyaki",
    # Daging
    "daging ayam","sayap ayam","hati ampela ayam","ceker ayam","usus ayam",
    "jantung ayam","kulit ayam","daging bebek",
    "iga sapi","daging sapi","kikir sapi","buntut sapi","paru sapi",
    "hati sapi","lidah sapi","dendeng sapi","kornet","kikil",
    "daging kambing","iga kambing","abon","otak otak","bakso","sosis",
    # Telur, Tahu, Tempe
    "telur","tahu","tempe","oncom","tofu","kembang tahu","kulit tahu",
    # Sayuran Hijau
    "kangkung","bayam","genjer","caisim","pokcoy","kalian","sawi hijau","sawi putih",
    "sawi asin","kol","selada air","leunca","lembayung","daun singkong","daun katuk",
    "daun melinjo","daun kemangi","kemangi","daun labu","daun kucai","daun pandan",
    "daun bawang","seledri","peterseli","daun kenikir","daun ubi jalar","daun jambu",
    "daun kari","daun pepaya","daun pisang","daun salam","daun jeruk","daun kunyit",
    "pakis","sedap malam","bunga pepaya","bunga turi putih","okra","zucchini",
    "brokoli","kembang kol","lamtoro",
    # Sayuran & Umbi
    "wortel","kentang","tomat","paprika","buncis","terung","pare","oyong","labu siam",
    "labu kuning","labu air","mentimun","taoge","rebung","kecipir","kapri","kacang panjang",
    "jagung muda","jagung manis","jagung putren","cuciwis","kaulian","tekokak","jantung pisang",
    "pepaya muda","nangka","nanas","bengkuang","singkong","ubi jalar","ubi merah","ubi ungu",
    "talas","lobak","sukun","petai","buah melinjo","bawang bombai","bawang goreng",
    # Jamur
    "jamur kuping","jamur merang","jamur tiram","jamur shitake","jamur enoki",
    "jamur kancing","jamur hioko",
    # Bumbu Dasar
    "bawang merah","bawang putih","cabai rawit","cabai keriting",
    "cabai merah besar","cabai hijau besar","garam","gula pasir","gula merah",
    "merica","lada","ketumbar","kunyit","jahe","lengkuas","kemiri","terasi",
    "kencur","jinten","jintan","pala","cengkih","kapulaga","kayu manis",
    "serai","temu kunci","kluwak","keluak","kecombrang",
    # Saus, Kecap
    "kecap manis","kecap asin","kecap ikan","saus tomat","saus sambal","saus tiram",
    "saus steak","saus teriyaki","saus barbeque","saus cabai","pasta tomat","tauco","taoco",
    "terasi","petis udang","bumbu gulai instan","bumbu rendang instan","bumbu kare instan",
    "bubuk kari","oregano bubuk","tabasco","madu","cuka","asam jawa","asam kandis",
    "belimbing wuluh","belimbing sayur","jeruk nipis","jeruk limo","angciu",
    # Minyak, Lemak & Cair
    "minyak goreng","minyak wijen","minyak zaitun","margarin","santan","susu","keju",
    "mayones","air","kaldu ayam","kaldu sapi","kaldu bubuk","air kelapa muda","kelapa parut",
    # Karbohidrat & Tepung
    "beras","nasi putih","tepung","tepung terigu","tepung beras","tepung kanji",
    "tepung maizena","tepung panir","tepung roti","tepung bumbu","baking powder","soda kue",
    "mi","bihun","soun","havermut","misoa","macaroni","spaghetti","kwetiau","roti tawar",
    # Kacang
    "kacang merah","kacang tanah","kacang polong","kacang tolo","kacang panjang",
    "kacang mede","kacang mete","selai kacang",
    # Kulit, Produk Olahan
    "kulit martabak","kulit pangsit","kulit melinjo","kulit lumpia",
    "kerupuk kulit","kerupuk udang","otak otak","dendeng sapi","kornet","abon",
    "kentang rendang","nori","kapur sirih","lokio",
    # Lainnya
    "daun papaya","lada","kapri","kapur sirih","taoco","kecipir","rebung",
    "kaulian","baking powder","kluwak","kayu manis","lembayung","bunga turi putih",
    "lidah sapi","kapulaga","daun pisang","daun pandan","daun kari","daun jambu",
    "angciu","soda kue","pasta tomat","oregano bubuk","tabasco","nori","lamtoro",
]

BAHAN_FLAT = sorted(set(BAHAN_KATEGORI_FLAT))

in_kanonik = []
not_in_kanonik = []

for b in BAHAN_FLAT:
    if b in SATUAN_KANONIK:
        in_kanonik.append(f"  {b:40s} → {SATUAN_KANONIK[b]}")
    else:
        not_in_kanonik.append(b)

print(f"\nAda di SATUAN_KANONIK ({len(in_kanonik)}):")
for line in in_kanonik:
    print(line)

# Identify which bahan are "takaran bebas" candidates
# These are bahan that typically appear without quantities
FREE_BAHAN = [
    'garam', 'minyak goreng', 'minyak wijen', 'minyak zaitun', 
    'margarin', 'lada', 'merica', 'gula pasir', 'gula merah',
]

print(f"\nBahan takaran bebas (tidak perlu input jumlah di UI):")
for b in FREE_BAHAN:
    kanonik = SATUAN_KANONIK.get(b, None)
    print(f"  {b:30s} SATUAN_KANONIK: {kanonik or '(tidak ada)'}")

print("\n\nDIAGNOSTIC 2 COMPLETE!")
