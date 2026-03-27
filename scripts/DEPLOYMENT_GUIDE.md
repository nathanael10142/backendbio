# Guide de Déploiement - Architecture Hikvision Professionnelle

## 🎯 Vue d'ensemble

Ce guide couvre le déploiement complet de l'architecture Hikvision SDK avec intégration Database-First pour UNIGOM Biométrie.

## 📋 Prérequis

### 1. Environnement système
- **Linux VPS**: Ubuntu 20.04+ ou CentOS 8+
- **Python**: 3.9+
- **Base de données**: MySQL 8.0+ ou PostgreSQL 13+
- **Mémoire RAM**: 4GB minimum (8GB recommandé)
- **Disque**: 20GB minimum

### 2. SDK Hikvision
- **SDK Linux**: HCNetSDK pour Linux 64-bit
- **Fichiers requis**: libhcnetsdk.so et dépendances
- **Permissions**: Exécution sur les librairies

### 3. Base de données
- **Base Production**: rhunigom__database_production
- **Base Présence**: biometric_presence
- **Utilisateurs**: Droits de lecture/écriture

## 🚀 Installation

### 1. Cloner le projet
```bash
git clone <repository-url>
cd biometric_integration-master
```

### 2. Installer le SDK Hikvision
```bash
# Créer les répertoires
mkdir -p backend/lib
mkdir -p backend/sdk

# Copier les fichiers SDK (adapter les chemins)
cp /path/to/HCNetSDK/Linux64/lib/* backend/lib/
chmod +x backend/lib/*.so

# Configurer LD_LIBRARY_PATH
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$(pwd)/backend/lib
echo 'export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:'$(pwd)'/backend/lib' >> ~/.bashrc
```

### 3. Installer les dépendances Python
```bash
cd backend
pip install -r requirements.txt
pip install -r scripts/requirements_sdk.txt
```

### 4. Configurer la base de données
```bash
# Exécuter le script de configuration
python scripts/setup_multi_campus_database_first.py

# Ou manuellement:
mysql -u root -p < scripts/setup_multi_campus_database_first.sql
```

## 🔧 Configuration

### 1. Variables d'environnement
```bash
# Créer le fichier .env
cp backend/.env.example backend/.env

# Éditer les variables
nano backend/.env
```

**Variables requises:**
```env
# Base de données Production
PRODUCTION_DB_HOST=localhost
PRODUCTION_DB_PORT=3306
PRODUCTION_DB_USER=biometric_user
PRODUCTION_DB_PASSWORD=secure_password
PRODUCTION_DB_NAME=rhunigom__database_production

# Base de données Présence
PRESENCE_DB_HOST=localhost
PRESENCE_DB_PORT=3306
PRESENCE_DB_USER=biometric_user
PRESENCE_DB_PASSWORD=secure_password
PRESENCE_DB_NAME=biometric_presence

# Configuration SDK
HIKVISION_SDK_PATH=/opt/hikvision
LD_LIBRARY_PATH=/opt/hikvision/lib:$LD_LIBRARY_PATH

# Application
DEBUG=false
LOG_LEVEL=INFO
TIMEZONE=Africa/Lubumbashi
```

### 2. Configuration des terminaux
```sql
-- Insérer les terminaux dans la base de données
INSERT INTO biometric_terminals (
    device_id, name, location, campus, enabled, config
) VALUES 
('HIK001', 'Terminal Principal', 'Entrée Principale', 'KINYUMBA', 1, 
 '{"ip": "192.168.1.100", "port": 8000, "timezone": "Africa/Lubumbashi"}'),
('HIK002', 'Terminal Secondaire', 'Sortie Secours', 'KINYUMBA', 1,
 '{"ip": "192.168.1.101", "port": 8000, "timezone": "Africa/Lubumbashi"}');
```

