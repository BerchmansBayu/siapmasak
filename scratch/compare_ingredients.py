import re
import sys
import os

# Append the project root to path
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/..'))

from app import app
from models.recipe import get_all_resep

def main():
    content = open('static/js/search.js', encoding='utf-8').read()
    m = re.search(r'const BAHAN_KATEGORI = (\{.*?\});', content, re.DOTALL)
    if not m:
        print("Could not find BAHAN_KATEGORI in search.js")
        return
        
    js_block = m.group(1)
    
    # Extract all string literals inside the dictionary values (the lists)
    # Let's find all double-quoted strings inside the list values
    # We can split the block by category keys, or just look for all double-quoted words.
    # But wait, category keys also have double quotes! e.g., "🐟 Ikan & Seafood"
    # Category keys contain non-ascii emojis or spaces, but some might not.
    # A safer way: parse line by line and ignore lines that end with ":" (keys)
    js_ingredients = set()
    for line in js_block.split('\n'):
        line_stripped = line.strip()
        if line_stripped.endswith(':') or line_stripped.endswith(':{') or line_stripped.endswith('{'):
            continue
        # Find all double-quoted strings
        strs = re.findall(r'"([^"]+)"', line_stripped)
        js_ingredients.update(strs)
        
    print('Count of ingredients in JS BAHAN_KATEGORI parsed correctly:', len(js_ingredients))
    
    app.app_context().push()
    reseps = get_all_resep()
    db_ingredients = set()
    for r in reseps:
        B_str = r.get('bahan_processed', '') or ''
        db_ingredients.update(b.strip() for b in B_str.split(',') if b.strip())
        
    print('Count of unique ingredients in DB:', len(db_ingredients))
    
    missing_in_js = db_ingredients - js_ingredients
    print('Total missing in JS:', len(missing_in_js))
    print('Missing in JS (sample 40):', sorted(list(missing_in_js))[:40])
    
    extra_in_js = js_ingredients - db_ingredients
    print('Extra in JS (not in DB, sample 40):', sorted(list(extra_in_js))[:40])

if __name__ == '__main__':
    main()
