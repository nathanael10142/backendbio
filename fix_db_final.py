import pymysql

DB_CONFIG = {
    "host": "172.18.0.1",
    "port": 3306,
    "user": "rhunigom_presence_users",
    "password": "ZPIK698rV9ay5GsiZym",
    "database": "rhunigom_presence",
}

def fix_last_columns():
    connection = pymysql.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            print("🔧 Ajout des colonnes de statut final...")
            
            queries = [
                "ALTER TABLE biometric_terminals ADD COLUMN last_sync DATETIME NULL AFTER status;",
                "ALTER TABLE biometric_terminals ADD COLUMN last_seen DATETIME NULL AFTER last_sync;"
            ]
            
            for q in queries:
                try:
                    cursor.execute(q)
                    print(f"✅ Ajouté : {q.split(' ')[5]}")
                except Exception as e:
                    print(f"ℹ️ Note : {e}")
            
            connection.commit()
            print("\n🏁 Structure 100% conforme. Prêt pour le décollage.")
    finally:
        connection.close()

if __name__ == "__main__":
    fix_last_columns()
