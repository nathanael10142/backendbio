-- Configuration des timeouts de connexion pour terminaux biométriques
-- Ce script ajoute les paramètres configurables pour remplacer les valeurs codées en dur

-- Insérer les paramètres de timeout dans system_settings
INSERT INTO system_settings (category, key, value, description, data_type, created_at, updated_at) VALUES
('system', 'connection_timeout', '5.0', 'Timeout pour les connexions TCP en secondes', 'float', NOW(), NOW()),
('system', 'ehome_timeout', '5.0', 'Timeout pour les connexions EHOME en secondes', 'float', NOW(), NOW()),
('system', 'max_retry_attempts', '3', 'Nombre maximum de tentatives de connexion', 'integer', NOW(), NOW()),
('system', 'connection_retry_delay', '1.0', 'Délai entre les tentatives de connexion en secondes', 'float', NOW(), NOW())
ON DUPLICATE KEY UPDATE 
    value = VALUES(value),
    description = VALUES(description),
    data_type = VALUES(data_type),
    updated_at = NOW();

-- Afficher les paramètres configurés
SELECT 
    category,
    key,
    value,
    description,
    data_type,
    created_at,
    updated_at
FROM system_settings 
WHERE category = 'system' 
AND key IN ('connection_timeout', 'ehome_timeout', 'max_retry_attempts', 'connection_retry_delay')
ORDER BY key;

-- Message de confirmation
SELECT 'Configuration des timeouts de connexion terminée avec succès!' as message;
