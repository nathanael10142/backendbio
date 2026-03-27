#!/usr/bin/env python3
"""
Script de test pour vérifier que les champs EHOME sont bien récupérés
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import get_presence_db
from app.models.biometric import BiometricTerminal

def test_ehome_fields():
    """Test que les champs EHOME sont présents dans la base de données"""
    try:
        db = next(get_presence_db())
        
        # Récupérer tous les terminaux
        terminals = db.query(BiometricTerminal).all()
        
        print("🔍 Test des champs EHOME dans la base de données:")
        print("=" * 60)
        
        for terminal in terminals:
            print(f"\n📟 Terminal: {terminal.id}")
            print(f"   Nom: {terminal.name}")
            print(f"   IP: {terminal.ip}")
            print(f"   Port TCP: {terminal.port}")
            print(f"   🏠 Port EHOME: {terminal.ehome_port}")
            print(f"   🌐 Serveur EHOME: {terminal.ehome_server_ip}")
            print(f"   👤 Compte Appareil: {terminal.ehome_device_account}")
            print(f"   🔑 Clé EHOME: {'*' * len(terminal.ehome_key) if terminal.ehome_key else 'None'}")
            print(f"   Campus: {terminal.config.get('campus') if terminal.config and isinstance(terminal.config, dict) else 'Non défini'}")
            
            # Vérifier si les champs EHOME sont définis
            ehome_complete = all([
                terminal.ehome_port,
                terminal.ehome_server_ip,
                terminal.ehome_device_account,
                terminal.ehome_key
            ])
            
            status = "✅ Complet" if ehome_complete else "⚠️ Incomplet"
            print(f"   Status EHOME: {status}")
        
        print(f"\n📊 Total terminaux: {len(terminals)}")
        
        # Vérifier le terminal mugunga spécifiquement
        mugunga = db.query(BiometricTerminal).filter(BiometricTerminal.id == 'mugunga').first()
        if mugunga:
            print(f"\n🎯 Test spécifique pour 'mugunga':")
            print(f"   Port EHOME: {mugunga.ehome_port}")
            print(f"   Serveur EHOME: {mugunga.ehome_server_ip}")
            print(f"   Compte: {mugunga.ehome_device_account}")
            print(f"   Clé: {'Définie' if mugunga.ehome_key else 'Non définie'}")
        
        db.close()
        print("\n✅ Test terminé avec succès!")
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ehome_fields()
