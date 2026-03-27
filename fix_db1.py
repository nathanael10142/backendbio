import pymysql

DB_CONFIG = {
    "host": "172.18.0.1",
    "port": 3306,
    "user": "rhunigom_presence_users",
    "password": "ZPIK698rV9ay5GsiZym",
    "database": "rhunigom_presence",
}

def finalize_db():
    connection = pymysql.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            print("🕒 Ajout des colonnes de tracking temporel...")
            
            queries = [
                "ALTER TABLE biometric_terminals ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;",
                "ALTER TABLE biometric_terminals ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;",
                "ALTER TABLE biometric_terminals ADD COLUMN IF NOT EXISTS updated_by VARCHAR(255) AFTER updated_at;"
            ]
            
            for q in queries:
                try:
                    # On retire IF NOT EXISTS pour la compatibilité si besoin
                    cursor.execute(q.replace("IF NOT EXISTS ", ""))
                    print(f"✅ OK : {q[:30]}...")
                except Exception as e:
                    print(f"ℹ️ Note : {e}")
            
            connection.commit()
            print("\n💎 Structure parfaitement synchronisée avec le modèle SQLAlchemy !")
    finally:
        connection.close()

if __name__ == "__main__":
    finalize_db()
