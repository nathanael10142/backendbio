# Hikvision SDK Server - Architecture Professionnelle

## 🎯 Vue d'ensemble

Solution professionnelle complète pour l'intégration du SDK Hikvision avec architecture Database-First, chargement dynamique et callback intelligent.

## 📁 Structure des fichiers

```
backend/scripts/
├── hikvision_sdk_server.py              # Serveur principal SDK
├── hikvision_database_integration.py     # Intégration base de données
├── setup_hikvision_environment.py       # Configuration environnement
├── test_hikvision_complete.py           # Suite de tests complète
└── README_HIKVISION_SDK.md              # Documentation (ce fichier)
```

## 🚀 Démarrage rapide

### 1. Configuration de l'environnement

```bash
# Exécuter le script de configuration
python setup_hikvision_environment.py

# Installer les dépendances
pip install -r requirements_sdk.txt
```

### 2. Test de l'installation

```bash
# Tester la connexion SDK
python test_sdk_connection.py

# Exécuter la suite de tests complète
python test_hikvision_complete.py
```

### 3. Démarrage du serveur

```bash
# Démarrer le serveur SDK
python hikvision_sdk_server.py
```

## 🏗️ Architecture Technique

### 1. Chargement Dynamique du SDK (Ctypes Wrapper)

Le système charge automatiquement les librairies natives selon l'OS:

```python
import ctypes
from ctypes import *

# Chargement dynamique selon l'OS
def load_hcnetsdk():
    lib_name = "./lib/libhcnetsdk.so" if os.name != 'nt' else "HCNetSDK.dll"
    return ctypes.cdll.LoadLibrary(lib_name)

sdk = load_hcnetsdk()
sdk.NET_ECMS_Init()
```

**Fonctionnalités:**
- **Multi-OS**: Linux (.so) et Windows (.dll)
- **Détection automatique**: Selon `os.name`
- **Gestion d'erreurs**: Messages clairs en cas d'échec
- **Fallback**: Chemins alternatifs pour VPS

### 2. Callback Intelligent (Pièce maîtresse)

Le callback conforme SDK Hikvision avec traitement XML:

```python
def OnAlarmDataReceived(lCommand, pAlarmer, pAlarmInfo, dwBufLen, pUser):
    # 1. Extraire le XML du buffer SDK
    xml_content = cast(pAlarmInfo, c_char_p).value.decode('utf-8')
    
    # 2. Parser et extraire les données
    root = ET.fromstring(xml_content)
    card_no = root.find('.//cardNumber').text
    device_id = root.find('.//deviceID').text
    
    # 3. Validation Database-First
    terminal = db.validate_terminal(device_id)
    if terminal:
        employee = db.find_employee_by_card(card_no)
        if employee:
            # 4. Enregistrement du pointage
            db.store_attendance(event, employee, terminal)
    
    return True
```

**Fonctionnalités:**
- **Parsing XML**: Extraction automatique des champs
- **Validation DB**: Terminal et employé validés en base
- **Logging complet**: Traçabilité de tous les événements
- **Gestion d'erreurs**: Robustesse face aux XML invalides

### 3. Gestion Multi-Terminaux (Scale)

Architecture pour gérer plusieurs terminaux simultanément:

```python
class DatabaseConnectionPool:
    def __init__(self, max_connections=10):
        self.production_pool = Queue(maxsize=max_connections)
        self.presence_pool = Queue(maxsize=max_connections)
    
    @contextmanager
    def get_production_connection(self):
        conn = self.production_pool.get(timeout=5)
        try:
            yield conn
        finally:
            self.production_pool.put(conn)
```

**Fonctionnalités:**
- **Pool de connexions**: Évite les blocages
- **Multi-base**: Production + Présence
- **Thread-safe**: Gestion des accès concurrents
- **Timeout**: Évite les attentes infinies

## 🔧 Configuration Database-First

### 1. Validation des Terminaux

Les terminaux sont validés depuis la base de données:

