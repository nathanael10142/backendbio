import re

def extract_employee_id(hex_data):
    """
    Extrait l'ID employé directement depuis la trame ASCII.
    Le terminal envoie maintenant l'ID en clair (format: 00000001)
    """
    try:
        # Convertir hex en bytes
        bytes_data = bytes.fromhex(hex_data)
        
        # Décoder en ASCII (ignorer les erreurs)
        decoded = bytes_data.decode('ascii', errors='ignore')
        
        # Chercher un pattern de 8 chiffres consécutifs
        match = re.search(r'\d{8}', decoded)
        if match:
            employee_id = match.group(0)
            print(f"✅ ID trouvé: {employee_id}")
            return employee_id
        
        # Si aucun pattern de 8 chiffres, chercher des patterns plus courts
        # et les formatter sur 8 chiffres
        for length in range(1, 8):
            pattern = f'\\d{{{length}}}'
            matches = re.findall(pattern, decoded)
            for match in matches:
                formatted_id = match.zfill(8)
                print(f"🔄 ID court trouvé: {match} -> {formatted_id}")
                return formatted_id
        
        print(f"❌ Aucun ID trouvé dans: {decoded}")
        return None
        
    except Exception as e:
        print(f"❌ Erreur extraction ID: {e}")
        return None

def test_extraction():
    """Test avec des exemples de données"""
    test_cases = [
        "1044010100094c32323835393531360c44532d4b3154383034424546037606556e69676f6d",
        "10440101000930000000300c44532d4b3154383034424546037606556e69676f6d",
        "10440101000930000000050c44532d4b3154383034424546037606556e69676f6d"
    ]
    
    print("🧪 TESTS D'EXTRACTION D'ID:")
    for i, hex_data in enumerate(test_cases, 1):
        print(f"\nTest {i}:")
        employee_id = extract_employee_id(hex_data)
        print(f"Résultat: {employee_id}")

if __name__ == "__main__":
    test_extraction()
