import pymysql

DB_CONFIG = {
    "host": "172.18.0.1",
    "port": 3306,
    "user": "rhunigom_presence_users",
    "password": "ZPIK698rV9ay5GsiZym",
    "database": "rhunigom_presence",
}

def fix_id_column():
    connection = pymysql.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            print("🔧 Transformation de la colonne ID en AUTO_INCREMENT...")
            
            # On s'assure que l'ID est bien la clé primaire et qu'il s'incrémente seul
            sql = "ALTER TABLE biometric_terminals MODIFY COLUMN id INT AUTO_INCREMENT PRIMARY KEY;"
            
            cursor.execute(sql)
            connection.commit()
            print("✅ Succès ! L'ID est maintenant automatique.")
    except Exception as e:
        print(f"❌ Erreur lors de la modification : {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    fix_id_column()
