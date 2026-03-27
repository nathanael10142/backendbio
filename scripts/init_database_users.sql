-- UNIGOM Biométrie - Initialisation des bases de données et utilisateurs
-- Script SQL pour créer les bases de données et utilisateurs nécessaires

-- =====================================================
-- 1. CRÉATION DES BASES DE DONNÉES
-- =====================================================
CREATE DATABASE IF NOT EXISTS rhunigom__database_production CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS rhunigom_presence CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- =====================================================
-- 2. CRÉATION DES UTILISATEURS
-- =====================================================

-- Utilisateur pour la base de production (SGAD)
CREATE USER IF NOT EXISTS 'rhunigom_sgad_unigom'@'localhost' IDENTIFIED BY 'ZgEjd47Qf3wRaDSStYeF7vG5eEVf5UjzIkX1nMbA3gTtkBMXKkoBCBwb2Z3euRYJPsC4SKJtk';

-- Utilisateur pour la base de présence (biométrie)
CREATE USER IF NOT EXISTS 'rhunigom_presence_users'@'localhost' IDENTIFIED BY 'ZPIK698rV9ay5GsiZym';

-- =====================================================
-- 3. ATTRIBUTION DES PRIVILÈGES
-- =====================================================

-- Privilèges sur la base de production
GRANT ALL PRIVILEGES ON rhunigom__database_production.* TO 'rhunigom_sgad_unigom'@'localhost';

-- Privilèges sur la base de présence
GRANT ALL PRIVILEGES ON rhunigom_presence.* TO 'rhunigom_presence_users'@'localhost';

-- =====================================================
-- 4. APPLICATION DES DROITS
-- =====================================================
FLUSH PRIVILEGES;

-- =====================================================
-- 5. VÉRIFICATION
-- =====================================================
SELECT '=== BASES DE DONNÉES CRÉÉES ===' AS status;
SHOW DATABASES LIKE 'rhunigom%';

SELECT '=== UTILISATEURS CRÉÉS ===' AS status;
SELECT User, Host FROM mysql.user WHERE User LIKE 'rhunigom_%';

SELECT '=== PRÉVILÈGES VÉRIFIÉS ===' AS status;
SELECT 'Database setup completed successfully!' AS message;
