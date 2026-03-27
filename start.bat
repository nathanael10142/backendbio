@echo off
REM Démarrage Automatique UNIGOM Biométrie
REM =====================================
REM UN SEUL COMMANDE = TOUT PRÊT !

echo 🚀 DÉMARRAGE AUTOMATIQUE UNIGOM BIOMÉTRIE
echo =====================================
echo.

REM Vérifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python non installé
    echo 🔧 Installez Python depuis https://python.org
    pause
    exit /b 1
)

REM Vérifier qu'on est dans le bon répertoire
if not exist "app\main.py" (
    echo ❌ Veuillez exécuter ce script depuis le répertoire backend\
    pause
    exit /b 1
)

REM Installation automatique des dépendances
echo 📦 Vérification des dépendances...
pip install -r requirements.txt --quiet

REM Démarrage automatique
echo.
echo 🎯 DÉMARRAGE AUTOMATIQUE...
echo    - Aucune action manuelle requise
echo    - Tout se configure automatiquement
echo    - Le SDK Hikvision démarre seul
echo.
echo ⏳ Lancement en cours...
echo.

python app\main.py
