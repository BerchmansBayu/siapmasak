import sys
sys.path.insert(0, '.')
import json
from app import create_app
from models.recipe import get_db
from services.preprocessing import preprocess_resep_with_log, set_to_string

app = create_app()
with app.app_context():
    db = get_db()
    with db.cursor() as cur:
        # 1. Alter Table
        print("Altering table 'resep'...")
        cur.execute("DESCRIBE resep")
        columns = {col['Field']: col for col in cur.fetchall()}
        
        # Columns to drop
        cols_to_drop = ['kategori_bahan', 'rasa_dominan', 'jumlah_bahan', 'teknik_masak']
        for col in cols_to_drop:
            if col in columns:
                print(f"Dropping column: {col}")
                cur.execute(f"ALTER TABLE resep DROP COLUMN {col}")
        
        # Columns to add
        if 'porsi_dasar' not in columns:
            print("Adding column: porsi_dasar")
            cur.execute("ALTER TABLE resep ADD COLUMN porsi_dasar INT DEFAULT 4 COMMENT 'Hasil T12: angka porsi dasar P₀'")
        if 'bahan_terukur' not in columns:
            print("Adding column: bahan_terukur")
            cur.execute("ALTER TABLE resep ADD COLUMN bahan_terukur TEXT COMMENT 'JSON list [{nama, jumlah, satuan}]'")
            
        print("Table altered successfully. Now fetching recipes to re-preprocess...")
        
        # 2. Fetch all recipes
        cur.execute("SELECT id_resep, nama_resep, bahan_mentah FROM resep")
        recipes = cur.fetchall()
        print(f"Found {len(recipes)} recipes. Starting reprocessing...")
        
        # 3. Process and update
        updated_count = 0
        for r in recipes:
            id_resep = r['id_resep']
            nama_resep = r['nama_resep']
            bahan_raw = r['bahan_mentah'] or ''
            
            preprocess_row = {
                'nama_resep': nama_resep,
                'bahan_mentah': bahan_raw,
                'porsi': '',
            }
            
            result, _ = preprocess_resep_with_log(preprocess_row)
            
            bahan_processed_str = set_to_string(result['B_r'])
            bahan_terukur_json = json.dumps(result['B_r_T'], ensure_ascii=False)
            porsi_dasar = result['P0']
            
            cur.execute("""
                UPDATE resep
                SET porsi_dasar = %s,
                    bahan_processed = %s,
                    bahan_terukur = %s
                WHERE id_resep = %s
            """, (porsi_dasar, bahan_processed_str, bahan_terukur_json, id_resep))
            updated_count += 1
            if updated_count % 100 == 0:
                print(f"Processed {updated_count}/{len(recipes)} recipes...")
                
        print(f"Migration and reprocessing complete. Updated {updated_count} recipes.")
