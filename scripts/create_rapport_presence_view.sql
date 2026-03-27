-- UNIGOM Biométrie - Vue de Rapport de Présence Enrichie
-- Crée une vue qui combine les données de présence avec les informations employés

USE rhunigom_presence;

-- Supprimer la vue si elle existe déjà
DROP VIEW IF EXISTS v_rapport_presence_du_jour;

-- Créer la vue enrichie avec les informations employés
CREATE VIEW v_rapport_presence_du_jour AS
SELECT 
    -- Colonnes de présence
    a.id AS attendance_id,
    a.agent_uuid,
    a.date AS attendance_date,
    a.time_in,
    a.time_out,
    a.status,
    a.timezone,
    a.device_id,
    a.timestamp_configured,
    a.created_at AS attendance_created_at,
    a.updated_at AS attendance_updated_at,
    
    -- Colonnes enrichies depuis la table employees
    e.name AS employee_name,
    e.department AS employee_department,
    e.email AS employee_email,
    e.phone AS employee_phone,
    e.biometric_id AS employee_biometric_id,
    e.is_active AS employee_is_active,
    
    -- Informations calculées
    CASE 
        WHEN a.time_in IS NOT NULL AND a.time_out IS NOT NULL THEN 
            TIMEDIFF(a.time_out, a.time_in)
        WHEN a.time_in IS NOT NULL THEN 
            NULL
        ELSE 
            NULL
    END AS work_duration,
    
    CASE 
        WHEN a.status = 'present' THEN 'Présent'
        WHEN a.status = 'late' THEN 'Retard'
        WHEN a.status = 'absent' THEN 'Absent'
        ELSE a.status
    END AS status_label,
    
    -- Campus information (si disponible)
    CASE 
        WHEN a.device_id LIKE 'HIK%' THEN 'KINYUMBA'
        WHEN a.device_id LIKE 'BUK%' THEN 'Bukavu'
        ELSE 'Non spécifié'
    END AS campus,
    
    -- Type de pointage
    CASE 
        WHEN a.time_in IS NOT NULL AND a.time_out IS NULL THEN 'Check-in uniquement'
        WHEN a.time_in IS NOT NULL AND a.time_out IS NOT NULL THEN 'Check-in et Check-out'
        WHEN a.time_in IS NULL AND a.time_out IS NOT NULL THEN 'Check-out uniquement'
        ELSE 'Aucun pointage'
    END AS attendance_type

FROM 
    production.attendances a
LEFT JOIN 
    rhunigom__database_production.employees e ON a.agent_uuid = e.id
WHERE 
    a.date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)  -- Derniers 30 jours par défaut
    AND (e.is_active = 1 OR e.is_active IS NULL)  -- Seulement les employés actifs
ORDER BY 
    a.date DESC, 
    e.name ASC, 
    a.time_in ASC;

-- Vue pour les statistiques journalières
CREATE VIEW IF NOT EXISTS v_statistiques_presence_journaliere AS
SELECT 
    a.date,
    COUNT(*) AS total_employes,
    SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) AS presents,
    SUM(CASE WHEN a.status = 'late' THEN 1 ELSE 0 END) AS retards,
    SUM(CASE WHEN a.status = 'absent' THEN 1 ELSE 0 END) AS absents,
    SUM(CASE WHEN a.time_in IS NOT NULL THEN 1 ELSE 0 END) AS total_pointages_in,
    SUM(CASE WHEN a.time_out IS NOT NULL THEN 1 ELSE 0 END) AS total_pointages_out,
    ROUND(
        (SUM(CASE WHEN a.status IN ('present', 'late') THEN 1 ELSE 0 END) / COUNT(*)) * 100, 
        2
    ) AS taux_presence,
    
    -- Statistiques par département
    e.department,
    COUNT(DISTINCT a.agent_uuid) AS nb_employes_uniques
    
FROM 
    production.attendances a
LEFT JOIN 
    rhunigom__database_production.employees e ON a.agent_uuid = e.id
WHERE 
    a.date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
    AND (e.is_active = 1 OR e.is_active IS NULL)
GROUP BY 
    a.date, 
    e.department
ORDER BY 
    a.date DESC, 
    e.department;

-- Vue pour les absences du jour
CREATE VIEW IF NOT EXISTS v_absences_du_jour AS
SELECT 
    a.agent_uuid,
    e.name AS employee_name,
    e.department AS employee_department,
    e.email AS employee_email,
    e.biometric_id AS employee_biometric_id,
    a.date AS absence_date,
    a.status AS absence_status,
    a.device_id,
    CASE 
        WHEN a.device_id LIKE 'HIK%' THEN 'KINYUMBA'
        WHEN a.device_id LIKE 'BUK%' THEN 'Bukavu'
        ELSE 'Non spécifié'
    END AS campus,
    a.created_at AS absence_created_at
    
