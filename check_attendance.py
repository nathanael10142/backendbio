import sqlite3

db = sqlite3.connect('test_local.db')
cursor = db.cursor()

print("📊 VÉRIFICATION DES POINTAGES ENREGISTRÉS:")

# Vérifier les enregistrements de présence
cursor.execute('''
SELECT agent_uuid, date, time_in, status, created_at 
FROM attendances 
ORDER BY created_at DESC 
LIMIT 5
''')

attendances = cursor.fetchall()

if attendances:
    for agent_uuid, date, time_in, status, created_at in attendances:
        print(f"  • {agent_uuid} | {date} | {time_in} | {status} | {created_at}")
else:
    print("  Aucun pointage trouvé")

# Vérifier l'agent correspondant
print("\n👤 AGENT CORRESPONDANT:")
cursor.execute('SELECT id, matricule, nom, postnom FROM agents WHERE matricule = ?', ('00000005',))
agent = cursor.fetchone()

if agent:
    agent_id, matricule, nom, postnom = agent
    print(f"  • {agent_id} | {matricule} | {nom} {postnom}")

db.close()
