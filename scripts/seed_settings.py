"""
UNIGOM Biométrie - Script de Seeding Initial
Lit les variables métier du .env et les insère dans system_settings
"""

import os
import sys
import logging
from pathlib import Path

# Ajouter le répertoire parent au path pour les imports
sys.path.append(str(Path(__file__).parent.parent))

from app.database import SessionProduction
from app.services.config_manager import ConfigManager
from app.models.settings import SystemSetting

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Mapping des variables .env vers les paramètres système
ENV_SETTINGS_MAPPING = {
    # Configuration Hikvision
    'HIKVISION_IP': {
        'category': 'hikvision',
        'key': 'ip',
        'type': 'string',
        'description': 'Adresse IP du terminal Hikvision'
    },
    'HIKVISION_USER': {
        'category': 'hikvision',
        'key': 'user',
        'type': 'string',
        'description': 'Utilisateur Hikvision'
    },
    'HIKVISION_PASSWORD': {
        'category': 'hikvision',
        'key': 'password',
        'type': 'string',
        'description': 'Mot de passe Hikvision'
    },
    'HIKVISION_TIMEOUT': {
        'category': 'hikvision',
        'key': 'timeout',
        'type': 'int',
        'description': 'Délai de réponse max Hikvision (secondes)'
    },
    
    # Configuration ISUP (prioritaire sur support/7660)
    'EHOME_PORT': {
        'category': 'isup',
        'key': 'port',
        'type': 'int',
        'description': 'Port écoute ISUP pour terminaux biométriques'
    },
    'EHOME_KEY': {
        'category': 'isup',
        'key': 'encryption_key',
        'type': 'string',
        'description': 'Clé de chiffrement ISUP/EHome'
    },
    
    # Configuration EHome/ISAPI (fallback)
    'EHOME_SERVER_IP': {
        'category': 'e_home',
        'key': 'server_ip',
        'type': 'string',
        'description': 'IP serveur EHome'
    },
    'EHOME_DEVICE_ACCOUNT': {
        'category': 'e_home',
        'key': 'device_account',
        'type': 'string',
        'description': 'Compte device EHome'
    },
    
    # Configuration Gestion des Présences (Attendance)
    'WORK_START_TIME': {
        'category': 'attendance',
        'key': 'work_start_time',
        'type': 'string',
        'description': 'Heure de début de travail (format HH:MM)'
    },
    'ENTRY_DEADLINE': {
        'category': 'attendance',
        'key': 'entry_deadline',
        'type': 'string',
        'description': 'Heure limite pour entrée sans retard (format HH:MM)'
    },
    'GRACE_LIMIT': {
        'category': 'attendance',
        'key': 'grace_limit',
        'type': 'string',
        'description': 'Délai de grâce pour retard (format HH:MM)'
    },
    # Configuration Système
        'category': 'system',
        'key': 'timezone',
        'type': 'string',
        'description': 'Fuseau horaire UNIGOM'
    },
    
    # Configuration Authentification
    'JWT_EXPIRE_MINUTES': {
        'category': 'auth',
        'key': 'jwt_expire_minutes',
        'type': 'int',
        'description': 'Durée session JWT en minutes'
    },
    
    # Configuration Appareil
    'CAMPUS_ID': {
        'category': 'configuration',
        'key': 'campus_id',
        'type': 'string',
        'description': 'ID du campus'
    },
    'DEVICE_ID': {
        'category': 'configuration',
        'key': 'device_id',
        'type': 'string',
        'description': 'ID de l\'appareil par défaut'
    },
    'DEVICE_SENDS_LOCAL_TIME': {
        'category': 'configuration',
        'key': 'device_sends_local_time',
        'type': 'bool',
        'description': 'L\'appareil envoie l\'heure locale'
    },
    'MAX_FAILED_ATTEMPTS': {
        'category': 'configuration',
        'key': 'max_failed_attempts',
        'type': 'int',
        'description': 'Nombre max de tentatives échouées'
    },
    'LOCKOUT_MINUTES': {
        'category': 'configuration',
        'key': 'lockout_minutes',
        'type': 'int',
        'description': 'Durée de verrouillage en minutes'
    }
}

