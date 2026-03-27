import sqlite3

db = sqlite3.connect('test_local.db')
cursor = db.cursor()

# Lister les tables
cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = cursor.fetchall()
print('TABLES:')
for table in tables:
    print(f'  {table[0]}')

# Vérifier les employés
for table_name in ['employees', 'presence_employees', 'employee']:
    try:
        cursor.execute(f'SELECT biometric_id, name FROM {table_name} WHERE biometric_id IS NOT NULL LIMIT 5')
        employees = cursor.fetchall()
        if employees:
            print(f'\nEMPLOYÉS dans {table_name}:')
            for emp_id, name in employees:
                print(f'  {emp_id} - {name}')
    except:
        pass

db.close()
