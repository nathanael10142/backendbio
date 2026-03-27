import sqlite3

# Créer une table de mapping entre les IDs du terminal et les IDs de la base
db = sqlite3.connect('test_local.db')
cursor = db.cursor()

# Créer la table de mapping si elle n'existe pas
cursor.execute('''
CREATE TABLE IF NOT EXISTS terminal_id_mapping (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    terminal_raw_id TEXT NOT NULL,
    database_employee_id TEXT NOT NULL,
    employee_name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(terminal_raw_id)
)
''')

# Mapping basé sur votre terminal
mappings = [
    ('22859516', '00000005', 'Antoine Kalonji'),  # Le terminal envoie 22859516 mais c'est l'employé 00000005
    ('859516', '00000005', 'Antoine Kalonji'),    # Parfois le terminal envoie une version courte
]

# Insérer les mappings
for terminal_id, db_id, name in mappings:
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO terminal_id_mapping 
            (terminal_raw_id, database_employee_id, employee_name) 
            VALUES (?, ?, ?)
        ''', (terminal_id, db_id, name))
        print(f"✅ Mapping créé: {terminal_id} -> {db_id} ({name})")
    except Exception as e:
        print(f"❌ Erreur mapping {terminal_id}: {e}")

db.commit()

# Afficher les mappings
print("\n📋 MAPPINGS ACTUELS:")
cursor.execute('SELECT terminal_raw_id, database_employee_id, employee_name FROM terminal_id_mapping')
for terminal_id, db_id, name in cursor.fetchall():
    print(f"   • {terminal_id} -> {db_id} ({name})")

db.close()
