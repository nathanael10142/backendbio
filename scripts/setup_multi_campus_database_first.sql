-- UNIGOM Biométrie - Configuration Multi-Campus Database-First
-- Script SQL pour configurer tous les paramètres multi-campus
-- Architecture 100% Database-First avec support multi-campus

USE rhunigom_presence;

-- =====================================================
-- 1. CONFIGURATION ISUP (Prioritaire)
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Port d'écoute ISUP
('isup', 'port', '7660', 'int', 'Port d''écoute ISUP pour terminaux biométriques', NOW(), NOW(), 'setup_script'),

-- Clé de chiffrement ISUP/EHome
('isup', 'encryption_key', 'Unigom2026', 'string', 'Clé de chiffrement ISUP/EHome pour tous les terminaux', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 2. CONFIGURATION GESTION PRÉSENCES MULTI-CAMPUS
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Heure de début de travail
('attendance', 'work_start_time', '06:00', 'string', 'Heure de début de travail (format HH:MM)', NOW(), NOW(), 'setup_script'),

-- Heure limite d'entrée sans retard
('attendance', 'entry_deadline', '08:00', 'string', 'Heure limite pour entrée sans retard (format HH:MM)', NOW(), NOW(), 'setup_script'),

-- Délai de grâce pour retard
('attendance', 'grace_limit', '08:20', 'string', 'Délai de grâce pour retard (format HH:MM)', NOW(), NOW(), 'setup_script'),

-- Heure de fin de travail
('attendance', 'work_end_time', '16:00', 'string', 'Heure de fin de travail (format HH:MM)', NOW(), NOW(), 'setup_script'),

-- Autoriser sortie anticipée
('attendance', 'allow_early_out', 'false', 'bool', 'Autoriser les sorties anticipées (true/false)', NOW(), NOW(), 'setup_script'),

-- Campus par défaut
('attendance', 'default_campus', 'KINYUMBA', 'string', 'Campus par défaut pour les pointages', NOW(), NOW(), 'setup_script'),

-- Mode multi-campus activé
('attendance', 'multi_campus_enabled', 'true', 'bool', 'Activer le mode multi-campus', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 3. CONFIGURATION HIKVISION
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- IP du terminal principal
('hikvision', 'ip', '95.216.18.174', 'string', 'Adresse IP du terminal Hikvision principal', NOW(), NOW(), 'setup_script'),

-- Utilisateur Hikvision
('hikvision', 'user', 'admin', 'string', 'Utilisateur par défaut terminaux Hikvision', NOW(), NOW(), 'setup_script'),

-- Mot de passe Hikvision
('hikvision', 'password', 'Unigom2026', 'string', 'Mot de passe par défaut terminaux Hikvision', NOW(), NOW(), 'setup_script'),

-- Timeout Hikvision
('hikvision', 'timeout', '30', 'int', 'Délai de réponse max Hikvision en secondes', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 4. CONFIGURATION SYSTÈME MULTI-CAMPUS
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Fuseau horaire (peut varier par campus)
('system', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire UNIGOM (UTC+2)', NOW(), NOW(), 'setup_script'),

-- Activer la synchronisation multi-campus
('system', 'sync_multi_campus', 'true', 'bool', 'Activer la synchronisation entre campus', NOW(), NOW(), 'setup_script'),

-- Délai de synchronisation (minutes)
('system', 'sync_delay_minutes', '5', 'int', 'Délai de synchronisation entre campus en minutes', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 5. CONFIGURATION TERMINAUX MULTI-CAMPUS
-- =====================================================

-- Terminal HIK001 - Campus KINYUMBA
INSERT IGNORE INTO production.biometric_terminals (
    id, name, location, ip, port, ehome_port, ehome_server_ip, 
    ehome_device_account, ehome_key, device_model, firmware_version, 
    serial_number, status, enabled, config, created_at, updated_at, updated_by
) VALUES (
    'HIK001', 
    'Terminal Principal - Campus KINYUMBA', 
    'Campus de KINYUMBA - Bâtiment A', 
    '95.216.18.174', 
    80, 
    7660, 
    'api-presence.rhunigom.com', 
    'Unigom', 
    'Unigom2026',  -- Clé par défaut (sera override par system_settings.isup.encryption_key)
    'DS-K1T804BEF', 
    'V2.3.4', 
    'DS-K1T804BEF2023UNIGOM001', 
    'offline', 
    1, 
    JSON_OBJECT(
        'campus', 'KINYUMBA',
        'timezone', 'Africa/Lubumbashi',
        'max_users', 5000,
        'template_format', 'ISO19794-2',
        'supports_face', 1,
        'supports_fingerprint', 1,
        'supports_card', 1,
        'encryption_source', 'system_settings.isup.encryption_key',
        'isup_port_source', 'system_settings.isup.port',
        'attendance_times_source', 'system_settings.attendance.*',
        'multi_campus_enabled', true,
        'note', 'Terminal principal - Campus de KINYUMBA'
    ), 
    NOW(), 
    NOW(), 
    'setup_script'
);

-- Terminal HIK002 - Campus Bukavu (exemple pour multi-campus)
INSERT IGNORE INTO production.biometric_terminals (
    id, name, location, ip, port, ehome_port, ehome_server_ip, 
    ehome_device_account, ehome_key, device_model, firmware_version, 
    serial_number, status, enabled, config, created_at, updated_at, updated_by
) VALUES (
    'HIK002', 
    'Terminal Secondaire - Campus Bukavu', 
    'Campus de Bukavu - Bâtiment B', 
    '192.168.1.100', 
    80, 
    7660, 
    'api-presence.rhunigom.com', 
    'Unigom', 
    'Unigom2026', 
    'DS-K1T804BEF', 
    'V2.3.4', 
    'DS-K1T804BEF2023UNIGOM002', 
    'offline', 
    0,  -- Désactivé pour l'instant
    JSON_OBJECT(
        'campus', 'BUKAVU',
        'timezone', 'Africa/Lubumbashi',
        'max_users', 3000,
        'template_format', 'ISO19794-2',
        'supports_face', 1,
        'supports_fingerprint', 1,
        'supports_card', 1,
        'encryption_source', 'system_settings.isup.encryption_key',
        'isup_port_source', 'system_settings.isup.port',
        'attendance_times_source', 'system_settings.attendance.*',
        'multi_campus_enabled', true,
        'note', 'Terminal secondaire - Campus de Bukavu (désactivé)'
    ), 
    NOW(), 
    NOW(), 
    'setup_script'
);

-- =====================================================
-- 6. CONFIGURATION EHOME (Fallback)
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Port EHome (fallback si isup.port non défini)
('e_home', 'server_ip', 'api-presence.rhunigom.com', 'string', 'IP serveur EHome (fallback)', NOW(), NOW(), 'setup_script'),

-- Compte device EHome
('e_home', 'device_account', 'Unigom', 'string', 'Compte device EHome (fallback)', NOW(), NOW(), 'setup_script'),

-- Clé EHome (fallback)
('e_home', 'key', 'Unigom2026', 'string', 'Clé EHome (fallback)', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 7. CONFIGURATION AUTHENTIFICATION
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Durée session JWT
('auth', 'jwt_expire_minutes', '1440', 'int', 'Durée session JWT en minutes', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 8. CONFIGURATION APPAREIL MULTI-CAMPUS
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- ID du campus par défaut
('configuration', 'campus_id', 'KINYUMBA', 'string', 'ID du campus par défaut', NOW(), NOW(), 'setup_script'),

-- ID appareil par défaut
('configuration', 'device_id', 'HIK001', 'string', 'ID de l''appareil par défaut', NOW(), NOW(), 'setup_script'),

-- Appareil envoie l'heure locale
('configuration', 'device_sends_local_time', 'true', 'bool', 'L''appareil envoie l''heure locale', NOW(), NOW(), 'setup_script'),

-- Nombre max de tentatives échouées
('configuration', 'max_failed_attempts', '5', 'int', 'Nombre max de tentatives échouées', NOW(), NOW(), 'setup_script'),

-- Durée de verrouillage
('configuration', 'lockout_minutes', '15', 'int', 'Durée de verrouillage en minutes', NOW(), NOW(), 'setup_script');

-- =====================================================
-- VÉRIFICATION DE LA CONFIGURATION MULTI-CAMPUS
-- =====================================================

SELECT '=== CONFIGURATION ISUP ===' AS section;
SELECT 
    category,
    key_name,
    value,
    data_type,
    description,
    '***' + LEFT(value, 2) + '***' AS masked_value
FROM production.system_settings 
WHERE category = 'isup'
ORDER BY key_name;

SELECT '=== CONFIGURATION PRÉSENCES MULTI-CAMPUS ===' AS section;
SELECT 
    category,
    key_name,
    value,
    data_type,
    description
FROM production.system_settings 
WHERE category = 'attendance'
ORDER BY key_name;

SELECT '=== CONFIGURATION TERMINAUX MULTI-CAMPUS ===' AS section;
SELECT 
    id,
    name,
    location,
    ip,
    ehome_port,
    enabled,
    JSON_EXTRACT(config, '$.campus') AS campus,
    JSON_EXTRACT(config, '$.note') AS configuration_note
FROM production.biometric_terminals 
ORDER BY campus, id;

-- =====================================================
-- INSTRUCTIONS POUR L'APPLICATION MULTI-CAMPUS
-- =====================================================

SELECT '=== INSTRUCTIONS POUR L''APPLICATION MULTI-CAMPUS ===' AS message;
SELECT '1. L''ISUP Listener lit le port depuis system_settings.isup.port' AS instruction;
SELECT '2. La clé de chiffrement vient de system_settings.isup.encryption_key' AS instruction;
SELECT '3. Les heures de pointage viennent de system_settings.attendance.*' AS instruction;
SELECT '4. Le mode multi-campus est activé via system_settings.attendance.multi_campus_enabled' AS instruction;
SELECT '5. Chaque terminal a un campus défini dans sa configuration JSON' AS instruction;
SELECT '6. Le device_id est obligatoire pour chaque pointage (enregistré dans attendances.device_id)' AS instruction;
SELECT '7. Le biometric_id utilise le champ matricule de la table employees' AS instruction;
SELECT '8. Les rejets sont journalisés avec device_id et motif précis' AS instruction;
SELECT '9. Les sorties anticipées sont contrôlées par system_settings.attendance.allow_early_out' AS instruction;
SELECT '10. Redémarrer l''application pour prendre en compte les nouveaux paramètres' AS instruction;

SELECT '=== ARCHITECTURE DATABASE-FIRST MULTI-CAMPUS TERMINÉE ===' AS message;
