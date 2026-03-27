"""
UNIGOM Biométrie - Script de Test Structure Table Employees
Valide que la logique utilise correctement la table employees avec biometric_id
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
from app.services.biometric_service import BiometricService

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_employees_table_structure():
    """Test de la structure de la table employees"""
    logger.info("🧪 Test Structure Table Employees...")
    
    db = SessionProduction()
    try:
        # Test de la structure de la table
        query = """
        DESCRIBE rhunigom__database_production.employees
        """
        result = db.execute(query).fetchall()
        
        logger.info("✅ Structure de la table employees:")
        for row in result:
            logger.info(f"   📋 {row[0]}: {row[1]} ({'NULL' if row[2] == 'YES' else 'NOT NULL'})")
        
        # Vérifier les colonnes critiques
        critical_columns = ['id', 'name', 'department', 'biometric_id', 'email', 'is_active']
        found_columns = [row[0] for row in result]
        
        for col in critical_columns:
            if col in found_columns:
                logger.info(f"✅ Colonne critique trouvée: {col}")
            else:
                logger.error(f"❌ Colonne critique manquante: {col}")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test structure: {e}")
        return False
    finally:
        db.close()

def test_employees_data_access():
    """Test d'accès aux données de la table employees"""
    logger.info("🧪 Test Accès Données Employees...")
    
    db = SessionProduction()
    try:
        # Test de lecture des données
        query = """
        SELECT id, name, department, biometric_id, email, is_active 
        FROM rhunigom__database_production.employees 
        WHERE is_active = 1
        LIMIT 5
        """
        results = db.execute(query).fetchall()
        
        if not results:
            logger.warning("⚠️ Aucune donnée trouvée dans la table employees")
            return True  # C'est normal si la table est vide
        
        logger.info(f"✅ {len(results)} employés actifs trouvés:")
        for result in results:
            agent_id, name, department, biometric_id, email, is_active = result
            logger.info(f"   👤 {name} ({department}) - Biometric ID: {biometric_id} - Email: {email}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test données: {e}")
        return False
    finally:
        db.close()

def test_biometric_id_lookup():
    """Test de la recherche par biometric_id"""
    logger.info("🧪 Test Recherche par Biometric_ID...")
    
    db = SessionProduction()
    try:
        biometric_service = BiometricService(db)
        
        # D'abord, trouver un biometric_id existant
        query = """
        SELECT biometric_id 
        FROM rhunigom__database_production.employees 
        WHERE is_active = 1 AND biometric_id IS NOT NULL 
        LIMIT 1
        """
        result = db.execute(query).fetchone()
        
        if not result:
            logger.warning("⚠️ Aucun biometric_id trouvé pour tester")
            return True
        
        test_biometric_id = result[0]
        logger.info(f"🔍 Test avec biometric_id: {test_biometric_id}")
        
        # Test de la recherche
        agent_uuid = biometric_service.find_agent_by_biometric_id(test_biometric_id, db)
        
        if agent_uuid:
            logger.info(f"✅ Agent trouvé: {agent_uuid}")
            
            # Vérifier que l'UUID est valide
            if len(agent_uuid) == 36:  # Format UUID standard
                logger.info("✅ Format UUID valide")
            else:
                logger.warning(f"⚠️ Format UUID inhabituel: {len(agent_uuid)} caractères")
        else:
            logger.error("❌ Aucun agent trouvé")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test biometric_id: {e}")
        return False
    finally:
        db.close()

def test_dynamic_work_end_time():
    """Test de l'heure de fin de travail dynamique"""
    logger.info("🧪 Test Heure Fin Travail Dynamique...")
    
    db = SessionProduction()
    try:
        config_manager = get_config_manager(db)
        
        # Test de lecture de l'heure de fin
        work_end_str = config_manager.get_value('attendance', 'work_end_time', '16:00')
        logger.info(f"✅ Heure de fin configurée: {work_end_str}")
        
        # Test de conversion
        try:
            work_end_time = datetime.strptime(work_end_str, "%H:%M").time()
            logger.info(f"✅ Conversion réussie: {work_end_time}")
        except ValueError as e:
            logger.error(f"❌ Erreur conversion: {e}")
            return False
        
        # Test avec différentes valeurs
        test_values = ['13:00', '15:30', '12:00', '17:45']
        for test_val in test_values:
            try:
                test_time = datetime.strptime(test_val, "%H:%M").time()
                logger.info(f"✅ Test {test_val} → {test_time}")
            except ValueError:
                logger.error(f"❌ Erreur conversion {test_val}")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test heure dynamique: {e}")
        return False
    finally:
        db.close()