FROM 
    production.attendances a
LEFT JOIN 
    rhunigom__database_production.employees e ON a.agent_uuid = e.id
WHERE 
    a.date = CURDATE()  -- Absences du jour uniquement
    AND a.status = 'absent'
    AND (e.is_active = 1 OR e.is_active IS NULL)
ORDER BY 
    e.department, 
    e.name;

-- Vue pour les retards du jour
CREATE VIEW IF NOT EXISTS v_retards_du_jour AS
SELECT 
    a.agent_uuid,
    e.name AS employee_name,
    e.department AS employee_department,
    e.email AS employee_email,
    e.biometric_id AS employee_biometric_id,
    a.date AS retard_date,
    a.time_in AS heure_arrivee,
    a.device_id,
    CASE 
        WHEN a.device_id LIKE 'HIK%' THEN 'KINYUMBA'
        WHEN a.device_id LIKE 'BUK%' THEN 'Bukavu'
        ELSE 'Non spécifié'
    END AS campus,
    -- Calcul du retard en minutes
    CASE 
        WHEN a.time_in > '08:00:00' THEN 
            TIME_TO_SEC(TIMEDIFF(a.time_in, '08:00:00')) / 60
        ELSE 
            0
    END AS retard_minutes,
    a.created_at AS retard_created_at
    
FROM 
    production.attendances a
LEFT JOIN 
    rhunigom__database_production.employees e ON a.agent_uuid = e.id
WHERE 
    a.date = CURDATE()  -- Retards du jour uniquement
    AND a.status = 'late'
    AND (e.is_active = 1 OR e.is_active IS NULL)
ORDER BY 
    retard_minutes DESC, 
    e.department, 
    e.name;

-- Vue pour les employés sans pointage du jour
CREATE VIEW IF NOT EXISTS v_employes_sans_pointage_du_jour AS
SELECT 
    e.id AS agent_uuid,
    e.name AS employee_name,
    e.department AS employee_department,
    e.email AS employee_email,
    e.biometric_id AS employee_biometric_id,
    e.phone AS employee_phone,
    CURDATE() AS date_reference,
    CASE 
        WHEN a.agent_uuid IS NULL THEN 'Aucun pointage'
        WHEN a.time_in IS NOT NULL AND a.time_out IS NULL THEN 'Check-in uniquement'
        WHEN a.time_in IS NOT NULL AND a.time_out IS NOT NULL THEN 'Pointage complet'
        ELSE 'Inconnu'
    END AS status_pointage,
    a.status AS attendance_status,
    a.time_in,
    a.time_out,
    a.device_id
    
FROM 
    rhunigom__database_production.employees e
LEFT JOIN 
    production.attendances a ON e.id = a.agent_uuid AND a.date = CURDATE()
WHERE 
    e.is_active = 1  -- Seulement les employés actifs
    AND (a.agent_uuid IS NULL OR a.status = 'absent')  -- Sans pointage ou absent
ORDER BY 
    e.department, 
    e.name;

-- Afficher les vues créées
SELECT '=== VUES CRÉÉES AVEC SUCCÈS ===' AS message;
SHOW FULL TABLES WHERE Table_type LIKE 'VIEW';

-- Exemple de requête sur la vue principale
SELECT '=== EXEMPLE D''UTILISATION DE LA VUE PRINCIPALE ===' AS message;
SELECT 
    employee_name,
    employee_department,
    attendance_date,
    time_in,
    time_out,
    status_label,
    campus,
    work_duration
FROM 
    v_rapport_presence_du_jour 
WHERE 
    attendance_date = CURDATE()
LIMIT 10;

-- Instructions pour l'utilisation
SELECT '=== INSTRUCTIONS POUR LES VUES ===' AS instructions;
SELECT '1. v_rapport_presence_du_jour - Vue principale avec toutes les informations' AS instruction1;
SELECT '2. v_statistiques_presence_journalière - Statistiques par jour et département' AS instruction2;
SELECT '3. v_absences_du_jour - Absences du jour avec détails employés' AS instruction3;
SELECT '4. v_retards_du_jour - Retards du jour avec calcul des minutes' AS instruction4;
SELECT '5. v_employes_sans_pointage_du_jour - Employés sans pointage aujourd''hui' AS instruction5;
SELECT 'Les vues utilisent les colonnes name et department de la table employees' AS instruction6;
SELECT 'Préfixe de base rhunigom__database_production utilisé pour la table employees' AS instruction7;
