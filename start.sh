#!/bin/bash

# Démarrage Automatique UNIGOM Biométrie
# ====================================
# UNE SEULE COMMANDE = TOUT PRÊT !

echo "🚀 DÉMARRAGE AUTOMATIQUE UNIGOM BIOMÉTRIE"
echo "====================================="
echo ""

# Vérifier Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 non installé"
    echo "🔧 Installez Python: sudo apt install python3 python3-pip"
    exit 1
fi

# Vérifier qu'on est dans le bon répertoire
if [ ! -f "app/main.py" ]; then
    echo "❌ Veuillez exécuter ce script depuis le répertoire backend/"
    exit 1
fi

# Installation automatique des dépendances
echo "📦 Vérification des dépendances..."
pip3 install -r requirements.txt --quiet

# Démarrage automatique
echo ""
echo "🎯 DÉMARRAGE AUTOMATIQUE..."
echo "   - Aucune action manuelle requise"
echo "   - Tout se configure automatiquement"
echo "   - Le SDK Hikvision démarre seul"
echo ""
echo "⏳ Lancement en cours..."
echo ""

python3 app/main.py
