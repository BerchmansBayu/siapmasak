import json
import re
from app import app
from models.recipe import get_all_resep

BAHAN_KATEGORI = {
  "🐟 Ikan & Seafood": [
    "ikan","teri","sarden","udang","cumi","kerang","kepiting","ebi",
    "udang jerbung","udang rebon","daging kerang","juhi","belut","rajungan",
    "petis udang","nori","daging sukiyaki",
    "bandeng","kakap","lele","seafood"
  ],
  "🍖 Daging & Unggas": [
    "daging ayam","sayap ayam","hati ampela ayam","ceker ayam","usus ayam",
    "jantung ayam","kulit ayam","daging bebek",
    "iga sapi","daging sapi","kikir sapi","buntut sapi","paru sapi",
    "hati sapi","lidah sapi","dendeng sapi","kornet","kikil",
    "daging kambing","iga kambing",
    "abon","otak otak","bakso","sosis",
    "ayam","daging","sapi","bebek","kambing","sengkel","tetelan","jeroan"
  ],
  "🥚 Telur, Tahu & Tempe": [
    "telur","tahu","tempe","oncom","tofu","kembang tahu","kulit tahu"
  ],
  "🌿 Sayuran Hijau & Daun": [
    "kangkung","bayam","genjer","caisim","pokcoy","kalian","sawi hijau","sawi putih",
    "sawi asin","kol","selada air","leunca","lembayung","daun singkong","daun katuk",
    "daun melinjo","daun kemangi","kemangi","daun labu","daun kucai","daun pandan",
    "daun bawang","seledri","peterseli","daun kenikir","daun ubi jalar","daun jambu",
    "daun kari","daun pepaya","daun pisang","daun salam","daun jeruk","daun kunyit",
    "pakis","sedap malam","bunga pepaya","bunga turi putih","okra","zucchini",
    "brokoli","kembang kol","lamtoro",
    "daun","bokcoy","bok coy","pok coy","kailan"
  ],
  "🥕 Sayuran & Umbi": [
    "wortel","kentang","tomat","paprika","buncis","terung","pare","oyong","labu siam",
    "labu kuning","labu air","mentimun","taoge","rebung","kecipir","kapri","kacang panjang",
    "jagung muda","jagung manis","jagung putren","cuciwis","kaulian","tekokak","jantung pisang",
    "pepaya muda","nangka","nanas","bengkuang","singkong","ubi jalar","ubi merah","ubi ungu",
    "talas","lobak","sukun","petai","buah melinjo","bawang bombai","bawang goreng",
    "jengkol","kecambah","melinjo","pisang"
  ],
  "🍄 Jamur": [
    "jamur kuping","jamur merang","jamur tiram","jamur shitake","jamur enoki",
    "jamur kancing","jamur hioko"
  ],
  "🌶️ Bumbu Dasar & Rempah": [
    "bawang merah","bawang putih","cabai rawit","cabai keriting",
    "cabai merah besar","cabai hijau besar","garam","gula pasir","gula merah",
    "merica","lada","ketumbar","kunyit","jahe","lengkuas","kemiri","terasi",
    "kencur","jinten","jintan","pala","cengkih","kapulaga","kayu manis",
    "serai","temu kunci","kluwak","keluak","kecombrang",
    "cabai","bawang","adas","ngo hiong","kecur","kuntir","keluwak","pasir","wijen","gula"
  ],
  "🫙 Saus, Kecap & Bumbu Olahan": [
    "kecap manis","kecap asin","kecap ikan","saus tomat","saus sambal","saus tiram",
    "saus steak","saus teriyaki","saus barbeque","saus cabai","pasta tomat","tauco","taoco",
    "terasi","petis udang","bumbu gulai instan","bumbu rendang instan","bumbu kare instan",
    "bubuk kari","oregano bubuk","tabasco","madu","cuka","asam jawa","asam kandis",
    "belimbing wuluh","belimbing sayur","jeruk nipis","jeruk limo","angciu",
    "ang ciu","kecap","sambal","saus"
  ],
  "🥛 Minyak, Lemak & Cair": [
    "minyak goreng","minyak wijen","minyak zaitun","margarin","santan","susu","keju",
    "mayones","air","kaldu ayam","kaldu sapi","kaldu bubuk","air kelapa muda","kelapa parut",
    "es","kaldu","kelapa","mentega","minyak","mnyak","penyedap","menumis"
  ],
  "🌾 Karbohidrat & Tepung": [
    "beras","nasi putih","tepung","tepung terigu","tepung beras","tepung kanji",
    "tepung maizena","tepung panir","tepung roti","tepung bumbu","baking powder","soda kue",
    "mi","bihun","soun","havermut","misoa","macaroni","spaghetti","kwetiau","roti tawar",
    "maizena","makaroni"
  ],
  "🥜 Kacang-kacangan": [
    "kacang merah","kacang tanah","kacang polong","kacang tolo","kacang panjang",
    "kacang mede","kacang mete","selai kacang"
  ],
  "🍱 Kulit, Produk Olahan & Lain": [
    "kulit martabak","kulit pangsit","kulit melinjo","kulit lumpia",
    "kerupuk kulit","kerupuk udang","otak otak","dendeng sapi","kornet","abon",
    "kentang rendang","nori","kapur sirih","lokio",
    "krecek","otak-otak"
  ],
  "🧄 Lainnya": []
}

def escape_regex(string):
    return re.escape(string)

def run():
    with app.app_context():
        resep = get_all_resep()
        db_bahan = sorted(list({b.strip() for r in resep for b in r.get('bahan_processed', '').split(',') if b.strip()}))
        
        new_kategori = {kat: [] for kat in BAHAN_KATEGORI.keys()}
        
        for item in db_bahan:
            best_category = "🧄 Lainnya"
            best_match_length = 0
            
            for kat, list_items in BAHAN_KATEGORI.items():
                if kat != "🧄 Lainnya":
                    for cat_item in list_items:
                        cat_item_lower = cat_item.lower()
                        if item == cat_item_lower:
                            best_category = kat
                            best_match_length = 9999
                        elif cat_item_lower in item:
                            pattern = r'\b' + escape_regex(cat_item_lower) + r'\b'
                            if re.search(pattern, item):
                                if len(cat_item_lower) > best_match_length:
                                    best_category = kat
                                    best_match_length = len(cat_item_lower)
            
            new_kategori[best_category].append(item)
            
        with open("scratch/categorization_report.txt", "w", encoding="utf-8") as f:
            for kat, items in new_kategori.items():
                f.write(f"=== {kat} ({len(items)} items) ===\n")
                for item in items:
                    f.write(f"  - {item}\n")
                f.write("\n")

if __name__ == '__main__':
    run()
