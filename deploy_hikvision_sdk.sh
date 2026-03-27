#!/bin/bash

# Déploiement Hikvision SDK - Service Biométrique UNIGOM
# =====================================================
# Ce script déploie uniquement le service Hikvision SDK
# avec chiffrement AES-128 (Unigom2026)

echo "🚀 Déploiement Hikvision SDK - UNIGOM Biométrie"
echo "================================================"

# Vérifier si nous sommes dans le bon répertoire
if [ ! -f "app/main.py" ]; then
    echo "❌ Erreur: Veuillez exécuter ce script depuis le répertoire backend/"
    exit 1
fi

# 1. Installation des dépendances Python
echo "📦 Installation des dépendances..."
pip install -r requirements.txt

# 2. Vérification du SDK Hikvision
echo "🔍 Vérification du SDK Hikvision..."

if [ -f "HCNetSDK.dll" ]; then
    echo "✅ SDK Windows trouvé: HCNetSDK.dll"
elif [ -f "lib/libhcnetsdk.so" ]; then
    echo "✅ SDK Linux trouvé: lib/libhcnetsdk.so"
else
    echo "⚠️ SDK Hikvision non trouvé - Mode simulation activé"
    echo "   Pour le mode production:"
    echo "   - Windows: Placez HCNetSDK.dll dans le répertoire backend/"
    echo "   - Linux: Placez libhcnetsdk.so dans backend/lib/"
fi

# 3. Configuration de la base de données
echo "🗄️ Configuration de la base de données..."
python -c "
from app.database import SessionPresence
from app.services.config_manager import init_config_manager

try:
    db = SessionPresence()
    init_config_manager(db)
    print('✅ Base de données configurée')
    db.close()
except Exception as e:
    print(f'❌ Erreur BDD: {e}')
    exit(1)
"

# 4. Test du service Hikvision
echo "🧪 Test du service Hikvision..."
python scripts/test_hikvision_sdk.py

if [ $? -eq 0 ]; then
    echo "✅ Service Hikvision opérationnel"
else
    echo "⚠️ Service en mode simulation"
fi

# 5. Démarrage du service
echo "🚀 Démarrage du service UNIGOM Biométrie..."
echo "   - API: http://localhost:8000"
echo "   - Docs: http://localhost:8000/docs"
echo "   - Hikvision: http://localhost:8000/api/v1/hikvision/status"
echo ""
echo "🔐 Configuration:"
echo "   - Clé AES-128: Unigom2026"
echo "   - Protocole: ISUP 5.0 (EHome)"
echo "   - SDK: Hikvision officiel"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter le service..."

# Démarrer l'application
python app/main.py
