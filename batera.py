import pymysql

DB_CONFIG = {
    "host": "172.18.0.1",
    "port": 3306,
    "user": "rhunigom_presence_users",
    "password": "ZPIK698rV9ay5GsiZym",
    "database": "rhunigom_presence",
}

def seed_terminal():
    connection = pymysql.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO biometric_terminals 
            (name, location, ip, serial_number, enabled, ehome_port, ehome_server_ip, ehome_device_account, ehome_key)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            # On ajoute l'IP ici (3ème argument)
            values = (
                "Terminal Entrée KINYUMBA", 
                "Portail Principal", 
                "0.0.0.0",  # Valeur par défaut pour l'IP
                "HIK001", 
                True, 
                7660, 
                "95.216.18.174", 
                "Unigom", 
                "Unigom2026"
            )
            
            cursor.execute(sql, values)
            connection.commit()
            print("🚀 Terminal 'HIK001' ajouté avec succès !")
    except Exception as e:
        print(f"❌ Erreur : {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    seed_terminal()
