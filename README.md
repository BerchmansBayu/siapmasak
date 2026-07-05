# SiapMasak — Panduan Setup & Jalankan

## 1. Setup Database MySQL

Buka MySQL Workbench, phpMyAdmin, atau command line MySQL, lalu jalankan:

```sql
-- Salin & jalankan isi file ini:
```
> **File:** `database/schema.sql`

Atau lewat command line (jika MySQL ada di PATH):
```bash
mysql -u root -p < database/schema.sql
```

---

## 2. Konfigurasi Database (jika kredensial berbeda)

Edit file `config.py`:
```python
MYSQL_HOST     = 'localhost'   # host MySQL
MYSQL_USER     = 'root'        # username MySQL
MYSQL_PASSWORD = ''            # password MySQL (kosong = tidak ada password)
MYSQL_DB       = 'siapmasak'   # nama database
```

---

## 3. Jalankan Aplikasi

```bash
cd C:\Users\ACER\Pictures\siapmasak
python app.py
```

Atau:
```bash
python -m flask run
```

Akses di browser: **http://localhost:5000**

---

## 4. Login Admin

URL: **http://localhost:5000/admin/login**
- Username: `admin`
- Password: `admin123`

---

## 5. Upload Data Resep

1. Login ke admin → **Upload Dataset**
2. Upload file `database/sample_resep.csv` (sudah disertakan)
3. Preview data → Konfirmasi → Import
4. Sistem akan otomatis preprocessing bahan

---

## 6. Struktur File

```
siapmasak/
├── app.py              ← Entry point (jalankan ini)
├── config.py           ← Konfigurasi DB & Admin
├── requirements.txt
├── database/
│   ├── schema.sql      ← DDL database (jalankan di MySQL)
│   └── sample_resep.csv ← 15 resep contoh
├── services/           ← Logic Layer (algoritma)
│   ├── preprocessing.py
│   ├── similarity.py   ← Jaccard, IM, Hybrid Score
│   ├── decision_support.py
│   ├── pipeline.py     ← IPO Pipeline
│   └── evaluation.py
├── routes/             ← Application Layer
│   ├── user.py
│   ├── admin.py
│   └── api.py          ← JSON API endpoints
├── models/recipe.py    ← Database queries
├── static/             ← CSS + JS
└── templates/          ← HTML (Jinja2)
    ├── base.html, admin_base.html
    ├── user/  (dashboard, search, detail)
    └── admin/ (login, dashboard, upload, recipes, evaluation)
```

---

## Catatan
- MySQL harus aktif sebelum menjalankan app
- Database `siapmasak` harus sudah dibuat via `schema.sql`
- Jika port 5000 sudah digunakan, ganti di `app.py`: `port=5001`