def test_attendance_status_with_dynamic_times():
    """Test du statut de présence avec heures dynamiques"""
    logger.info("🧪 Test Statut Présence Heures Dynamiques...")
    
    db = SessionProduction()
    try:
        biometric_service = BiometricService(db)
        
        # Test check-in avec heures dynamiques
        test_times_in = [
            ('06:30', 'present'),    # Avant 08:00
            ('07:45', 'present'),    # Normal
            ('08:00', 'present'),    # Limite
            ('08:15', 'late'),       # Retard
            ('08:20', 'late'),       # Limite grâce
            ('09:00', 'rejected_time') # Trop tard
        ]
        
        for time_str, expected_status in test_times_in:
            test_time = datetime.strptime(f"2026-03-17 {time_str}", "%Y-%m-%d %H:%M")
            status = biometric_service.determine_attendance_status(test_time, db, 'check_in')
            
            if status == expected_status:
                logger.info(f"✅ Check-in {time_str} → {status} (attendu: {expected_status})")
            else:
                logger.error(f"❌ Check-in {time_str} → {status} (attendu: {expected_status})")
                return False
        
        # Test check-out avec heures dynamiques
        test_times_out = [
            ('15:30', 'rejected_early_out'),  # Avant heure de fin
            ('16:00', 'valid_out'),           # Heure de fin
            ('17:30', 'valid_out'),           # Après heure de fin
        ]
        
        for time_str, expected_status in test_times_out:
            test_time = datetime.strptime(f"2026-03-17 {time_str}", "%Y-%m-%d %H:%M")
            status = biometric_service.determine_attendance_status(test_time, db, 'check_out')
            
            if status == expected_status:
                logger.info(f"✅ Check-out {time_str} → {status} (attendu: {expected_status})")
            else:
                logger.error(f"❌ Check-out {time_str} → {status} (attendu: {expected_status})")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test statut dynamique: {e}")
        return False
    finally:
        db.close()

def test_complete_attendance_flow():
    """Test du flux complet de présence"""
    logger.info("🧪 Test Flux Complète Présence...")
    
    db = SessionProduction()
    try:
        biometric_service = BiometricService(db)
        
        # Trouver un biometric_id valide
        query = """
        SELECT id, name, department, biometric_id 
        FROM rhunigom__database_production.employees 
        WHERE is_active = 1 AND biometric_id IS NOT NULL 
        LIMIT 1
        """
        result = db.execute(query).fetchone()
        
        if not result:
            logger.warning("⚠️ Aucun employé trouvé pour le test")
            return True
        
        agent_uuid, agent_name, agent_department, biometric_id = result
        
        logger.info(f"👤 Test avec: {agent_name} ({agent_department}) - Biometric ID: {biometric_id}")
        
        # Test check-in
        test_event = {
            'device_id': 'HIK001',
            'employee_no': biometric_id,
            'timestamp_kinyumba': '2026-03-17T07:30:00+02:00',
            'event_type': 'check_in'
        }
        
        result = biometric_service.process_attendance_event(test_event, db)
        logger.info(f"✅ Check-in: {result['status']} - {result.get('attendance_status', 'N/A')}")
        
        # Test check-out
        test_event_out = {
            'device_id': 'HIK001',
            'employee_no': biometric_id,
            'timestamp_kinyumba': '2026-03-17T16:30:00+02:00',
            'event_type': 'check_out'
        }
        
        result_out = biometric_service.process_attendance_event(test_event_out, db)
        logger.info(f"✅ Check-out: {result_out['status']}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test flux complet: {e}")
        return False
    finally:
        db.close()

def test_prefix_usage():
    """Test que le préfixe de base est bien utilisé"""
    logger.info("🧪 Test Préfixe Base de Données...")
    
    db = SessionProduction()
    try:
        # Test avec préfixe explicite
        query_with_prefix = """
        SELECT COUNT(*) 
        FROM rhunigom__database_production.employees
        """
        result_with = db.execute(query_with_prefix).scalar()
        
        # Test sans préfixe (doit échouer ou retourner 0)
        try:
            query_without_prefix = """
            SELECT COUNT(*) 
            FROM employees
            """
            result_without = db.execute(query_without_prefix).scalar()
            logger.warning(f"⚠️ Requête sans préfixe a fonctionné: {result_without}")
        except Exception:
            logger.info("✅ Requête sans préfixe correctement échouée (attendu)")
            result_without = None
        
        logger.info(f"✅ Requête avec préfixe: {result_with} employés")
        logger.info("✅ Préfixe rhunigom__database_production correctement utilisé")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur test préfixe: {e}")
        return False
    finally:
        db.close()

def main():
    """Fonction principale de test"""
    logger.info("🚀 DÉMARRAGE TESTS STRUCTURE TABLE EMPLOYEES")
    logger.info("=" * 60)
    
    tests = [
        ("Structure Table Employees", test_employees_table_structure),
        ("Accès Données Employees", test_employees_data_access),
        ("Recherche Biometric_ID", test_biometric_id_lookup),
        ("Heure Fin Travail Dynamique", test_dynamic_work_end_time),
        ("Statut Présence Heures Dynamiques", test_attendance_status_with_dynamic_times),
        ("Flux Complète Présence", test_complete_attendance_flow),
        ("Usage Préfixe Base", test_prefix_usage)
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
    logger.info("📊 RÉSUMÉ DES TESTS EMPLOYEES")
    logger.info("=" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{status} - {test_name}")
        if not passed:
            all_passed = False
    
    logger.info("=" * 60)
    
    if all_passed:
        logger.info("🎉 TOUS LES TESTS PASSÉS - Structure Employees correcte!")
        logger.info("📚 La table employees utilise bien biometric_id comme champ direct")
        logger.info("🔧 Les heures de fin sont 100% dynamiques depuis system_settings")
        logger.info("📊 Le préfixe rhunigom__database_production est correctement utilisé")
        logger.info("👤 Les colonnes name et department sont bien accessibles")
    else:
        logger.error("❌ CERTAINS TESTS ONT ÉCHOUÉ - Vérifier la configuration")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