```sql
SELECT id, device_id, name, location, campus, enabled, config
FROM biometric_terminals 
WHERE device_id = ? AND enabled = 1
```

### 2. Recherche des Employés

Les employés sont recherchés par biometric_id:

```sql
SELECT id, name, department, biometric_id, email, is_active
FROM rhunigom__database_production.employees 
WHERE biometric_id = ? AND is_active = 1
```

### 3. Enregistrement des Pointages

Les pointages sont enregistrés avec toutes les informations:

```sql
INSERT INTO attendances (
    agent_uuid, terminal_id, device_id, punched_at, 
    event_type, campus, status, created_at, updated_at
) VALUES (?, ?, ?, ?, ?, ?, ?, NOW(), NOW())
```

## 📊 Performance et Optimisation

### 1. Cache Intelligent

```python
# Cache avec TTL de 5 minutes
self.cache = {}
self.cache_ttl = 300  # 5 minutes

# Vérification du cache
cache_key = f"terminal_{device_id}"
if cache_key in self.cache:
    cached_data, timestamp = self.cache[cache_key]
    if (datetime.now() - timestamp).seconds < self.cache_ttl:
        return cached_data
```

### 2. Traitement Asynchrone

```python
# Traitement des événements en parallèle
self.processing_pool = ThreadPoolExecutor(max_workers=5)

# Soumission asynchrone pour ne pas bloquer le SDK
self.processing_pool.submit(self._process_async_event, xml_content)
```

### 3. Requêtes Optimisées

```python
# Index recommandés pour la performance
CREATE INDEX idx_attendances_device_id ON attendances(device_id);
CREATE INDEX idx_attendances_agent_uuid ON attendances(agent_uuid);
CREATE INDEX idx_attendances_punched_at ON attendances(punched_at);
CREATE INDEX idx_employees_biometric_id ON employees(biometric_id);
CREATE INDEX idx_terminals_device_id ON biometric_terminals(device_id);
```

## 🧪 Tests et Validation

### 1. Suite de Tests Complète

```bash
# Exécuter tous les tests
python test_hikvision_complete.py
```

**Tests inclus:**
- ✅ Chargement SDK
- ✅ Configuration environnement
- ✅ Connexion base de données
- ✅ Validation terminaux
- ✅ Recherche employés
- ✅ Traitement pointages
- ✅ Callback processing
- ✅ Multi-terminal
- ✅ Performance
- ✅ Gestion erreurs

### 2. Tests de Performance

```python
# Test de charge: 100 validations en < 1 seconde
for i in range(100):
    db_manager.validate_terminal("HIK001")

# Critère: < 10ms par validation
if avg_time < 0.01:  # 10ms
    print("✅ Performance acceptable")
```

## 🔒 Sécurité et Robustesse

### 1. Validation des Entrées

```python
# Validation XML sécurisée
def _safe_xml_find(self, root, xpath: str, default: str = None):
    element = root.find(xpath)
    return element.text if element is not None else default

# Validation terminal obligatoire
if not device_id:
    self.logger.error("❌ device_id manquant")
    return False
```

### 2. Gestion des Erreurs

```python
try:
    # Traitement de l'événement
    event = self.process_xml_event(xml_content)
    if event:
        self.handle_event(event)
except Exception as e:
    self.logger.error(f"❌ Erreur traitement: {e}")
    # Continuer le traitement - ne pas bloquer le SDK
```

### 3. Logging Complet

```python
# Configuration logging avancée
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hikvision_sdk.log'),
        logging.StreamHandler()
    ]
)
```

## 🌐 Déploiement

### 1. Environnement de Développement

```bash
# Installation locale
python setup_hikvision_environment.py
python test_hikvision_complete.py
python hikvision_sdk_server.py
```

### 2. Environnement de Production (VPS)

```bash
# Configuration Linux
export HIKVISION_SDK_PATH="/opt/hikvision"
export LD_LIBRARY_PATH="/opt/hikvision/lib:$LD_LIBRARY_PATH"

# Démarrage en service
sudo systemctl start hikvision-sdk
sudo systemctl enable hikvision-sdk
```

