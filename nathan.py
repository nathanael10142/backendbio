import pymysql

DB_CONFIG = {
    "host": "172.18.0.1",
    "port": 3306,
    "user": "rhunigom_presence_users",
    "password": "ZPIK698rV9ay5GsiZym",
    "database": "rhunigom_presence",
}

def fix_id_auto_increment():
    connection = pymysql.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            print("🔧 Application de l'AUTO_INCREMENT sur l'ID existant...")
            
            # On change juste le type et l'attribut sans redéclarer PRIMARY KEY
            sql = "ALTER TABLE biometric_terminals MODIFY id INT NOT NULL AUTO_INCREMENT;"
            
            cursor.execute(sql)
            connection.commit()
            print("✅ ID est maintenant en auto-incrément !")
    except Exception as e:
        print(f"❌ Erreur : {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    fix_id_auto_increment()
