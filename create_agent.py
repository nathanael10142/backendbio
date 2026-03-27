import sqlite3
from datetime import datetime

db = sqlite3.connect('test_local.db')
cursor = db.cursor()

# Vérifier si l'agent existe pour l'employé 22859516
cursor.execute('SELECT id, matricule, nom FROM agents WHERE matricule = ?', ('22859516',))
agent = cursor.fetchone()

if agent:
    print(f"✅ Agent existe: {agent[0]} | Matricule: {agent[1]} | Nom: {agent[2]}")
else:
    print("❌ Agent n'existe pas, création...")
    
    # Créer l'agent
    cursor.execute('''
        INSERT INTO agents (
            id, matricule, nom, postnom, prenom, email, telephone, 
            statut, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        f"agent-22859516",
        "22859516",
        "Terminal",
        "Test",
        "User",
        "terminal.22859516@unigom.com",
        "+24322859516",
        "actif",
        datetime.now(),
        datetime.now()
    ))
    
    db.commit()
    print("✅ Agent créé: agent-22859516")

# Afficher tous les agents
print("\n📋 LISTE DES AGENTS:")
cursor.execute('SELECT id, matricule, nom, statut FROM agents ORDER BY matricule')
agents = cursor.fetchall()

for agent_id, matricule, nom, statut in agents:
    print(f"   • {agent_id} - {matricule} - {nom} ({statut})")

db.close()
