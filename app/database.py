from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import pymysql

# 🔥 CRITIQUE : Configuration des bases de données UNIGOM
# Base Production : Récupère les employés, admins, postes, grades depuis SGAD
# Base Presence : Enregistre les pointages biométriques en temps réel

print("🗄️ CONNEXION BASES DE DONNÉES UNIGOM:")
print(f"📊 Production (SGAD): {settings.DATABASE_PROD_URL}")
print(f"⏰ Presence (Biométrie): {settings.DATABASE_PRESENCE_URL}")

# Database engines avec configuration optimisée
if "sqlite" in settings.DATABASE_PRESENCE_URL:
    # Configuration SQLite pour tests locaux
    engine_presence = create_engine(
        settings.DATABASE_PRESENCE_URL,
        echo=settings.DEBUG,
        connect_args={"check_same_thread": False}  # SQLite spécifique
    )
    engine_production = create_engine(
        settings.DATABASE_PROD_URL,
        echo=settings.DEBUG,
        connect_args={"check_same_thread": False}  # SQLite spécifique
    )
else:
    # Configuration MySQL pour production
    engine_presence = create_engine(
        settings.DATABASE_PRESENCE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        echo=settings.DEBUG,
        connect_args={"charset": "utf8mb4"}  # Support caractères spéciaux
    )

    engine_production = create_engine(
        settings.DATABASE_PROD_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        echo=settings.DEBUG,
        connect_args={"charset": "utf8mb4"}  # Support caractères spéciaux
    )

# Session factories
SessionPresence = sessionmaker(autocommit=False, autoflush=False, bind=engine_presence)
SessionProduction = sessionmaker(autocommit=False, autoflush=False, bind=engine_production)

# Base classes
BasePresence = declarative_base()
BaseProduction = declarative_base()

# 🔥 FONCTIONS DE ROUTING AUTOMATIQUE DES BASES DE DONNÉES

def get_presence_db():
    """
    🔹 BASE PRESENCE - Enregistrement des pointages biométriques
    Tables: attendances, rejected_logs, employees (biométrique)
    Utilisation: ÉCRITURE des scans, lectures des présences
    """
    db = SessionPresence()
    try:
        yield db
    finally:
        db.close()

def get_production_db():
    """
    🔹 BASE PRODUCTION - Données administratives SGAD
    Tables: agents, postes, grades, admin_users
    Utilisation: LECTURE des employés, admins, structure RH
    """
    db = SessionProduction()
    try:
        yield db
    finally:
        db.close()

def get_all_databases():
    """
    🔹 LES DEUX BASES - Pour opérations complexes
    Retourne tuple (production_db, presence_db)
    """
    production_db = SessionProduction()
    presence_db = SessionPresence()
    try:
        yield production_db, presence_db
    finally:
        production_db.close()
        presence_db.close()

# 🔥 FONCTIONS UTILITAIRES POUR LE ROUTING

def get_employee_db():
    """Récupérer la base de données des employés (Production)"""
    return SessionProduction()

def get_attendance_db():
    """Récupérer la base de données des pointages (Presence)"""
    return SessionPresence()

def get_db():
    """
    🔹 BASE PAR DÉFAUT - Presence (pour compatibilité)
    Retourne la base de données Presence par défaut
    """
    return SessionPresence()

# Context managers pour une meilleure gestion
class SessionManager:
    """Gestionnaire de session avec contexte automatique"""
    
    def __init__(self, session_factory):
        self.session_factory = session_factory
        self.session = None
    
    def __enter__(self):
        self.session = self.session_factory()
        return self.session
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.session.rollback()
        else:
            self.session.commit()
        self.session.close()

def get_presence_session():
    """Context manager pour base Presence"""
    return SessionManager(SessionPresence)

def get_production_session():
    """Context manager pour base Production"""
    return SessionManager(SessionProduction)

def test_connections():
    """Tester les connexions aux deux bases de données"""
    try:
        from sqlalchemy import text
        
        # Test base Production
        prod_conn = engine_production.connect()
        prod_result = prod_conn.execute(text("SELECT 1")).fetchone()
        prod_conn.close()
        print("✅ Base Production (SGAD): Connectée")
        
        # Test base Presence  
        pres_conn = engine_presence.connect()
        pres_result = pres_conn.execute(text("SELECT 1")).fetchone()
        pres_conn.close()
        print("✅ Base Presence (Biométrie): Connectée")
        
        return True
    except Exception as e:
        print(f"❌ Erreur connexion BDD: {e}")
        return False

# Alias pour compatibilité avec les modèles
Base = BasePresence
