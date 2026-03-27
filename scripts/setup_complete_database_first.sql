-- UNIGOM Biométrie - Configuration Complète Database-First
-- Script SQL pour configurer tous les paramètres dans la base de données
-- Architecture 100% Database-First sans aucune valeur hardcodée

USE rhunigom_presence;

-- Nettoyage des anciennes configurations (optionnel)
-- DELETE FROM production.system_settings WHERE category IN ('attendance', 'isup', 'hikvision');

-- =====================================================
-- 1. CONFIGURATION ISUP (Prioritaire)
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Port d'écoute ISUP
('isup', 'port', '7660', 'int', 'Port d''écoute ISUP pour terminaux biométriques', NOW(), NOW(), 'setup_script'),

-- Clé de chiffrement ISUP/EHome
('isup', 'encryption_key', 'Unigom2026', 'string', 'Clé de chiffrement ISUP/EHome pour tous les terminaux', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 2. CONFIGURATION HIKVISION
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
-- 3. CONFIGURATION GESTION PRÉSENCES
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Heure de début de travail
('attendance', 'work_start_time', '06:00', 'string', 'Heure de début de travail (format HH:MM)', NOW(), NOW(), 'setup_script'),

-- Heure limite d'entrée sans retard
('attendance', 'entry_deadline', '08:00', 'string', 'Heure limite pour entrée sans retard (format HH:MM)', NOW(), NOW(), 'setup_script'),

-- Délai de grâce pour retard
('attendance', 'grace_limit', '08:20', 'string', 'Délai de grâce pour retard (format HH:MM)', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 4. CONFIGURATION SYSTÈME
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Fuseau horaire
('system', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire UNIGOM (UTC+2)', NOW(), NOW(), 'setup_script');

-- =====================================================
-- 5. CONFIGURATION TERMINAL HIK001
-- =====================================================
INSERT IGNORE INTO production.biometric_terminals (
    id, name, location, ip, port, ehome_port, ehome_server_ip, 
    ehome_device_account, ehome_key, device_model, firmware_version, 
    serial_number, status, enabled, config, created_at, updated_at, updated_by
) VALUES (
    'HIK001', 
    'Terminal Principal UNIGOM', 
    'Campus de KINYUMBA', 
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
        'timezone', 'Africa/Lubumbashi',
        'max_users', 5000,
        'template_format', 'ISO19794-2',
        'supports_face', 1,
        'supports_fingerprint', 1,
        'supports_card', 1,
        'encryption_source', 'system_settings.isup.encryption_key',
        'isup_port_source', 'system_settings.isup.port',
        'attendance_times_source', 'system_settings.attendance.*',
        'note', 'Terminal configuré en mode Database-First'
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
-- 8. CONFIGURATION APPAREIL
-- =====================================================
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- ID du campus
('configuration', 'campus_id', 'KINYUMBA', 'string', 'ID du campus', NOW(), NOW(), 'setup_script'),

-- ID appareil par défaut
('configuration', 'device_id', 'HIK001', 'string', 'ID de l''appareil par défaut', NOW(), NOW(), 'setup_script'),

-- Appareil envoie l'heure locale
('configuration', 'device_sends_local_time', 'true', 'bool', 'L''appareil envoie l''heure locale', NOW(), NOW(), 'setup_script'),

-- Nombre max de tentatives échouées
('configuration', 'max_failed_attempts', '5', 'int', 'Nombre max de tentatives échouées', NOW(), NOW(), 'setup_script'),

-- Durée de verrouillage
('configuration', 'lockout_minutes', '15', 'int', 'Durée de verrouillage en minutes', NOW(), NOW(), 'setup_script');

-- =====================================================
-- VÉRIFICATION DE LA CONFIGURATION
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

SELECT '=== CONFIGURATION HIKVISION ===' AS section;
SELECT 
    category,
    key_name,
    value,
    data_type,
    description,
    '***' + LEFT(value, 2) + '***' AS masked_value
FROM production.system_settings 
WHERE category = 'hikvision'
ORDER BY key_name;

SELECT '=== CONFIGURATION PRÉSENCES ===' AS section;
SELECT 
    category,
    key_name,
    value,
    data_type,
    description
FROM production.system_settings 
WHERE category = 'attendance'
ORDER BY key_name;

SELECT '=== CONFIGURATION TERMINAUX ===' AS section;
SELECT 
    id,
    name,
    location,
    ip,
    ehome_port,
    enabled,
    JSON_EXTRACT(config, '$.note') AS configuration_note
FROM production.biometric_terminals 
ORDER BY id;

-- =====================================================
-- INSTRUCTIONS POUR L'APPLICATION
-- =====================================================

SELECT '=== INSTRUCTIONS POUR L''APPLICATION ===' AS message;
SELECT '1. L''ISUP Listener lira maintenant le port depuis system_settings.isup.port' AS instruction;
SELECT '2. La clé de chiffrement viendra de system_settings.isup.encryption_key' AS instruction;
SELECT '3. Les heures de pointage viennent de system_settings.attendance.*' AS instruction;
SELECT '4. Plus aucune valeur hardcodée dans le code' AS instruction;
SELECT '5. Le device_id est dynamique depuis biometric_terminals' AS instruction;
SELECT '6. Le biometric_id utilise le champ matricule de la table agents' AS instruction;
SELECT '7. Redémarrer l''application pour prendre en compte les nouveaux paramètres' AS instruction;

SELECT '=== ARCHITECTURE DATABASE-FIRST TERMINÉE ===' AS message;
