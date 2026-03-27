import sqlite3
import re

# Récupérer les raw_data des logs récents
db = sqlite3.connect('test_local.db')
cursor = db.cursor()

cursor.execute('SELECT raw_data FROM rejected_logs ORDER BY created_at DESC LIMIT 3')
logs = cursor.fetchall()

print("🔍 ANALYSE DÉTAILLÉE DES DONNÉES BRUTES POUR TROUVER 00000005:")

for i, (raw_data,) in enumerate(logs, 1):
    print(f"\n📋 LOG {i}:")
    print(f"Raw data: {raw_data[:100]}...")
    
    # Extraire les données hex
    hex_match = re.search(r'raw_data[\'"]?\s*:\s*[\'"]([^\'"]+)[\'"]', raw_data)
    if hex_match:
        hex_data = hex_match.group(1)
        print(f"Hex: {hex_data}")
        
        # Convertir en bytes
        raw_bytes = bytes.fromhex(hex_data)
        
        # Chercher spécifiquement les patterns qui pourraient contenir 00000005
        print(f"\n🔍 RECHERCHE DE 00000005:")
        
        # Méthode 1: Chercher "5" suivi de zéros
        hex_5 = "35"  # ASCII de "5"
        hex_0 = "30"  # ASCII de "0"
        pattern_5_zeros = f"35{hex_0 * 7}"  # "5" + 7 zéros
        
        if pattern_5_zeros in hex_data:
            pos = hex_data.find(pattern_5_zeros)
            print(f"  ✅ Trouvé '5' + 7 zéros à position {pos}: {hex_data[pos:pos+16]}")
        
        # Méthode 2: Chercher 8 zéros puis "5"
        pattern_zeros_5 = f"{hex_0 * 7}35"  # 7 zéros + "5"
        if pattern_zeros_5 in hex_data:
            pos = hex_data.find(pattern_zeros_5)
            print(f"  ✅ Trouvé 7 zéros + '5' à position {pos}: {hex_data[pos:pos+16]}")
        
        # Méthode 3: Analyser byte par byte
        print(f"\n🔍 ANALYSE BYTE PAR BYTE:")
        for j in range(len(raw_bytes) - 7):
            chunk = raw_bytes[j:j+8]
            chunk_str = chunk.decode('ascii', errors='ignore')
            
            # Si le chunk contient "5" et des zéros
            if '5' in chunk_str and chunk_str.count('0') >= 6:
                print(f"  🎯 Position {j}: {chunk.hex()} = '{chunk_str}'")
                
                # Essayer de formatter
                clean_id = ''.join(c for c in chunk_str if c.isdigit())
                if clean_id and '5' in clean_id:
                    formatted_id = clean_id.zfill(8)
                    print(f"    📝 ID formaté: {formatted_id}")
        
        # Méthode 4: Chercher le chiffre "5" seul et l'entourer de zéros
        print(f"\n🔍 RECHERCHE DU CHIFFRE '5' SEUL:")
        for j in range(len(raw_bytes)):
            if raw_bytes[j] == 53:  # ASCII de "5"
                print(f"  📍 Chiffre '5' trouvé à position {j}")
                
                # Regarder les bytes autour
                start = max(0, j - 10)
                end = min(len(raw_bytes), j + 10)
                context = raw_bytes[start:end]
                context_str = context.decode('ascii', errors='ignore')
                print(f"    Contexte: '{context_str}'")
                
                # Extraire les chiffres autour
                digits = ''.join(c for c in context_str if c.isdigit())
                if digits:
                    formatted = digits.zfill(8)
                    print(f"    📝 Formaté: {formatted}")

db.close()
