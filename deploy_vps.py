#!/usr/bin/env python3
"""
UNIGOM Biométrie - Déploiement VPS ULTRA-SIMPLE
Système de classe mondiale - Déploiement automatique sans Docker
"""

import os
import sys
import subprocess
import sqlite3
from pathlib import Path

class VPSDeployer:
    """Déployeur VPS ultra-professionnel"""
    
    def __init__(self, deploy_path="/var/www/unigom-biometric"):
        self.deploy_path = Path(deploy_path)
        self.app_name = "UNIGOM Biométrie ULTRA-PRO"
        
    def check_system_requirements(self):
        """Vérification des requis système"""
        print("🔍 Vérification des requis système...")
        
        # Python version
        python_version = sys.version_info
        if python_version.major < 3 or python_version.minor < 8:
            print("❌ Python 3.8+ requis")
            return False
        
        print(f"✅ Python {python_version.major}.{python_version.minor} OK")
        
        # Modules requis
        required_modules = ['fastapi', 'uvicorn', 'sqlalchemy', 'pydantic']
        missing_modules = []
        
        for module in required_modules:
            try:
                __import__(module)
                print(f"✅ {module} installé")
            except ImportError:
                missing_modules.append(module)
                print(f"❌ {module} manquant")
        
        if missing_modules:
            print(f"📦 Installation modules manquants: {missing_modules}")
            self.install_requirements(missing_modules)
        
        return len(missing_modules) == 0
    
    def install_requirements(self, modules):
        """Installation automatique des dépendances"""
        print("📦 Installation des dépendances...")
        
        requirements = [
            "fastapi==0.104.1",
            "uvicorn[standard]==0.24.0",
            "sqlalchemy==2.0.23",
            "pydantic==2.5.0",
            "python-multipart==0.0.6",
            "python-jose[cryptography]==3.3.0",
            "passlib[bcrypt]==1.7.4",
            "python-dotenv==1.0.0",
            "aiofiles==23.2.1"
        ]
        
        for req in requirements:
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", req], check=True)
                print(f"✅ {req} installé")
            except subprocess.CalledProcessError:
                print(f"❌ Erreur installation {req}")
    
    def create_directories(self):
        """Création structure répertoires"""
        print("📁 Création structure répertoires...")
        
        directories = [
            self.deploy_path,
            self.deploy_path / "app",
            self.deploy_path / "app" / "api",
            self.deploy_path / "app" / "models",
            self.deploy_path / "app" / "services",
            self.deploy_path / "app" / "core",
            self.deploy_path / "static",
            self.deploy_path / "logs",
            self.deploy_path / "data"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"✅ {directory}")
    
    def copy_application_files(self):
        """Copie des fichiers application"""
        print("📋 Copie fichiers application...")
        
        # Fichiers à copier (liste simplifiée)
        files_to_copy = [
            "app/main.py",
            "app/database.py",
            "app/core/config.py",
            "app/api/auth.py",
            "app/api/routes/absences_ultra.py",
            "app/services/absence_service_final.py",
            "app/services/biometric_service.py",
            "app/services/isup_listener.py",
            "app/models/production.py",
            "app/models/presence.py",
            ".env.production"
        ]
        
        for file_path in files_to_copy:
            source = Path(file_path)
            if source.exists():
                dest = self.deploy_path / file_path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(source.read_text())
                print(f"✅ {file_path}")
    
    def create_database(self):
        """Création base de données SQLite"""
        print("🗄️ Création base de données...")
        
        db_path = self.deploy_path / "data" / "unigom_biometric.db"
        
        try:
            conn = sqlite3.connect(str(db_path))
            conn.close()
            print(f"✅ Base de données créée: {db_path}")
            
            # Créer tables via SQLAlchemy
            self.create_tables()
            
        except Exception as e:
            print(f"❌ Erreur création BDD: {e}")
    
    def create_tables(self):
        """Création tables via SQLAlchemy"""
        print("📊 Création tables...")
        
        try:
            # Importer les modèles
            sys.path.insert(0, str(self.deploy_path))
            from app.database import engine_production
            from app.models.production import BaseProduction
            from app.models.presence import BasePresence
            
            # Créer les tables
            BaseProduction.metadata.create_all(engine_production)
            BasePresence.metadata.create_all(engine_production)
            
            print("✅ Tables créées avec succès")
            
        except Exception as e:
            print(f"❌ Erreur création tables: {e}")
    
    def create_config_files(self):
        """Création fichiers configuration"""
        print("⚙️ Création fichiers configuration...")
        
        # .env pour VPS
        env_content = f"""
# UNIGOM Biométrie - Configuration VPS Production
APP_NAME=UNIGOM Biométrie ULTRA-PRO
DEBUG=False
ENVIRONMENT=production
SECRET_KEY=unigom-biometric-ultra-pro-secret-key-{os.urandom(16).hex()}
TIMEZONE=Africa/Lubumbashi
HIKVISION_IP=192.168.1.65
HIKVISION_PORT=7660
CORS_ORIGINS=["*"]
DATABASE_URL=sqlite:///{self.deploy_path}/data/unigom_biometric.db
"""
        
        env_file = self.deploy_path / ".env"
        env_file.write_text(env_content)
        print(f"✅ .env créé: {env_file}")
        
        # requirements.txt
        requirements_content = """
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.0
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-dotenv==1.0.0
aiofiles==23.2.1
"""
        
        req_file = self.deploy_path / "requirements.txt"
        req_file.write_text(requirements_content)
        print(f"✅ requirements.txt créé: {req_file}")
    
    def create_systemd_service(self):
        """Création service systemd"""
        print("🔧 Création service systemd...")
        
        service_content = f"""[Unit]
Description=UNIGOM Biométrie ULTRA-PRO
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory={self.deploy_path}
Environment=PATH={self.deploy_path}/venv/bin
ExecStart={self.deploy_path}/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""
        
        service_file = Path("/etc/systemd/system/unigom-biometric.service")
        
        try:
            with open(service_file, 'w') as f:
                f.write(service_content)
            print(f"✅ Service systemd créé: {service_file}")
            
            # Recharger systemd
            subprocess.run(["systemctl", "daemon-reload"], check=True)
            print("✅ Systemd rechargé")
            
        except PermissionError:
            print("⚠️ Droits admin requis pour créer le service")
            print(f"📝 Contenu service à créer manuellement dans {service_file}:")
            print(service_content)
    
    def create_nginx_config(self):
        """Création configuration Nginx"""
        print("🌐 Création configuration Nginx...")
        
        nginx_content = f"""
