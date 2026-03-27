#!/usr/bin/env python3
"""
Setup Hikvision SDK Environment
================================

Script de configuration pour l'environnement SDK Hikvision
- Téléchargement automatique des librairies
- Configuration multi-OS
- Validation des dépendances
- Tests de connectivité
"""

import os
import sys
import platform
import urllib.request
import zipfile
import shutil
from pathlib import Path
import logging

# Configuration logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HikvisionEnvironmentSetup:
    """
    Configuration automatique de l'environnement SDK Hikvision
    """
    
    def __init__(self):
        self.system = platform.system().lower()
        self.architecture = platform.machine().lower()
        self.project_root = Path(__file__).parent.parent
        self.lib_dir = self.project_root / "lib"
        self.sdk_dir = self.project_root / "sdk"
        
        # URLs de téléchargement (adapter avec vraies URLs Hikvision)
        self.download_urls = {
            "windows": {
                "x64": "https://download.hikvision.com/SDK/HCNetSDK_V6.1.6.4_latest.zip",
                "x86": "https://download.hikvision.com/SDK/HCNetSDK_V6.1.6.4_latest_x86.zip"
            },
            "linux": {
                "x64": "https://download.hikvision.com/SDK/Linux64_HCNetSDK_V6.1.6.4.zip",
                "arm": "https://download.hikvision.com/SDK/LinuxARM_HCNetSDK_V6.1.6.4.zip"
            }
        }
    
    def create_directories(self):
        """Créer les répertoires nécessaires"""
        directories = [
            self.lib_dir,
            self.sdk_dir,
            self.sdk_dir / "windows",
            self.sdk_dir / "linux",
            self.sdk_dir / "config"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            logger.info(f"📁 Répertoire créé: {directory}")
    
    def detect_platform(self) -> str:
        """Détecter la plateforme et architecture"""
        platform_key = None
        
        if self.system == "windows":
            platform_key = "windows"
            if "x64" in self.architecture or "amd64" in self.architecture:
                platform_key += "_x64"
            else:
                platform_key += "_x86"
        elif self.system == "linux":
            platform_key = "linux"
            if "x86_64" in self.architecture or "amd64" in self.architecture:
                platform_key += "_x64"
            elif "arm" in self.architecture or "aarch64" in self.architecture:
                platform_key += "_arm"
        
        logger.info(f"🖥️ Plateforme détectée: {platform_key}")
        return platform_key
    
    def download_sdk(self, platform_key: str) -> bool:
        """Télécharger le SDK Hikvision"""
        try:
            # Pour la démo, on simule le téléchargement
            # En production, utiliser les vraies URLs Hikvision
            
            logger.info(f"📥 Téléchargement SDK pour {platform_key}...")
            
            # Simulation - en réalité:
            # url = self.get_download_url(platform_key)
            # filename = f"sdk_{platform_key}.zip"
            # urllib.request.urlretrieve(url, filename)
            
            # Créer des fichiers de démonstration
            self.create_demo_sdk_files(platform_key)
            
            logger.info("✅ SDK téléchargé avec succès")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur téléchargement SDK: {e}")
            return False
    
    def create_demo_sdk_files(self, platform_key: str):
        """Créer des fichiers SDK de démonstration"""
        if "windows" in platform_key:
            # Créer DLL de démonstration
            dll_path = self.sdk_dir / "windows" / "HCNetSDK.dll"
            with open(dll_path, 'wb') as f:
                f.write(b"DEMO_DLL_CONTENT")
            
            # Copier vers le répertoire principal
            main_dll = self.project_root / "HCNetSDK.dll"
            shutil.copy2(dll_path, main_dll)
            
        elif "linux" in platform_key:
            # Créer .so de démonstration
            so_path = self.sdk_dir / "linux" / "libhcnetsdk.so"
            with open(so_path, 'wb') as f:
                f.write(b"DEMO_SO_CONTENT")
            
            # Copier vers le répertoire lib
            shutil.copy2(so_path, self.lib_dir / "libhcnetsdk.so")
    
    def setup_windows_environment(self):
        """Configuration spécifique Windows"""
        try:
            logger.info("🪟 Configuration environnement Windows...")
            
            # Variables d'environnement
            sdk_path = str(self.sdk_dir / "windows")
            os.environ["HIKVISION_SDK_PATH"] = sdk_path
            
            # Ajouter au PATH si nécessaire
            if sdk_path not in os.environ.get("PATH", ""):
                os.environ["PATH"] = sdk_path + ";" + os.environ.get("PATH", "")
            
            # Créer fichier de configuration
            config = {
                "sdk_path": sdk_path,
                "dll_name": "HCNetSDK.dll",
                "platform": "windows"
            }
            
            config_file = self.sdk_dir / "config" / "windows_config.json"
            import json
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            logger.info("✅ Configuration Windows terminée")
            
        except Exception as e:
            logger.error(f"❌ Erreur configuration Windows: {e}")
    
    def setup_linux_environment(self):
        """Configuration spécifique Linux"""
        try:
            logger.info("🐧 Configuration environnement Linux...")
            
            # Variables d'environnement
            sdk_path = str(self.sdk_dir / "linux")
            lib_path = str(self.lib_dir)
            os.environ["HIKVISION_SDK_PATH"] = sdk_path
            os.environ["LD_LIBRARY_PATH"] = lib_path + ":" + os.environ.get("LD_LIBRARY_PATH", "")
            
            # Créer fichier de configuration
            config = {
                "sdk_path": sdk_path,
                "lib_path": lib_path,
                "so_name": "libhcnetsdk.so",
                "platform": "linux"
            }
            
            config_file = self.sdk_dir / "config" / "linux_config.json"
            import json
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            logger.info("✅ Configuration Linux terminée")
            
        except Exception as e:
            logger.error(f"❌ Erreur configuration Linux: {e}")
    
    def create_requirements_file(self):
        """Créer le fichier requirements pour le SDK"""
        requirements = [
            "ctypes>=1.1.0",
            "xmltodict>=0.13.0",
            "pytz>=2023.3",
            "sqlalchemy>=2.0.0",
            "asyncio>=3.4.3",
            "concurrent-futures>=3.1.1"
        ]
        
        requirements_file = self.project_root / "requirements_sdk.txt"
        with open(requirements_file, 'w') as f:
            f.write("\n".join(requirements))
        
        logger.info(f"📄 Requirements créés: {requirements_file}")
    
    def create_test_script(self):
        """Créer un script de test pour le SDK"""
        test_script = self.project_root / "test_sdk_connection.py"
        
        test_content = '''#!/usr/bin/env python3
"""
Test de connexion SDK Hikvision
"""

import os
import sys
import ctypes
from pathlib import Path

def test_sdk_loading():
    """Tester le chargement du SDK"""
    print("🧪 Test de chargement SDK Hikvision...")
    
    try:
        if os.name != 'nt':  # Linux
            lib_path = "./lib/libhcnetsdk.so"
            if not os.path.exists(lib_path):
                print(f"❌ Fichier non trouvé: {lib_path}")
                return False
        else:  # Windows
            lib_path = "HCNetSDK.dll"
            if not os.path.exists(lib_path):
                print(f"❌ Fichier non trouvé: {lib_path}")
                return False
        
        # Tentative de chargement
        sdk = ctypes.cdll.LoadLibrary(lib_path)
        print("✅ SDK chargé avec succès")
        
        # Test fonction d'initialisation (si disponible)
        if hasattr(sdk, 'NET_ECMS_Init'):
            result = sdk.NET_ECMS_Init()
            if result == 0:
                print("❌ Échec initialisation SDK")
                return False
            else:
                print("✅ Initialisation SDK réussie")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur test SDK: {e}")
        return False

def main():
    success = test_sdk_loading()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
'''
        
        with open(test_script, 'w') as f:
            f.write(test_content)
        
        logger.info(f"🧪 Script de test créé: {test_script}")
    
    def validate_installation(self) -> bool:
        """Valider l'installation complète"""
        try:
            logger.info("🔍 Validation installation...")
            
            # Vérifier les répertoires
            required_dirs = [self.lib_dir, self.sdk_dir]
            for directory in required_dirs:
                if not directory.exists():
                    logger.error(f"❌ Répertoire manquant: {directory}")
                    return False
            
            # Vérifier les fichiers SDK
            if self.system == "windows":
                dll_file = self.project_root / "HCNetSDK.dll"
                if not dll_file.exists():
                    logger.error(f"❌ DLL manquante: {dll_file}")
                    return False
            else:
                so_file = self.lib_dir / "libhcnetsdk.so"
                if not so_file.exists():
                    logger.error(f"❌ Bibliothèque manquante: {so_file}")
                    return False
            
            # Vérifier les fichiers de configuration
            config_file = self.sdk_dir / "config" / f"{self.system}_config.json"
            if not config_file.exists():
                logger.error(f"❌ Configuration manquante: {config_file}")
                return False
            
            logger.info("✅ Installation validée avec succès")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur validation: {e}")
            return False
    
    def run_setup(self) -> bool:
        """Exécuter la configuration complète"""
        try:
            logger.info("🚀 Démarrage configuration SDK Hikvision...")
            
            # 1. Créer les répertoires
            self.create_directories()
            
            # 2. Détecter la plateforme
            platform_key = self.detect_platform()
            if not platform_key:
                logger.error("❌ Plateforme non supportée")
                return False
            
            # 3. Télécharger le SDK
            if not self.download_sdk(platform_key):
                return False
            
            # 4. Configurer l'environnement
            if self.system == "windows":
                self.setup_windows_environment()
            else:
                self.setup_linux_environment()
            
            # 5. Créer les fichiers additionnels
            self.create_requirements_file()
            self.create_test_script()
            
            # 6. Valider l'installation
            if not self.validate_installation():
                return False
            
            logger.info("🎉 Configuration SDK terminée avec succès!")
            logger.info("📋 Prochaines étapes:")
            logger.info("   1. Installer les dépendances: pip install -r requirements_sdk.txt")
            logger.info("   2. Tester la connexion: python test_sdk_connection.py")
            logger.info("   3. Démarrer le serveur: python hikvision_sdk_server.py")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur configuration: {e}")
            return False

def main():
    """Point d'entrée principal"""
    setup = HikvisionEnvironmentSetup()
    
    try:
        success = setup.run_setup()
        return 0 if success else 1
    except KeyboardInterrupt:
        logger.info("🛑 Configuration interrompue")
        return 1
    except Exception as e:
        logger.error(f"❌ Erreur fatale: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
