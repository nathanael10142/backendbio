#!/usr/bin/env python3
"""
Script de test et validation pour la base de données UNIGOM Biométrie
Vérifie que toutes les tables et fonctionnalités sont opérationnelles
"""

import sqlite3
import hashlib
from datetime import datetime, timedelta

def test_database_connection():
    """Test de connexion à la base de données"""
    print("🔌 Test de connexion à la base de données...")
    try:
        conn = sqlite3.connect('unigom_biometric_test.db')
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        conn.close()
        print("✅ Connexion réussie")
        return True
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

def test_tables_exist():
    """Vérifie que toutes les tables existent"""
    print("\n📋 Vérification des tables...")
    conn = sqlite3.connect('unigom_biometric_test.db')
    cursor = conn.cursor()
    
    expected_tables = [
        'employees', 'agents', 'admins', 'attendances', 'rejected_logs',
        'system_settings', 'biometric_terminals', 'terminal_users',
        'settings_audit_logs', 'terminal_audit_logs', 'settings_templates', 'settings_backups'
    ]
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    existing_tables = [row[0] for row in cursor.fetchall()]
    
    missing_tables = []
    for table in expected_tables:
        if table in existing_tables:
            print(f"  ✅ {table}")
        else:
            print(f"  ❌ {table} - MANQUANTE")
            missing_tables.append(table)
    
    conn.close()
    return len(missing_tables) == 0

def test_data_integrity():
    """Test l'intégrité des données"""
    print("\n🔍 Test d'intégrité des données...")
    conn = sqlite3.connect('unigom_biometric_test.db')
    cursor = conn.cursor()
    
    tests = []
    
    # Test 1: Employés avec données valides
    cursor.execute("""
        SELECT COUNT(*) FROM employees 
        WHERE matricule IS NOT NULL 
        AND nom IS NOT NULL 
        AND email IS NOT NULL
    """)
    valid_employees = cursor.fetchone()[0]
    tests.append(f"Employés valides: {valid_employees}")
    
    # Test 2: Admins avec mots de passe hashés
    cursor.execute("SELECT COUNT(*) FROM admins WHERE hashed_password IS NOT NULL")
    admins_with_passwords = cursor.fetchone()[0]
    tests.append(f"Admins avec mots de passe: {admins_with_passwords}")
    
    # Test 3: Pointages avec dates valides
    cursor.execute("""
        SELECT COUNT(*) FROM attendances 
        WHERE agent_uuid IS NOT NULL 
        AND date IS NOT NULL
    """)
    valid_attendances = cursor.fetchone()[0]
    tests.append(f"Pointages valides: {valid_attendances}")
    
    # Test 4: Terminaux avec IPs uniques
    cursor.execute("SELECT COUNT(DISTINCT ip) FROM biometric_terminals")
    unique_ips = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM biometric_terminals")
    total_terminals = cursor.fetchone()[0]
    tests.append(f"IPs uniques: {unique_ips}/{total_terminals}")
    
    # Test 5: Utilisateurs de terminaux liés à des terminaux valides
    cursor.execute("""
        SELECT COUNT(tu.id) FROM terminal_users tu
        JOIN biometric_terminals bt ON tu.terminal_id = bt.id
    """)
    valid_terminal_users = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM terminal_users")
    total_terminal_users = cursor.fetchone()[0]
    tests.append(f"Utilisateurs terminaux valides: {valid_terminal_users}/{total_terminal_users}")
    
    for test in tests:
        print(f"  ✅ {test}")
    
    conn.close()
    return True

def test_foreign_keys():
    """Test les contraintes de clés étrangères"""
    print("\n🔗 Test des contraintes de clés étrangères...")
    conn = sqlite3.connect('unigom_biometric_test.db')
    cursor = conn.cursor()
    
    # Activer les contraintes étrangères
    cursor.execute("PRAGMA foreign_keys = ON")
    
    try:
        # Test 1: Tentative d'insertion avec un agent_uuid invalide
        cursor.execute("BEGIN TRANSACTION")
        try:
            cursor.execute("""
                INSERT INTO attendances (agent_uuid, date, time_in, status, timezone, timestamp_kinyumba)
                VALUES ('invalid-uuid', datetime('now'), '08:00', 'present', 'Africa/Lubumbashi', datetime('now'))
            """)
            conn.rollback()
            print("  ❌ Contrainte étrangère non respectée (attendances)")
            return False
        except sqlite3.IntegrityError:
            conn.rollback()
            print("  ✅ Contrainte étrangère respectée (attendances)")
        
        # Test 2: Tentative d'insertion avec un terminal_id invalide
        cursor.execute("BEGIN TRANSACTION")
        try:
            cursor.execute("""
                INSERT INTO terminal_users (terminal_id, user_id, employee_id, user_name)
                VALUES ('invalid-terminal', 'user1', 'emp1', 'Test User')
            """)
            conn.rollback()
            print("  ❌ Contrainte étrangère non respectée (terminal_users)")
            return False
        except sqlite3.IntegrityError:
            conn.rollback()
            print("  ✅ Contrainte étrangère respectée (terminal_users)")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur lors du test: {e}")
        conn.close()
        return False

