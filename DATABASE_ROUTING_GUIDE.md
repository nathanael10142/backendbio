# UNIGOM Biométrie - Guide Routing Bases de Données

## 🔥 Architecture de Routing Automatique

### 📊 Base Production (`rhunigom__database_production`)
**Source : SGAD/RH System**

🔹 **Rôle** : Lecture des données administratives  
🔹 **Tables** : `agents`, `postes`, `grades`, `admin_users`  
🔹 **Utilisateur** : `rhunigom_sgad_unigom`  
🔹 **IP** : `172.18.0.1:3306`

### ⏰ Base Presence (`rhunigom_presence`)  
**Source : Système Biométrique**

🔹 **Rôle** : Écriture des données de présence  
🔹 **Tables** : `attendances`, `rejected_logs`, `employees`  
🔹 **Utilisateur** : `rhunigom_presence_users`  
🔹 **IP** : `172.18.0.1:3306`

---

## 🔄 Flux de Données Automatisé

### 1. Scan Biométrique
```python
# Terminal envoie ID → Listener Python
employee_id = "00000001"  # Du scan
```

### 2. Recherche Agent (Production)
```python
# Le backend cherche dans la base SGAD
def find_agent_by_biometric_id(employee_id):
    production_db = SessionProduction()  # Base SGAD
    agent = production_db.query(Agent).filter(
        Agent.matricule == employee_id,
        Agent.statut == 'actif'
    ).first()
    return agent.id  # UUID de l'agent
```

### 3. Enregistrement Pointage (Presence)
```python
# Le backend enregistre dans la base biométrique
attendance = Attendance(
    agent_uuid=agent_uuid,  # UUID de la base SGAD
    timestamp_kinyumba=goma_time,
    status="present"
)
presence_db.add(attendance)  # Base biométrique
```

---

## 🎯 Code Backend - Routing Automatique

### Configuration (`app/database.py`)
```python
# 🔥 Connexions automatiques
engine_production = create_engine(DATABASE_PROD_URL)  # SGAD
engine_presence = create_engine(DATABASE_PRESENCE_URL)  # Biométrie

SessionProduction = sessionmaker(bind=engine_production)
SessionPresence = sessionmaker(bind=engine_presence)

# 🔥 Fonctions de routing
def get_production_db():
    """Base SGAD - Lecture employés/admins"""
    return SessionProduction()

def get_presence_db():
    """Base Biométrie - Écriture pointages"""
    return SessionPresence()
```

### Service Biométrique (`app/services/biometric_service.py`)
```python
def find_agent_by_biometric_id(self, biometric_id: str):
    """🔥 Recherche dans base SGAD uniquement"""
    production_db = SessionProduction()  # Base SGAD
    agent = production_db.query(Agent).filter(
        Agent.matricule == biometric_id,
        Agent.statut == 'actif'
    ).first()
    return agent.id if agent else None

def process_attendance_event(self, event_data, db):
    """🔥 Écriture dans base biométrique uniquement"""
    # db = SessionPresence() passé en paramètre
    attendance = Attendance(
        agent_uuid=agent_uuid,  # UUID de la base SGAD
        timestamp_kinyumba=goma_time,
        status="present"
    )
    db.add(attendance)  # Base biométrique
```

---

## 📋 Mapping des Champs

### ID Employé
- **Terminal** : `00000001` (matricule)
- **Base SGAD** : `agents.matricule` = `00000001`
- **Base Biométrie** : `attendances.agent_uuid` = `UUID de l'agent`

### Timestamp
- **Toutes les tables** : `timestamp_kinyumba` (heure de KINYUMBA UTC+2)
- **Timezone** : `Africa/Lubumbashi` (forcé)

---

## 🚀 Exemple Concret

### Scan du Professeur Jean
```python
# 1. Scan terminal
scan_data = {"employee_no": "00000042"}

# 2. Recherche dans SGAD
agent = production_db.query(Agent).filter(
    Agent.matricule == "00000042"
).first()
# Résultat: Agent(id="uuid-1234", nom="Jean", matricule="00000042")

# 3. Enregistrement pointage
attendance = Attendance(
    agent_uuid="uuid-1234",  # UUID du prof Jean
    timestamp_kinyumba="2026-03-15T07:30:00+02:00",
    status="present"
)
presence_db.add(attendance)
```

---

## 🔧 Configuration API

### Endpoints avec routing automatique
```python
@router.get("/employees")
async def get_employees():
    """📸 Lecture depuis base SGAD"""
    production_db = SessionProduction()
    employees = production_db.query(Agent).all()
    return employees

@router.get("/attendance")
async def get_attendance():
    """⏰ Lecture depuis base biométrique"""
    presence_db = SessionPresence()
    attendance = presence_db.query(Attendance).all()
    return attendance

@router.post("/attendance")
async def create_attendance(scan_data):
    """✍️ Écriture dans base biométrique"""
    # 1. Chercher agent dans SGAD
    agent_uuid = find_agent_by_biometric_id(scan_data.employee_no)
    
    # 2. Enregistrer dans biométrique
    presence_db = SessionPresence()
    attendance = Attendance(agent_uuid=agent_uuid, ...)
    presence_db.add(attendance)
    return {"status": "success"}
```

---

## 🎉 Résultat Final

Après déploiement, vous aurez :

✅ **Lecture automatique** des employés depuis SGAD  
✅ **Écriture automatique** des pointages biométriques  
✅ **Routing transparent** entre les deux bases  
✅ **Heure KINYUMBA** garantie partout  
✅ **Performance** avec connexions optimisées  
✅ **Scalabilité** pour milliers d'employés  

**Le backend sait exactement où chercher et où écrire !** 🎯
