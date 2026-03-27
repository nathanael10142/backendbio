#!/usr/bin/env python3
"""
Script de démarrage local pour UNIGOM Biométrie
Utilise SQLite et configuration locale pour les tests
"""

import os
import sys
from pathlib import Path

# Ajouter le répertoire courant au PYTHONPATH
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Forcer l'utilisation du fichier .env.local
env_local_path = current_dir / ".env.local"
if env_local_path.exists():
    print(f"🔧 Chargement de la configuration locale: {env_local_path}")
    
    # Lire le fichier .env.local et définir les variables d'environnement
    with open(env_local_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                os.environ[key] = value
                print(f"   {key} = {value}")

print("🚀 Démarrage du serveur UNIGOM Biométrie en mode local...")
print("=" * 60)
print("📍 Configuration:")
print("   - Base de données: SQLite")
print("   - Environnement: Development")
print("   - URL: http://localhost:8000")
print("   - Documentation: http://localhost:8000/docs")
print("=" * 60)

# Importer et lancer l'application
try:
    import uvicorn
    from app.main import app
    
    # Démarrer le serveur
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
    
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    print("🔧 Assurez-vous que toutes les dépendances sont installées:")
    print("   pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"❌ Erreur au démarrage: {e}")
    sys.exit(1)
