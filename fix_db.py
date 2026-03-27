import pymysql

DB_CONFIG = {
    "host": "172.18.0.1",
    "port": 3306,
    "user": "rhunigom_presence_users",
    "password": "ZPIK698rV9ay5GsiZym",
    "database": "rhunigom_presence",
    "charset": "utf8mb4"
}

def sync_database():
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            print("🛠 Synchronisation ULTRA-PRO de 'biometric_terminals'...")
            
            # Requêtes avec tes valeurs par défaut spécifiques
            alter_queries = [
                "ALTER TABLE biometric_terminals ADD COLUMN ehome_port INT DEFAULT 7660 AFTER port;",
                "ALTER TABLE biometric_terminals ADD COLUMN ehome_server_ip VARCHAR(255) DEFAULT '95.216.18.174' AFTER ehome_port;",
                "ALTER TABLE biometric_terminals ADD COLUMN ehome_device_account VARCHAR(255) DEFAULT 'Unigom' AFTER ehome_server_ip;",
                "ALTER TABLE biometric_terminals ADD COLUMN ehome_key VARCHAR(255) DEFAULT 'Unigom2026' AFTER ehome_device_account;",
                "ALTER TABLE biometric_terminals ADD COLUMN device_model VARCHAR(255) AFTER ehome_key;",
                "ALTER TABLE biometric_terminals ADD COLUMN firmware_version VARCHAR(255) AFTER device_model;",
                "ALTER TABLE biometric_terminals ADD COLUMN serial_number VARCHAR(255) AFTER firmware_version;",
                "ALTER TABLE biometric_terminals ADD COLUMN battery_level INT DEFAULT 0 AFTER last_seen;",
                "ALTER TABLE biometric_terminals ADD COLUMN storage_used FLOAT DEFAULT 0.0 AFTER battery_level;",
                "ALTER TABLE biometric_terminals ADD COLUMN users_count INT DEFAULT 0 AFTER storage_used;",
                "ALTER TABLE biometric_terminals ADD COLUMN config JSON AFTER enabled;",
                "ALTER TABLE biometric_terminals ADD COLUMN updated_by VARCHAR(255) AFTER updated_at;"
            ]
            
            for query in alter_queries:
                try:
                    cursor.execute(query)
                    # Extraction du nom de la colonne pour le log
                    col_name = query.split('ADD COLUMN ')[1].split(' ')[0]
                    print(f"✅ Colonne ajoutée : {col_name}")
                except Exception as e:
                    if "Duplicate column name" in str(e):
                        col_name = query.split('ADD COLUMN ')[1].split(' ')[0]
                        print(f"ℹ️ Déjà présente : {col_name}")
                    else:
                        print(f"⚠️ Erreur : {e}")

            connection.commit()
            print("\n🚀 Base de données synchronisée avec les paramètres E-Home Unigom !")

    except Exception as e:
        print(f"❌ Erreur critique : {e}")
    finally:
        if connection:
            connection.close()

if __name__ == "__main__":
    sync_database()