### 3. Configuration système
```sql
-- Paramètres de présence
INSERT INTO system_settings (category, key, value, description) VALUES
('attendance', 'work_start_time', '06:00', 'Heure début travail'),
('attendance', 'entry_deadline', '08:00', 'Limite entrée sans retard'),
('attendance', 'grace_limit', '08:20', 'Limite période de grace'),
('attendance', 'work_end_time', '16:00', 'Heure fin travail'),
('attendance', 'allow_early_out', 'false', 'Autoriser sortie anticipée'),

('system', 'timezone', 'Africa/Lubumbashi', 'Fuseau horaire système'),
('system', 'sync_multi_campus', 'true', 'Synchronisation multi-campus'),

('biometric', 'device_id', 'HIK001', 'ID terminal par défaut'),
('isup', 'port', '7660', 'Port ISUP'),
('isup', 'encryption_key', 'your_encryption_key', 'Clé chiffrement ISUP');
```

## 🧪 Tests

### 1. Tests de l'architecture
```bash
# Test complet du SDK
cd backend/scripts
python test_hikvision_complete.py

# Test d'intégration avec système existant
python integrate_hikvision_existing.py

# Test de la base de données
python hikvision_database_integration.py
```

### 2. Tests de connectivité
```bash
# Test SDK Hikvision
python -c "
import ctypes
sdk = ctypes.cdll.LoadLibrary('./lib/libhcnetsdk.so')
print('SDK chargé:', sdk.NET_ECMS_Init())
"

# Test base de données
python -c "
from app.database import get_db
db = next(get_db())
print('DB connectée:', db.execute('SELECT 1').scalar())
"
```

## 🚀 Déploiement

### 1. Mode Développement
```bash
# Démarrer le serveur SDK
cd backend
python scripts/hikvision_sdk_server.py

# Dans un autre terminal, démarrer l'API FastAPI
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Mode Production avec Docker
```dockerfile
# Dockerfile
FROM python:3.9-slim

# Installer les dépendances système
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

# Copier le SDK
COPY backend/lib /opt/hikvision/lib
ENV LD_LIBRARY_PATH=/opt/hikvision/lib:$LD_LIBRARY_PATH

# Installer Python
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copier l'application
COPY . /app
WORKDIR /app

# Exposer les ports
EXPOSE 8000 7660

# Démarrer
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# Construire et déployer
docker build -t unigom-biometric .
docker run -d --name biometric-api \
  -p 8000:8000 -p 7660:7660 \
  -v $(pwd)/logs:/app/logs \
  unigom-biometric
```

### 3. Mode Production avec Systemd
```bash
# Créer le service
sudo nano /etc/systemd/system/unigom-biometric.service
```

```ini
[Unit]
Description=UNIGOM Biometric Service
After=network.target mysql.service

[Service]
Type=simple
User=biometric
WorkingDirectory=/opt/unigom-biometric
Environment=LD_LIBRARY_PATH=/opt/unigom-biometric/lib:$LD_LIBRARY_PATH
ExecStart=/opt/unigom-biometric/venv/bin/python scripts/hikvision_sdk_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Activer et démarrer
sudo systemctl enable unigom-biometric
sudo systemctl start unigom-biometric
sudo systemctl status unigom-biometric
```

## 📊 Monitoring

### 1. Logs
```bash
# Logs de l'application
tail -f backend/logs/hikvision_sdk.log

# Logs système
sudo journalctl -u unigom-biometric -f

# Logs MySQL
sudo tail -f /var/log/mysql/mysql.log
```

### 2. Monitoring avec Prometheus
```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'unigom-biometric'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
```

### 3. Health checks
```bash
# Vérifier le service
curl http://localhost:8000/health

# Vérifier le SDK
curl http://localhost:8000/sdk/status

# Vérifier la base de données
curl http://localhost:8000/db/health
```

## 🔧 Maintenance

### 1. Sauvegardes
```bash
# Script de sauvegarde quotidien
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
mysqldump -u root -p rhunigom__database_production > backup_production_$DATE.sql
mysqldump -u root -p biometric_presence > backup_presence_$DATE.sql
gzip backup_*.sql
```

### 2. Nettoyage des logs
```bash
# Rotation des logs
sudo nano /etc/logrotate.d/unigom-biometric
```

```
/opt/unigom-biometric/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 biometric biometric
}
```

### 3. Mises à jour
```bash
# Mettre à jour l'application
git pull origin main
pip install -r requirements.txt
sudo systemctl restart unigom-biometric