def seed_settings():
    """
    Peupler la table system_settings depuis les variables .env
    """
    logger.info("🌱 Démarrage du seeding des paramètres système...")
    
    db = SessionProduction()
    try:
        config_manager = ConfigManager(db)
        created_count = 0
        updated_count = 0
        
        for env_var, config in ENV_SETTINGS_MAPPING.items():
            env_value = os.getenv(env_var)
            
            if env_value is None:
                logger.warning(f"⚠️ Variable {env_var} non trouvée dans .env")
                continue
            
            # Vérifier si le paramètre existe déjà
            existing = db.query(SystemSetting).filter_by(
                category=config['category'],
                key_name=config['key']
            ).first()
            
            if existing:
                # Mettre à jour uniquement si la valeur est différente
                if str(existing.value) != str(env_value):
                    logger.info(f"🔄 Mise à jour: {config['category']}.{config['key']} = {env_value}")
                    config_manager.set_value(
                        category=config['category'],
                        key=config['key'],
                        value=env_value,
                        data_type=config['type'],
                        description=config['description'],
                        updated_by='seed_script'
                    )
                    updated_count += 1
                else:
                    logger.debug(f"✅ Déjà à jour: {config['category']}.{config['key']}")
            else:
                # Créer le nouveau paramètre
                logger.info(f"🆕 Création: {config['category']}.{config['key']} = {env_value}")
                config_manager.set_value(
                    category=config['category'],
                    key=config['key'],
                    value=env_value,
                    data_type=config['type'],
                    description=config['description'],
                    updated_by='seed_script'
                )
                created_count += 1
        
        logger.info(f"✅ Seeding terminé: {created_count} créés, {updated_count} mis à jour")
        
        # Afficher un résumé des paramètres
        print("\n" + "="*60)
        print("📋 RÉSUMÉ DES PARAMÈTRES SYSTÈME")
        print("="*60)
        
        all_settings = config_manager.get_all_settings()
        for key, value in sorted(all_settings.items()):
            print(f"  {key}: {value}")
        
        print("="*60)
        
    except Exception as e:
        logger.error(f"❌ Erreur lors du seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def seed_sample_terminal():
    """
    Créer un terminal biométrique d'exemple pour les tests
    """
    logger.info("🖥️ Création du terminal biométrique d'exemple...")
    
    db = SessionProduction()
    try:
        from app.models.settings import BiometricTerminal
        
        # Vérifier si un terminal existe déjà
        existing = db.query(BiometricTerminal).first()
        if existing:
            logger.info("✅ Un terminal existe déjà, skipping...")
            return
        
        # Créer un terminal d'exemple avec les valeurs du .env
        terminal = BiometricTerminal(
            id=os.getenv('DEVICE_ID', 'HIK001'),
            name="Terminal Principal UNIGOM",
            location="Campus de KINYUMBA",
            ip=os.getenv('HIKVISION_IP', '95.216.18.174'),
            port=80,
            ehome_port=int(os.getenv('EHOME_PORT', '7660')),
            ehome_server_ip=os.getenv('EHOME_SERVER_IP', 'api-presence.rhunigom.com'),
            ehome_device_account=os.getenv('EHOME_DEVICE_ACCOUNT', 'Unigom'),
            ehome_key=os.getenv('EHOME_KEY', 'Unigom2026'),  # Clé par défaut du terminal
            device_model="DS-K1T804BEF",
            firmware_version="V2.3.4",
            serial_number="DS-K1T804BEF2023UNIGOM001",
            status='offline',
            enabled=True,
            config={
                "timezone": os.getenv('TIMEZONE', 'Africa/Lubumbashi'),
                "max_users": 5000,
                "template_format": "ISO19794-2",
                "supports_face": True,
                "supports_fingerprint": True,
                "supports_card": True,
                "encryption_source": "system_settings",  # 🔥 Clé depuis system_settings.isup.encryption_key
                "isup_port_source": "system_settings.isup.port"
            },
            updated_by='seed_script'
        )
        
        db.add(terminal)
        db.commit()
        
        logger.info(f"✅ Terminal créé: {terminal.id} - {terminal.name} ({terminal.ip})")
        
    except Exception as e:
        logger.error(f"❌ Erreur création terminal: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def verify_seeding():
    """
    Vérifier que le seeding a bien été effectué
    """
    logger.info("🔍 Vérification du seeding...")
    
    db = SessionProduction()
    try:
        config_manager = ConfigManager(db)
        
        # Vérifier les paramètres critiques
        critical_settings = [
            ('system', 'timezone'),
            ('hikvision', 'ip'),
            ('hikvision', 'timeout'),
            ('support', '7660'),
            ('auth', 'jwt_expire_minutes')
        ]
        
        all_ok = True
        for category, key in critical_settings:
            value = config_manager.get_value(category, key)
            if value is None:
                logger.error(f"❌ Paramètre critique manquant: {category}.{key}")
                all_ok = False
            else:
                logger.info(f"✅ Paramètre OK: {category}.{key} = {value}")
        
        # Vérifier les terminaux
        terminals = config_manager.get_enabled_terminals()
        logger.info(f"🖥️ Nombre de terminaux activés: {len(terminals)}")
        
        if all_ok:
            logger.info("🎉 Vérification réussie - Architecture Database-First prête!")
        else:
            logger.error("❌ Vérification échouée - Des paramètres critiques manquent")
        
        return all_ok
        
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 LANCEMENT DU SEEDING DATABASE-FIRST")
    print("=" * 50)
    
    try:
        # 1. Seeding des paramètres
        seed_settings()
        
        # 2. Création terminal d'exemple
        seed_sample_terminal()
        
        # 3. Vérification
        success = verify_seeding()
        
        if success:
            print("\n🎯 SUCCÈS: L'architecture Database-First est maintenant opérationnelle!")
            print("📚 Le système peut maintenant fonctionner sans valeurs en dur dans le code.")
        else:
            print("\n⚠️ ATTENTION: Certains paramètres critiques manquent.")
            print("🔧 Veuillez vérifier votre fichier .env et relancer le script.")
            
    except Exception as e:
        logger.error(f"💥 Erreur fatale lors du seeding: {e}")
        sys.exit(1)
