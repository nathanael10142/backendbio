#!/usr/bin/env python3
"""
Script to initialize UNIGOM database users and databases
"""

import pymysql
import sys

def execute_sql_script():
    """Execute the database initialization script"""
    
    # Try different root passwords
    root_passwords = ['', 'root', 'password', 'mysql', '1234']
    
    for password in root_passwords:
        try:
            connection = pymysql.connect(
                host='localhost',
                user='root',
                password=password,
                charset='utf8mb4'
            )
            if password:
                print(f"✅ Connecté avec root (mot de passe: {'*' * len(password)})")
            else:
                print("✅ Connecté avec root (sans mot de passe)")
            break
        except pymysql.err.OperationalError as e:
            continue
    else:
        print("❌ Impossible de se connecter à MySQL avec root")
        print("Veuillez vérifier que MySQL est en cours d'exécution")
        print("Essayez de vous connecter manuellement à MySQL pour vérifier le mot de passe root")
        return False
    
    try:
        with connection.cursor() as cursor:
            # Read and execute the SQL script
            with open('scripts/init_database_users.sql', 'r', encoding='utf-8') as f:
                sql_script = f.read()
            
            # Split by semicolon and execute each statement
            statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]
            
            for statement in statements:
                if statement:
                    try:
                        cursor.execute(statement)
                        print(f"✅ Exécuté: {statement[:50]}...")
                    except pymysql.Error as e:
                        print(f"⚠️ Erreur sur: {statement[:50]}... - {e}")
            
            connection.commit()
            print("🎉 Initialisation de la base de données terminée!")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de l'exécution du script: {e}")
        return False
    finally:
        connection.close()

def test_connections():
    """Test the database connections with the new users"""
    
    print("\n🔍 Test des connexions...")
    
    # Test production database
    try:
        connection = pymysql.connect(
            host='localhost',
            user='rhunigom_sgad_unigom',
            password='ZgEjd47Qf3wRaDSStYeF7vG5eEVf5UjzIkX1nMbA3gTtkBMXKkoBCBwb2Z3euRYJPsC4SKJtk',
            database='rhunigom__database_production',
            charset='utf8mb4'
        )
        connection.close()
        print("✅ Connexion base de production (SGAD): OK")
    except Exception as e:
        print(f"❌ Connexion base de production (SGAD): {e}")
    
    # Test presence database
    try:
        connection = pymysql.connect(
            host='localhost',
            user='rhunigom_presence_users',
            password='ZPIK698rV9ay5GsiZym',
            database='rhunigom_presence',
            charset='utf8mb4'
        )
        connection.close()
        print("✅ Connexion base de présence (Biométrie): OK")
    except Exception as e:
        print(f"❌ Connexion base de présence (Biométrie): {e}")

if __name__ == "__main__":
    print("🚀 Initialisation des bases de données UNIGOM...")
    
    if execute_sql_script():
        test_connections()
        print("\n🎯 Vous pouvez maintenant redémarrer le serveur backend!")
    else:
        print("\n❌ L'initialisation a échoué. Veuillez vérifier les logs ci-dessus.")
