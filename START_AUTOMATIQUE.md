# 🚀 Démarrage Automatique UNIGOM Biométrie

## 🎯 DÉMARRAGE EN UNE SEULE COMMANDE

### Windows
```bash
cd backend
start.bat
```

### Linux/Mac
```bash
cd backend
./start.sh
```

## ✅ CE QUI SE PASSE AUTOMATIQUEMENT

1. **📦 Vérification des dépendances** - Installation automatique si nécessaire
2. **📡 Connexion aux bases de données** - Configuration automatique
3. **⚙️ Configuration du système** - Paramètres chargés depuis la BDD
4. **📷 Démarrage SDK Hikvision** - Communication avec les terminaux
5. **🔐 Clé AES-128** - Unigom2026 configurée automatiquement
6. **⏰ Tâches automatisées** - Monitoring des absences et présence
7. **🌐 API Web** - Interface complète disponible

## 🌐 ACCÈS UNE FOIS DÉMARRÉ

- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Hikvision**: http://localhost:8000/api/v1/hikvision/status
- **Frontend**: http://localhost:3000 (si démarré)

## 🔐 CONFIGURATION SÉCURITÉ

- **Clé AES-128**: `Unigom2026` (configurée automatiquement)
- **Protocole**: ISUP 5.0 (EHome) via SDK Hikvision
- **Fuseau horaire**: Africa/Lubumbashi (UTC+2)

## ⚠️ EN CAS D'ERREUR

Le système affiche automatiquement les solutions :

- **Dépendances manquantes** → `pip install -r requirements.txt`
- **Base de données inaccessible** → Vérifiez les paramètres .env
- **SDK non trouvé** → Mode simulation automatique

## 🎉 SYSTÈME PRÊT

Une fois démarré, vous verrez :
```
🎉 SYSTÈME COMPLETEMENT DÉMARRÉ
==================================================
🌐 API: http://localhost:8000
📚 Documentation: http://localhost:8000/docs
📷 Hikvision: http://localhost:8000/api/v1/hikvision/status
🔐 Clé AES-128: Unigom2026
⏰ Fuseau: Africa/Lubumbashi (UTC+2)
==================================================
🎯 SYSTÈME PRÊT - Aucune action manuelle requise!
```

**Plus rien à faire ! Le système est entièrement opérationnel !** 🚀