server {{
    listen 80;
    server_name votre-domaine.com;
    
    location / {{
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
    
    location /api/v1 {{
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
}}
"""
        
        nginx_file = Path("/etc/nginx/sites-available/unigom-biometric")
        
        try:
            with open(nginx_file, 'w') as f:
                f.write(nginx_content)
            print(f"✅ Config Nginx créée: {nginx_file}")
            
            # Activer le site
            subprocess.run(["ln", "-sf", str(nginx_file), "/etc/nginx/sites-enabled/"], check=True)
            subprocess.run(["nginx", "-t"], check=True)
            print("✅ Site Nginx activé")
            
        except PermissionError:
            print("⚠️ Droits admin requis pour Nginx")
            print(f"📝 Contenu Nginx à créer manuellement dans {nginx_file}:")
            print(nginx_content)
    
    def setup_ssl(self):
        """Configuration SSL avec Let's Encrypt"""
        print("🔒 Configuration SSL...")
        
        commands = [
            ["certbot", "--nginx", "-d", "votre-domaine.com", "--non-interactive", "--agree-tos", "--email", "admin@votre-domaine.com"],
            ["systemctl", "reload", "nginx"]
        ]
        
        for cmd in commands:
            try:
                subprocess.run(cmd, check=True)
                print(f"✅ {' '.join(cmd)}")
            except (subprocess.CalledProcessError, FileNotFoundError):
                print(f"⚠️ Commande manuelle requise: {' '.join(cmd)}")
    
    def deploy(self):
        """Déploiement complet VPS"""
        print(f"🚀 Déploiement {self.app_name} sur VPS...")
        print("=" * 60)
        
        steps = [
            self.check_system_requirements,
            self.create_directories,
            self.copy_application_files,
            self.create_config_files,
            self.create_database,
            self.create_systemd_service,
            self.create_nginx_config
        ]
        
        for step in steps:
            try:
                step()
            except Exception as e:
                print(f"❌ Erreur étape: {e}")
                return False
        
        print("\n" + "=" * 60)
        print("🎉 DÉPLOIEMENT TERMINÉ AVEC SUCCÈS!")
        print("=" * 60)
        
        print("\n📋 ÉTAPES FINALES:")
        print("1. Démarrer le service:")
        print("   sudo systemctl start unigom-biometric")
        print("   sudo systemctl enable unigom-biometric")
        print("\n2. Configurer domaine:")
        print("   Modifier 'votre-domaine.com' dans la config Nginx")
        print("\n3. SSL (optionnel):")
        print("   sudo certbot --nginx -d votre-domaine.com")
        print("\n4. Vérifier:")
        print("   curl http://localhost:8000/health")
        print("   curl http://votre-domaine.com/api/v1/health")
        
        return True

def main():
    """Point d'entrée principal"""
    deployer = VPSDeployer()
    
    if len(sys.argv) > 1:
        deploy_path = sys.argv[1]
        deployer = VPSDeployer(deploy_path)
    
    success = deployer.deploy()
    
    if success:
        print("\n✅ SYSTÈME PRÊT POUR L'EMPLOI!")
        print("🌍 UNIGOM Biométrie ULTRA-PRO déployé avec succès!")
    else:
        print("\n❌ Erreur durant le déploiement")
        sys.exit(1)

if __name__ == "__main__":
    main()
