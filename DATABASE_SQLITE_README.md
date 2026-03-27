# Base de Données UNIGOM Biométrie - SQLite Locale

## 📋 Vue d'ensemble

Ce projet contient une base de données SQLite complète pour le système de biométrie UNIGOM, conçue pour les tests et le développement en local. La base de données inclut toutes les tables nécessaires avec des données de test réalistes.

## 🗃️ Structure des Tables

### Tables Principales
- **`employees`** - Employés (Base Presence)
- **`agents`** - Agents (Base Production) 
- **`admins`** - Administrateurs système
- **`attendances`** - Pointages et présences
- **`rejected_logs`** - Logs des pointages rejetés

### Tables de Paramètres
- **`system_settings`** - Paramètres système configurables
- **`biometric_terminals`** - Terminaux biométriques
- **`terminal_users`** - Utilisateurs synchronisés sur les terminaux

### Tables d'Audit et Sauvegarde
- **`settings_audit_logs`** - Historique des modifications de paramètres
- **`terminal_audit_logs`** - Historique des opérations sur terminaux
- **`settings_templates`** - Templates de paramètres prédéfinis
- **`settings_backups`** - Sauvegardes de configuration

## 🚀 Installation et Utilisation

### Prérequis
- Python 3.8+
- SQLite3 (inclus dans Python)

### Création de la Base de Données

```bash
# Se placer dans le répertoire backend
cd backend

# Exécuter le script de création
python create_complete_sqlite_database.py
```

### Validation de la Base de Données

```bash
# Exécuter les tests de validation
python test_database_validation.py
```

## 📊 Données de Test

### Utilisateurs par Défaut

#### Administrateurs
| Username | Mot de passe | Rôle |
|----------|-------------|------|
| admin | admin123 | Super administrateur |
| superviseur | super123 | Superviseur |
| rh_manager | rh2024 | Responsable RH |
| tech_admin | tech2024 | Administrateur technique |
| audit_user | audit2024 | Auditeur |

#### Employés
- **50 employés** avec des données complètes
- **40 employés actifs** (80%)
- **Répartition équilibrée** Hommes/Femmes
- **Noms congolais réalistes**

#### Terminaux Biométriques
| ID | Nom | IP | Statut |
|----|-----|----|----|
| TERM001 | Terminal Principal - Siège | 192.168.1.101 | 🟢 Online |
| TERM002 | Terminal Secondaire - RH | 192.168.1.102 | 🟢 Online |
| TERM003 | Terminal Technique | 192.168.1.103 | 🔴 Offline |
| TERM004 | Terminal Accueil | 192.168.1.104 | 🟢 Online |
| TERM005 | Terminal Parking | 192.168.1.105 | 🟡 Maintenance |

#### Pointages
- **100 enregistrements** de pointage
- **57 présents**, **20 retards**, **23 absents**
- **Distribution sur 30 jours** aléatoires
- **3 terminaux actifs** pour les tests

## ⚙️ Paramètres Système

### Horaires de Travail
- **Début**: 08:00
- **Fin**: 17:00
- **Pause déjeuner**: 60 minutes
- **Jours travaillés**: Lundi-Vendredi
- **Fuseau horaire**: Africa/Lubumbashi

### Présence
- **Seuil de retard**: 15 minutes
- **Seuil d'absence**: 60 minutes
- **Marquage automatique absent**: 16h
- **Période de grâce**: 5 minutes

### Biométrie
- **Intervalle de synchronisation**: 300 secondes
- **Max tentatives**: 3
- **Timeout templates**: 30 secondes
- **Reconnaissance faciale**: Activée
- **Empreintes digitales**: Activées

## 🔧 Configuration Technique

### Caractéristiques
- **Base de données**: SQLite 3
- **Encodage**: UTF-8
- **Contraintes étrangères**: Activées
- **Index optimisés** pour les performances

### Sécurité
- **Mots de passe hashés** (SHA-256)
- **Validation des données** intégrée
- **Contraintes d'intégrité** respectées

## 📈 Statistiques

| Catégorie | Quantité |
|-----------|----------|
| Employés | 50 |
| Agents (Production) | 50 |
| Administrateurs | 5 |
| Pointages | 100 |
| Terminaux | 5 |
| Utilisateurs terminaux | 30 |
| Paramètres système | 26 |
| **Total** | **266 enregistrements** |

## 🧪 Tests et Validation

Le script de validation vérifie :

1. **Connexion à la base**
2. **Existence de toutes les tables**
3. **Intégrité des données**
4. **Contraintes étrangères**
5. **Authentification admin**
6. **Configuration terminaux**
7. **Données de pointage**
8. **Paramètres système**
9. **Données employés**

**Résultat**: ✅ 9/9 tests réussis (100%)

## 🔄 Maintenance

### Recréer la Base de Données
```bash
# Supprimer l'ancienne base
rm unigom_biometric_test.db

# Recréer avec les scripts
python create_complete_sqlite_database.py
python test_database_validation.py
```

### Sauvegarder la Base
```bash
# Copie de sauvegarde
cp unigom_biometric_test.db unigom_biometric_backup_$(date +%Y%m%d).db
```

## 🔗 Intégration avec le Backend

### Configuration des URLs
```python
# Dans .env ou configuration
DATABASE_PRESENCE_URL=sqlite:///unigom_biometric_test.db
DATABASE_PROD_URL=sqlite:///unigom_biometric_test.db
```

### Connexion depuis le Backend
```python
from app.database import SessionPresence, SessionProduction

# Base Presence
db_presence = SessionPresence()

# Base Production  
db_production = SessionProduction()
```

## 📝 Notes Importantes

1. **Usage local uniquement** - Ne pas utiliser en production
2. **Données de test** - Informations fictives pour développement
3. **Performance** - Optimisée pour les tests, pas les gros volumes
4. **Sécurité** - Mots de passe simples pour tests uniquement

## 🐛 Dépannage

### Problèmes Communs

**Erreur de connexion**
```bash
# Vérifier que le fichier existe
ls -la unigom_biometric_test.db

# Recréer la base si nécessaire
python create_complete_sqlite_database.py
```

**Tests échouants**
```bash
# Exécuter les tests en mode verbose
python test_database_validation.py
```

**Permissions**
```bash
# Vérifier les permissions du fichier
chmod 644 unigom_biometric_test.db
```

## 📞 Support

Pour toute question ou problème :
1. Vérifier les logs d'erreur
2. Exécuter le script de validation
3. Consulter la documentation du backend
4. Recréer la base de données si nécessaire

---

**Version**: 1.0.0  
**Dernière mise à jour**: 2024  
**Compatible**: Python 3.8+, SQLite 3+
