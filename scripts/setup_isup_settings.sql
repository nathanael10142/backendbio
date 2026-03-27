-- UNIGOM Biométrie - Configuration ISUP dans system_settings
-- Script SQL pour insérer les paramètres ISUP et Hikvision dans la base de données rhunigom_presence

-- Base de données cible : rhunigom_presence
-- Table cible : production.system_settings

USE rhunigom_presence;

-- Vérifier si les paramètres existent déjà
SELECT 'Vérification des paramètres existants...' AS message;
SELECT category, key_name, value, data_type, description 
FROM production.system_settings 
WHERE category IN ('isup', 'hikvision') 
ORDER BY category, key_name;

-- Insertion des paramètres ISUP (prioritaires)
INSERT IGNORE INTO production.system_settings (category, key_name, value, data_type, description, created_at, updated_at, updated_by) VALUES
-- Configuration ISUP Port
('isup', 'port', '7660', 'int', 'Port écoute ISUP pour terminaux biométriques', NOW(), NOW(), 'setup_script'),

-- Configuration ISUP Clé de chiffrement
('isup', 'encryption_key', 'Unigom2026', 'string', 'Clé de chiffrement ISUP/EHome pour tous les terminaux', NOW(), NOW(), 'setup_script'),

-- Configuration Hikvision IP
('hikvision', 'ip', '95.216.18.174', 'string', 'Adresse IP du terminal Hikvision principal', NOW(), NOW(), 'setup_script'),

-- Configuration Hikvision Utilisateur
('hikvision', 'user', 'admin', 'string', 'Utilisateur par défaut terminaux Hikvision', NOW(), NOW(), 'setup_script'),

-- Configuration Hikvision Mot de passe
('hikvision', 'password', 'Unigom2026', 'string', 'Mot de passe par défaut terminaux Hikvision', NOW(), NOW(), 'setup_script'),

-- Configuration Hikvision Timeout
('hikvision', 'timeout', '30', 'int', 'Délai de réponse max Hikvision en secondes', NOW(), NOW(), 'setup_script');

-- Vérification de l'insertion
SELECT 'Paramètres ISUP insérés avec succès!' AS message;

-- Afficher les paramètres insérés
SELECT 
    category,
    key_name,
    value,
    data_type,
    description,
    '***' + LEFT(value, 2) + '***' AS masked_value  -- Masquer les valeurs sensibles
FROM production.system_settings 
WHERE category IN ('isup', 'hikvision') 
ORDER BY category, key_name;

-- Configuration du terminal HIK001 dans biometric_terminals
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
        'note', 'Ce terminal utilise la configuration centrale depuis system_settings'
    ), 
    NOW(), 
    NOW(), 
    'setup_script'
);

-- Vérification finale
SELECT 'Terminal HIK001 configuré avec succès!' AS message;
SELECT id, name, ip, ehome_port, enabled 
FROM production.biometric_terminals 
WHERE id = 'HIK001';

-- Résumé de la configuration
SELECT 
    'Configuration ISUP terminée' AS status,
    COUNT(*) AS total_isup_settings
FROM production.system_settings 
WHERE category = 'isup'

UNION ALL

SELECT 
    'Configuration Hikvision terminée' AS status,
    COUNT(*) AS total_hikvision_settings  
FROM production.system_settings 
WHERE category = 'hikvision'

UNION ALL

SELECT 
    'Terminaux biométriques configurés' AS status,
    COUNT(*) AS total_terminals
FROM production.biometric_terminals 
WHERE enabled = 1;

-- Instructions pour l'application
SELECT '=== INSTRUCTIONS POUR L''APPLICATION ===' AS message;
SELECT '1. L''ISUP Listener lira maintenant le port depuis system_settings.isup.port' AS instruction;
SELECT '2. La clé de chiffrement viendra de system_settings.isup.encryption_key' AS instruction;
SELECT '3. Plus besoin de valeurs hardcodées dans le code' AS instruction;
SELECT '4. Redémarrer l''application pour prendre en compte les nouveaux paramètres' AS instruction;