### 3. Docker

```dockerfile
FROM python:3.9-slim

# Installation dépendances SDK
COPY sdk/ /opt/hikvision/
ENV LD_LIBRARY_PATH=/opt/hikvision/lib:$LD_LIBRARY_PATH

# Installation application
COPY requirements_sdk.txt .
RUN pip install -r requirements_sdk.txt

COPY . /app
WORKDIR /app

CMD ["python", "hikvision_sdk_server.py"]
```

## 📈 Monitoring et Maintenance

### 1. Logs Structurés

```python
# Logs avec contexte structuré
self.logger.info(
    f"✅ Pointage validé: {employee['name']} → "
    f"{terminal['location']} ({terminal['campus']})"
)
```

### 2. Métriques de Performance

```python
# Monitoring du pool de connexions
def get_pool_stats(self):
    return {
        "production_pool_size": self.production_pool.qsize(),
        "presence_pool_size": self.presence_pool.qsize(),
        "cache_hit_rate": self.calculate_cache_hit_rate()
    }
```

### 3. Health Checks

```python
# Vérification de santé du système
def health_check(self):
    return {
        "sdk_loaded": self.sdk_manager.is_initialized,
        "db_connected": self.db_manager.test_connection(),
        "cache_size": len(self.db_manager.cache),
        "active_threads": threading.active_count()
    }
```

## 🔧 Personnalisation

### 1. Configuration des Terminaux

```json
{
  "device_id": "HIK001",
  "name": "Terminal Principal",
  "location": "Entrée Principale",
  "campus": "KINYUMBA",
  "enabled": true,
  "config": {
    "ip": "192.168.1.100",
    "port": 8000,
    "timezone": "Africa/Lubumbashi"
  }
}
```

### 2. Mapping des Champs XML

```python
# Configuration du mapping XML
XML_MAPPING = {
    "card_number": ".//cardNumber",
    "device_id": ".//deviceID",
    "timestamp": ".//time",
    "event_type": ".//eventType"
}
```

### 3. Règles Métier

```python
# Configuration des règles de validation
BUSINESS_RULES = {
    "allow_duplicate_checkin": False,
    "early_checkout_threshold": "15:30",
    "grace_period_minutes": 20,
    "auto_absence_time": "16:00"
}
```

## 🚨 Dépannage

### 1. Problèmes Communs

**SDK ne se charge pas:**
```bash
# Vérifier les chemins
ls -la ./lib/libhcnetsdk.so
ls -la HCNetSDK.dll

# Vérifier les permissions
chmod +x ./lib/libhcnetsdk.so
```

**Connexion DB échoue:**
```bash
# Tester la connexion
python -c "from hikvision_database_integration import HikvisionDatabaseManager; HikvisionDatabaseManager().initialize()"
```

**Performance lente:**
```bash
# Vérifier les index
SHOW INDEX FROM attendances;
SHOW INDEX FROM employees;
```

### 2. Debug Mode

```python
# Activer le debug mode
logging.getLogger().setLevel(logging.DEBUG)

# Logs détaillés
self.logger.debug(f"🔍 Debug: {event_data}")
```

## 📚 Références

- [Documentation SDK Hikvision](https://www.hikvision.com/fr-fr/products/software/)
- [Python ctypes Documentation](https://docs.python.org/3/library/ctypes.html)
- [Database-First Architecture](./DATABASE_FIRST_ARCHITECTURE.md)

## 🤝 Support

Pour toute question ou problème:
1. Consulter les logs: `hikvision_sdk.log`
2. Exécuter les tests: `python test_hikvision_complete.py`
3. Vérifier la configuration: `python setup_hikvision_environment.py`

---

**Architecture développée par Nathanael pour UNIGOM Biométrie** 🎯
*Solution professionnelle biométrique multi-campus*
