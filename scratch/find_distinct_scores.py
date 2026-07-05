import os
import sys

# Add workspace root to python path to access models
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models.recipe import get_all_resep
from services.pipeline import run_recommendation_pipeline

def main():
    app = create_app()
    with app.app_context():
        # Input ingredients
        inputs = [
            "bawang putih", "bawang merah", "garam", "gula pasir", "minyak goreng", 
            "daging ayam", "cabai rawit", "tomat", "telur", "kentang", "wortel", 
            "daun bawang"
        ]
        
        bahan_input = [{"nama": b, "jumlah": 1.0, "satuan": "butir"} for b in inputs]
        
        semua = get_all_resep()
        res = run_recommendation_pipeline(bahan_input, semua)
        
        hasil = res.get('hasil', [])
        print("TOP 10 RECIPES FROM PIPELINE:")
        for idx, r in enumerate(hasil[:10]):
            print(f"{idx+1}. {r['nama_resep']}")
            print(f"   Rank: {r['rank']}")
            print(f"   Jaccard: {r['jaccard']:.4f}")
            print(f"   IM: {r['ingredient_matching']:.4f}")
            print(f"   Hybrid: {r['hybrid_score']:.4f}")
            print(f"   Bahan Kurang: {r['bahan_kurang']}")
            print("-" * 50)

if __name__ == '__main__':
    main()
