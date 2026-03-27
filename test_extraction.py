import sqlite3

db = sqlite3.connect('test_local.db')
cursor = db.cursor()

# Récupérer les raw_data des logs récents
cursor.execute('SELECT raw_data FROM rejected_logs ORDER BY created_at DESC LIMIT 3')
logs = cursor.fetchall()

print("TEST D'EXTRACTION D'ID AVEC LES DONNÉES BRUTES:")

for i, (raw_data,) in enumerate(logs, 1):
    print(f"\n🔍 Test {i}:")
    print(f"Raw data: {raw_data}")
    
    # Extraire les données hex du raw_data
    if isinstance(raw_data, str) and 'raw_data' in raw_data:
        # Parser le dictionnaire pour trouver les données hex
        import re
        hex_match = re.search(r'raw_data[\'"]?\s*:\s*[\'"]([^\'"]+)[\'"]', raw_data)
        if hex_match:
            hex_data = hex_match.group(1)
            print(f"Hex trouvé: {hex_data}")
            
            # Convertir en bytes et tester l'extraction
            try:
                raw_bytes = bytes.fromhex(hex_data)
                print(f"Bytes: {raw_bytes}")
                
                # Chercher des patterns numériques
                for j in range(len(raw_bytes) - 7):
                    candidate = raw_bytes[j:j+8]
                    if all(48 <= b <= 57 for b in candidate):  # Tous des chiffres
                        emp_no = candidate.decode('ascii')
                        emp_no_formatted = emp_no.zfill(8)
                        print(f"  ✅ ID trouvé à position {j}: {emp_no} -> {emp_no_formatted}")
                
                # Chercher des IDs plus courts
                for length in range(1, 8):
                    for j in range(len(raw_bytes) - length + 1):
                        candidate = raw_bytes[j:j+length]
                        if all(48 <= b <= 57 for b in candidate):
                            emp_no = candidate.decode('ascii')
                            emp_no_formatted = emp_no.zfill(8)
                            print(f"  ✅ ID court ({length}) à position {j}: {emp_no} -> {emp_no_formatted}")
                            if emp_no in ['5', '1', '2', '3', '4']:  # IDs de test
                                print(f"  🎯 ID DE TEST TROUVÉ: {emp_no_formatted}")
                                
            except Exception as e:
                print(f"Erreur conversion: {e}")

db.close()