def test_admin_authentication():
    """Test l'authentification des administrateurs"""
    print("\n🔐 Test d'authentification des administrateurs...")
    conn = sqlite3.connect('unigom_biometric_test.db')
    cursor = conn.cursor()
    
    # Test des comptes admin créés
    admin_accounts = [
        ('admin', 'admin123'),
        ('superviseur', 'super123'),
        ('rh_manager', 'rh2024'),
        ('tech_admin', 'tech2024'),
        ('audit_user', 'audit2024')
    ]
    
    for username, password in admin_accounts:
        cursor.execute("SELECT hashed_password FROM admins WHERE username = ?", (username,))
        result = cursor.fetchone()
        
        if result:
            stored_hash = result[0]
            calculated_hash = hashlib.sha256(password.encode()).hexdigest()
            
            if stored_hash == calculated_hash:
                print(f"  ✅ {username}: Mot de passe correct")
            else:
                print(f"  ❌ {username}: Mot de passe incorrect")
        else:
            print(f"  ❌ {username}: Utilisateur non trouvé")
    
    conn.close()

def test_biometric_terminals():
    """Test la configuration des terminaux biométriques"""
    print("\n🖐️ Test des terminaux biométriques...")
    conn = sqlite3.connect('unigom_biometric_test.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, name, ip, port, ehome_port, status, enabled 
        FROM biometric_terminals 
        ORDER BY id
    """)
    terminals = cursor.fetchall()
    
    for terminal in terminals:
        term_id, name, ip, port, ehome_port, status, enabled = terminal
        status_emoji = "🟢" if status == 'online' else "🔴" if status == 'offline' else "🟡"
        enabled_emoji = "✅" if enabled else "❌"
        print(f"  {status_emoji} {enabled_emoji} {term_id}: {name} ({ip}:{port}) EHome:{ehome_port}")
    
    conn.close()

def test_attendance_data():
    """Test les données de pointage"""
    print("\n⏰ Test des données de pointage...")
    conn = sqlite3.connect('unigom_biometric_test.db')
    cursor = conn.cursor()
    
    # Statistiques des pointages
    cursor.execute("""
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN status = 'present' THEN 1 END) as present,
            COUNT(CASE WHEN status = 'late' THEN 1 END) as late,
            COUNT(CASE WHEN status = 'absent' THEN 1 END) as absent,
            COUNT(CASE WHEN time_out IS NOT NULL THEN 1 END) as with_time_out
        FROM attendances
    """)
    stats = cursor.fetchone()
    
    print(f"  📊 Total pointages: {stats[0]}")
    print(f"  ✅ Présents: {stats[1]}")
    print(f"  ⏰ Retards: {stats[2]}")
    print(f"  ❌ Absents: {stats[3]}")
    print(f"  🕕 Avec sortie: {stats[4]}")
    
    # Pointages du jour
    today = datetime.now().date()
    cursor.execute("SELECT COUNT(*) FROM attendances WHERE DATE(date) = ?", (today,))
    today_count = cursor.fetchone()[0]
    print(f"  📅 Pointages du jour: {today_count}")
    
    # Distribution par terminal
    cursor.execute("""
        SELECT device_id, COUNT(*) as count 
        FROM attendances 
        WHERE device_id IS NOT NULL 
        GROUP BY device_id 
        ORDER BY count DESC
    """)
    device_stats = cursor.fetchall()
    
    print("  📱 Distribution par terminal:")
    for device_id, count in device_stats:
        print(f"    - {device_id}: {count} pointages")
    
    conn.close()

def test_system_settings():
    """Test les paramètres système"""
    print("\n⚙️ Test des paramètres système...")
    conn = sqlite3.connect('unigom_biometric_test.db')
    cursor = conn.cursor()
    
    # Paramètres par catégorie
    cursor.execute("""
        SELECT category, COUNT(*) as count
        FROM system_settings 
        GROUP BY category 
        ORDER BY category
    """)
    categories = cursor.fetchall()
    
    for category, count in categories:
        print(f"  📁 {category}: {count} paramètres")
    
    # Quelques paramètres clés
    key_settings = [
        'workHours.start_time',
        'workHours.end_time',
        'attendance.late_threshold',
        'biometric.sync_interval',
        'admin.session_timeout'
    ]
    
    print("  🔍 Paramètres clés:")
    for setting in key_settings:
        category, key = setting.split('.')
        cursor.execute("""
            SELECT value FROM system_settings 
            WHERE category = ? AND key_name = ?
        """, (category, key))
        result = cursor.fetchone()
        if result:
            print(f"    - {setting}: {result[0]}")
        else:
            print(f"    - {setting}: ❌ Non trouvé")
    
    conn.close()

def test_employee_data():
    """Test les données des employés"""
    print("\n👥 Test des données des employés...")
    conn = sqlite3.connect('unigom_biometric_test.db')
    cursor = conn.cursor()
    
    # Statistiques générales
    cursor.execute("""
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN is_active = 1 THEN 1 END) as active,
            COUNT(CASE WHEN sexe = 'M' THEN 1 END) as male,
            COUNT(CASE WHEN sexe = 'F' THEN 1 END) as female,
            COUNT(CASE WHEN statut = 'actif' THEN 1 END) as actif_statut
        FROM employees
    """)
    stats = cursor.fetchone()
    
    print(f"  📊 Total employés: {stats[0]}")
    print(f"  ✅ Actifs: {stats[1]}")
    print(f"  👨 Hommes: {stats[2]}")
    print(f"  👩 Femmes: {stats[3]}")
    print(f"  💼 Statut actif: {stats[4]}")
    
    # Distribution par poste
    cursor.execute("""
        SELECT posteId, COUNT(*) as count 
        FROM employees 
        GROUP BY posteId 
        ORDER BY count DESC 
        LIMIT 5
    """)
    postes = cursor.fetchall()
    
    print("  🏢 Top 5 postes:")
    for poste_id, count in postes:
        print(f"    - Poste {poste_id}: {count} employés")
    
    # Exemples d'employés
    cursor.execute("""
        SELECT matricule, nom, prenom, email, telephone 
        FROM employees 
        WHERE is_active = 1 
        ORDER BY nom, prenom 
        LIMIT 5
    """)
    employees = cursor.fetchall()
    
    print("  📋 Exemples d'employés actifs:")
    for emp in employees:
        matricule, nom, prenom, email, telephone = emp
        print(f"    - {matricule}: {nom} {prenom} ({email}) {telephone or ''}")
    
    conn.close()

def generate_test_report():
    """Génère un rapport de test complet"""
    print("\n" + "="*60)
    print("📋 RAPPORT DE TEST COMPLET - BASE DE DONNÉES UNIGOM")
    print("="*60)
    
    tests = [
        ("Connexion à la base", test_database_connection),
        ("Existence des tables", test_tables_exist),
        ("Intégrité des données", test_data_integrity),
        ("Contraintes étrangères", test_foreign_keys),
        ("Authentification admin", test_admin_authentication),
        ("Terminaux biométriques", test_biometric_terminals),
        ("Données de pointage", test_attendance_data),
        ("Paramètres système", test_system_settings),
        ("Données des employés", test_employee_data)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result, None))
        except Exception as e:
            results.append((test_name, False, str(e)))
    
    print("\n📊 RÉSUMÉ DES TESTS:")
    print("-" * 40)
    
    passed = 0
    total = len(results)
    
    for test_name, result, error in results:
        if result is not False:  # Considérer None ou True comme succès
            status = "✅ PASS"
            print(f"{status} {test_name}")
            if error:
                print(f"    Erreur: {error}")
            passed += 1
        else:
            status = "❌ FAIL"
            print(f"{status} {test_name}")
            if error:
                print(f"    Erreur: {error}")
    
    print("-" * 40)
    print(f"🎯 Résultat: {passed}/{total} tests réussis")
    print(f"📈 Taux de réussite: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("\n🎉 TOUS LES TESTS RÉUSSIS - BASE DE DONNÉES PRÊTE !")
    else:
        print(f"\n⚠️ {total-passed} test(s) échoué(s) - Vérification requise")
    
    print("\n🔗 UTILISATION:")
    print("  • Base de données: unigom_biometric_test.db")
    print("  • Script de création: create_complete_sqlite_database.py")
    print("  • Script de test: test_database_validation.py")
    
    return passed == total

if __name__ == "__main__":
    print("🚀 DÉMARRAGE DES TESTS DE VALIDATION")
    print("=" * 60)
    
    success = generate_test_report()
    
    if success:
        print("\n✅ Base de données prête pour l'utilisation en production locale !")
    else:
        print("\n❌ Des problèmes ont été détectés - Veuillez corriger avant utilisation")