# Mettre à jour le SDK
cp /new/sdk/files/* /opt/unigom-biometric/lib/
sudo systemctl restart unigom-biometric
```

## 🚨 Dépannage

### 1. Problèmes courants

**SDK ne se charge pas:**
```bash
# Vérifier les librairies
ldd backend/lib/libhcnetsdk.so

# Vérifier les permissions
ls -la backend/lib/
chmod +x backend/lib/*.so

# Vérifier LD_LIBRARY_PATH
echo $LD_LIBRARY_PATH
```

**Connexion DB échoue:**
```bash
# Tester la connexion
mysql -h localhost -u biometric_user -p rhunigom__database_production

# Vérifier les logs
tail -f backend/logs/app.log | grep ERROR
```

**Performance lente:**
```bash
# Vérifier les index
mysql -e "SHOW INDEX FROM attendances;"
mysql -e "SHOW INDEX FROM employees;"

# Optimiser les tables
mysql -e "OPTIMIZE TABLE attendances, employees;"
```

### 2. Debug mode
```bash
# Activer le debug
export DEBUG=true
export LOG_LEVEL=DEBUG

# Redémarrer avec debug
python scripts/hikvision_sdk_server.py
```

### 3. Tests de charge
```bash
# Test de charge
python scripts/load_test.py --users 100 --duration 300

# Test de terminaux multiples
python scripts/multi_terminal_test.py --terminals 10 --events 1000
```

## 📈 Performance

### 1. Optimisations recommandées
- **Index**: Ajouter des index sur device_id, employee_no, timestamp
- **Cache**: Configurer Redis pour le cache des terminaux/employés
- **Pool**: Augmenter le pool de connexions DB (20-50)
- **Async**: Utiliser asyncio pour les traitements parallèles

### 2. Monitoring performance
```bash
# Monitoring temps réel
htop
iotop
netstat -an | grep :7660

# Performance MySQL
mysql -e "SHOW PROCESSLIST;"
mysql -e "SHOW FULL PROCESSLIST;"
```

## 🔒 Sécurité

### 1. Sécurité du SDK
```bash
# Permissions restrictives
chmod 700 backend/lib/
chmod 600 backend/lib/*.so

# Utilisateur dédié
sudo useradd -r -s /bin/false biometric
sudo chown -R biometric:biometric /opt/unigom-biometric/
```

### 2. Sécurité réseau
```bash
# Firewall
sudo ufw allow 8000/tcp
sudo ufw allow 7660/tcp
sudo ufw enable

# Fail2ban
sudo apt install fail2ban
sudo nano /etc/fail2ban/jail.local
```

### 3. Sécurité base de données
```sql
-- Utilisateur limité
CREATE USER 'biometric_app'@'localhost' IDENTIFIED BY 'strong_password';
GRANT SELECT, INSERT, UPDATE ON biometric_presence.* TO 'biometric_app'@'localhost';
GRANT SELECT ON rhunigom__database_production.employees TO 'biometric_app'@'localhost';
FLUSH PRIVILEGES;
```

## 📞 Support

### 1. Documentation
- [Architecture Database-First](./DATABASE_FIRST_ARCHITECTURE.md)
- [Guide SDK Hikvision](./README_HIKVISION_SDK.md)
- [API Documentation](http://localhost:8000/docs)

### 2. Outils de diagnostic
```bash
# Diagnostic complet
python scripts/diagnostic_tool.py --full

# Vérification configuration
python scripts/config_validator.py

# Test de connectivité
python scripts/connectivity_test.py
```

### 3. Contact support
- **Email**: support@unigom.biometric
- **Phone**: +243 XXX XXX XXX
- **Slack**: #unigom-biometric-support

---

**Architecture développée pour UNIGOM Biométrie par Nathanael** 🎯
*Solution professionnelle biométrique multi-campus*
