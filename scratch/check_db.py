import pymysql

try:
    conn = pymysql.connect(
        host='localhost',
        user='root',
        password='',
        charset='utf8mb4',
        autocommit=True
    )
    print("Successfully connected to MySQL host.")
    
    with conn.cursor() as cur:
        cur.execute("SHOW DATABASES LIKE 'siapmasak'")
        db_exists = cur.fetchone()
        if db_exists:
            print("Database 'siapmasak' exists.")
            cur.execute("USE siapmasak")
            cur.execute("SHOW TABLES LIKE 'resep'")
            table_exists = cur.fetchone()
            if table_exists:
                print("Table 'resep' exists.")
                cur.execute("DESCRIBE resep")
                columns = cur.fetchall()
                print("Columns in 'resep' table:")
                for col in columns:
                    print(f" - {col[0]}: {col[1]}")
            else:
                print("Table 'resep' DOES NOT exist.")
        else:
            print("Database 'siapmasak' DOES NOT exist.")
            
except Exception as e:
    print(f"Error connecting to database: {e}")
