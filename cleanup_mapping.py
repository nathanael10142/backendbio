import sqlite3

# Supprimer la table de mapping inutile
db = sqlite3.connect('test_local.db')
cursor = db.cursor()

print("🗑️ SUPPRESSION DE L'ANCIEN SYSTÈME DE MAPPING:")

# Supprimer la table
cursor.execute('DROP TABLE IF EXISTS terminal_id_mapping')
db.commit()

print("✅ Table terminal_id_mapping supprimée")

# Vérifier les tables restantes
cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = cursor.fetchall()
print("\n📋 Tables restantes:")
for table in tables:
    print(f"  • {table[0]}")

db.close()
