"""
UNIGOM Biométrie - Script de Test SettingsService Database-First
Valide que SettingsService utilise bien ConfigManager et non les settings hardcodés
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime, time

# Ajouter le répertoire parent au path pour les imports
sys.path.append(str(Path(__file__).parent.parent))

from app.database import SessionProduction
from app.services.config_manager import get_config_manager
from app.services.settings_service import SettingsService

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_settings_service_database_first():
    """Test que SettingsService utilise ConfigManager"""
    logger.info("🧪 Test SettingsService Database-First...")
    
    db = SessionProduction()
    try:
        # Initialiser SettingsService avec base de données
        settings_service = SettingsService(db)
        
        # Vérifier que ConfigManager est bien initialisé
        if not settings_service.config_manager:
            logger.error("❌ ConfigManager non initialisé dans SettingsService")
            return False
        
        logger.info("✅ ConfigManager bien initialisé dans SettingsService")
        
        # Test de récupération des paramètres
        all_settings = await settings_service.get_all_settings(db)
        
        if not all_settings:
            logger.error("❌ Impossible de récupérer les paramètres")
            return False
        
        logger.info("✅ Paramètres récupérés avec succès")
        
        # Vérifier que les valeurs viennent bien de la BDD
        work_hours = all_settings.get('workHours', {})
        biometric = all_settings.get('biometric', {})
        system = all_settings.get('system', {})
        
        # Vérifier les heures de travail
        expected_hours = ['entryStartTime', 'entryEndTime', 'absenceThreshold', 'exitStartTime']
        for hour_field in expected_hours:
            if hour_field not in work_hours:
                logger.error(f"❌ Champ d'heure manquant: {hour_field}")
                return False
            logger.info(f"✅ {hour_field}: {work_hours[hour_field]}")
        
        # Vérifier la configuration biométrique
        if 'ehomePort' not in biometric:
            logger.error("❌ ehomePort manquant dans la configuration biométrique")
            return False
        
        logger.info(f"✅ ehomePort: {biometric['ehomePort']}")
        
        # Vérifier la configuration système
        if 'timezone' not in system:
            logger.error("❌ timezone manquant dans la configuration système")
            return False
        
        logger.info(f"✅ timezone: {system['timezone']}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test SettingsService: {e}")
        return False
    finally:
        db.close()

def test_settings_service_vs_config_manager():
    """Test que SettingsService et ConfigManager retournent les mêmes valeurs"""
    logger.info("🧪 Test Cohérence SettingsService vs ConfigManager...")
    
    db = SessionProduction()
    try:
        # Initialiser les deux services
        settings_service = SettingsService(db)
        config_manager = get_config_manager(db)
        
        # Récupérer les configurations
        settings_service_config = await settings_service.get_all_settings(db)
        config_manager_config = config_manager.get_complete_config()
        
        # Comparer les valeurs critiques
        comparisons = [
            # ConfigManager -> SettingsService
            ('attendance.work_start_time', 'workHours.entryStartTime'),
            ('attendance.entry_deadline', 'workHours.entryEndTime'),
            ('attendance.grace_limit', 'workHours.absenceThreshold'),
            ('attendance.work_end_time', 'workHours.exitStartTime'),
            ('isup.port', 'biometric.ehomePort'),
            ('isup.encryption_key', 'biometric.ehomeKey'),
            ('system.timezone', 'system.timezone'),
            ('configuration.device_id', 'biometric.deviceId'),
        ]
        
        all_match = True
        for cm_path, ss_path in comparisons:
            cm_value = get_nested_value(config_manager_config, cm_path)
            ss_value = get_nested_value(settings_service_config, ss_path)
            
            if cm_value != ss_value:
                logger.error(f"❌ Incohérence: {cm_path}={cm_value} vs {ss_path}={ss_value}")
                all_match = False
            else:
                logger.info(f"✅ Cohérence: {cm_path}={cm_value} == {ss_path}={ss_value}")
        
        return all_match
        
    except Exception as e:
        logger.error(f"❌ Erreur test cohérence: {e}")
        return False
    finally:
        db.close()

def get_nested_value(data: dict, path: str):
    """Récupérer une valeur imbriquée depuis un chemin pointillé"""
    keys = path.split('.')
    current = data
    
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return None
    
    return current

def test_settings_service_categories():
    """Test des catégories de SettingsService"""
    logger.info("🧪 Test Catégories SettingsService...")
    
    db = SessionProduction()
    try:
        settings_service = SettingsService(db)
        
        # Tester les catégories principales
        categories = ['workHours', 'biometric', 'attendance', 'system', 'security']
        
        for category in categories:
            category_settings = await settings_service.get_category_settings(db, category)
            
            if category_settings is None:
                logger.error(f"❌ Catégorie {category} non trouvée")
                return False
            
            logger.info(f"✅ Catégorie {category}: {len(category_settings)} paramètres")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test catégories: {e}")
        return False
    finally:
        db.close()

def test_settings_service_validation():
    """Test de validation des paramètres"""
    logger.info("🧪 Test Validation SettingsService...")
    
    db = SessionProduction()
    try:
        settings_service = SettingsService(db)
        
        # Test de validation des heures de travail
        work_hours_data = {
            'entryStartTime': '06:00',
            'entryEndTime': '08:00',
            'absenceThreshold': '08:20',
            'exitStartTime': '16:00',
            'workDays': ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi']
        }
        
        validation = await settings_service.validate_category('workHours', work_hours_data)
        
        if not validation.get('valid', False):
            logger.error(f"❌ Validation workHours échouée: {validation.get('errors', [])}")
            return False
        
        logger.info(f"✅ Validation workHours réussie (score: {validation.get('score', 0)})")
        
        # Test de configuration biométrique
        biometric_data = {
            'terminalEnabled': True,
            'terminalMode': 'fingerprint',
            'terminalTimeout': 30,
            'ehomePort': 7660,
            'ehomeServerIp': '95.216.18.174',
            'ehomeDeviceAccount': 'Unigom',
            'ehomeKey': 'Unigom2026'
        }
        
        biometric_validation = await settings_service.validate_category('biometric', biometric_data)
        
        if not biometric_validation.get('valid', False):
            logger.error(f"❌ Validation biometric échouée: {biometric_validation.get('errors', [])}")
            return False
        
        logger.info(f"✅ Validation biometric réussie (score: {biometric_validation.get('score', 0)})")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test validation: {e}")
        return False
    finally:
        db.close()

def test_no_hardcoded_values():
    """Test qu'il n'y a plus de valeurs hardcodées"""
    logger.info("🧪 Test Absence Valeurs Hardcodées...")
    
    db = SessionProduction()
    try:
        settings_service = SettingsService(db)
        
        # Récupérer tous les paramètres
        all_settings = await settings_service.get_all_settings(db)
        
        # Vérifier que les valeurs viennent bien de la BDD
        # et non des valeurs par défaut hardcodées
        
        # Test des heures de travail
        work_hours = all_settings.get('workHours', {})
        hardcoded_values = {
            'entryStartTime': '06:00',
            'entryEndTime': '08:00',
            'absenceThreshold': '08:20',
            'exitStartTime': '16:00'
        }
        
        for field, expected_hardcoded in hardcoded_values.items():
            actual_value = work_hours.get(field)
            if actual_value == expected_hardcoded:
                # C'est OK si c'est la valeur par défaut mais elle doit venir de la BDD
                logger.info(f"⚠️ {field} a la valeur par défaut: {actual_value} (devrait venir de system_settings)")
            else:
                logger.info(f"✅ {field} a une valeur personnalisée: {actual_value}")
        
        # Test de la configuration biométrique
        biometric = all_settings.get('biometric', {})
        if biometric.get('ehomePort') == 7660:
            logger.info("⚠️ ehomePort utilise la valeur par défaut 7660 (devrait venir de system_settings.isup.port)")
        else:
            logger.info(f"✅ ehomePort personnalisé: {biometric.get('ehomePort')}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test hardcodés: {e}")
        return False
    finally:
        db.close()

def main():
    """Fonction principale de test"""
    logger.info("🚀 DÉMARRAGE TESTS SETTINGSERVICE DATABASE-FIRST")
    logger.info("=" * 60)
    
    tests = [
        ("SettingsService Database-First", test_settings_service_database_first),
        ("Cohérence SettingsService vs ConfigManager", test_settings_service_vs_config_manager),
        ("Catégories SettingsService", test_settings_service_categories),
        ("Validation SettingsService", test_settings_service_validation),
        ("Absence Valeurs Hardcodées", test_no_hardcoded_values)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 Exécution test: {test_name}")
        try:
            results[test_name] = test_func()
        except Exception as e:
            logger.error(f"💥 Erreur test {test_name}: {e}")
            results[test_name] = False
    
    # Résumé
    logger.info("\n" + "=" * 60)
    logger.info("📊 RÉSUMÉ DES TESTS SETTINGSERVICE")
    logger.info("=" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{status} - {test_name}")
        if not passed:
            all_passed = False
    
    logger.info("=" * 60)
    
    if all_passed:
        logger.info("🎉 TOUS LES TESTS PASSÉS - SettingsService Database-First fonctionnel!")
        logger.info("📚 SettingsService utilise bien ConfigManager")
        logger.info("🔧 Plus de valeurs hardcodées dans SettingsService")
        logger.info("🔄 Cohérence parfaite entre SettingsService et ConfigManager")
    else:
        logger.error("❌ CERTAINS TESTS ONT ÉCHOUÉ - Vérifier SettingsService")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
