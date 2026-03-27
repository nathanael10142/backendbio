#!/usr/bin/env python3
"""
Test Complet des Endpoints UNIGOM Biométrie
==========================================

Script de test complet pour valider tous les endpoints de l'API
"""

import os
import sys
import json
import asyncio
import logging
from datetime import datetime, date, timedelta
from typing import Dict, Any

# Ajouter le chemin backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EndpointTester:
    """Testeur complet des endpoints API"""
    
    def __init__(self):
        self.base_url = "http://localhost:8000/api/v1"
        self.auth_token = None
        self.test_results = {}
        
    async def test_endpoint(self, method: str, endpoint: str, data: Dict = None, headers: Dict = None) -> Dict[str, Any]:
        """Tester un endpoint spécifique"""
        try:
            import aiohttp
            
            url = f"{self.base_url}{endpoint}"
            request_headers = {"Content-Type": "application/json"}
            
            if self.auth_token:
                request_headers["Authorization"] = f"Bearer {self.auth_token}"
            if headers:
                request_headers.update(headers)
            
            async with aiohttp.ClientSession() as session:
                if method.upper() == "GET":
                    async with session.get(url, headers=request_headers) as response:
                        content = await response.json() if response.content_type == "application/json" else await response.text()
                        return {
                            "status": response.status,
                            "success": 200 <= response.status < 300,
                            "data": content,
                            "headers": dict(response.headers)
                        }
                
                elif method.upper() == "POST":
                    async with session.post(url, json=data, headers=request_headers) as response:
                        content = await response.json() if response.content_type == "application/json" else await response.text()
                        return {
                            "status": response.status,
                            "success": 200 <= response.status < 300,
                            "data": content,
                            "headers": dict(response.headers)
                        }
                
                elif method.upper() == "PUT":
                    async with session.put(url, json=data, headers=request_headers) as response:
                        content = await response.json() if response.content_type == "application/json" else await response.text()
                        return {
                            "status": response.status,
                            "success": 200 <= response.status < 300,
                            "data": content,
                            "headers": dict(response.headers)
                        }
                
        except Exception as e:
            return {
                "status": 500,
                "success": False,
                "data": f"Erreur de connexion: {str(e)}",
                "error": str(e)
            }
    
    async def login(self) -> bool:
        """Connexion pour obtenir le token"""
        try:
            login_data = {
                "username": "admin",
                "password": "admin123"  # À adapter selon votre configuration
            }
            
            result = await self.test_endpoint("POST", "/auth/login", login_data)
            
            if result["success"] and "access_token" in result["data"]:
                self.auth_token = result["data"]["access_token"]
                logger.info("✅ Connexion réussie")
                return True
            else:
                logger.error(f"❌ Échec connexion: {result['data']}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Erreur connexion: {e}")
            return False
    
    async def test_auth_endpoints(self):
        """Tester les endpoints d'authentification"""
        logger.info("🔐 Test des endpoints d'authentification...")
        
        tests = [
            ("POST", "/auth/login", {"username": "admin", "password": "admin123"}),
            ("GET", "/auth/me"),
            ("POST", "/auth/change-password", {"old_password": "admin123", "new_password": "admin123"}),
            ("POST", "/auth/logout"),
        ]
        
        for method, endpoint, *args in tests:
            data = args[0] if args else None
            result = await self.test_endpoint(method, endpoint, data)
            self.test_results[f"{method} {endpoint}"] = result
    
    async def test_dashboard_endpoints(self):
        """Tester les endpoints du dashboard"""
        logger.info("📊 Test des endpoints du dashboard...")
        
        tests = [
            ("GET", "/dashboard/stats"),
            ("GET", "/dashboard/attendance-today"),
            ("GET", "/dashboard/real-time-status"),
            ("GET", "/dashboard/weekly-stats"),
            ("GET", "/dashboard/rejected-logs"),
        ]
        
        for method, endpoint in tests:
            result = await self.test_endpoint(method, endpoint)
            self.test_results[f"{method} {endpoint}"] = result
    
    async def test_employees_endpoints(self):
        """Tester les endpoints des employés"""
        logger.info("👥 Test des endpoints des employés...")
        
        tests = [
            ("GET", "/employees"),
            ("GET", "/employees/mapping-stats"),
            ("GET", "/employees/12345/attendance"),
        ]
        
        for method, endpoint in tests:
            result = await self.test_endpoint(method, endpoint)
            self.test_results[f"{method} {endpoint}"] = result
    
    async def test_absences_endpoints(self):
        """Tester les endpoints des absences"""
        logger.info("📅 Test des endpoints des absences...")
        
        tests = [
            ("GET", "/absences/stats/today"),
            ("GET", "/absences/daily"),
            ("GET", "/absences/real-time"),
            ("POST", "/absences/manual/00000001"),
            ("GET", "/absences/summary/today"),
            ("GET", "/absences/summary/week"),
            ("GET", "/absences/summary/month"),
        ]
        
        for method, endpoint in tests:
            data = None
            if "manual" in endpoint:
                data = {"reason": "Test manuel"}
            result = await self.test_endpoint(method, endpoint, data)
            self.test_results[f"{method} {endpoint}"] = result
    
    async def test_scans_endpoints(self):
        """Tester les endpoints des scans"""
        logger.info("📷 Test des endpoints des scans...")
        
        tests = [
            ("GET", "/scans/all"),
            ("GET", "/scans/stats"),
            ("GET", "/scans/employees"),
        ]
        
        for method, endpoint in tests:
            result = await self.test_endpoint(method, endpoint)
            self.test_results[f"{method} {endpoint}"] = result
    
    async def test_reports_endpoints(self):
        """Tester les endpoints des rapports"""
        logger.info("📈 Test des endpoints des rapports...")
        
        tests = [
            ("POST", "/reports/database-first/daily", {"start_date": date.today().isoformat()}),
            ("POST", "/reports/database-first/mark-absences"),
        ]
        
        for method, endpoint, *args in tests:
            data = args[0] if args else None
            result = await self.test_endpoint(method, endpoint, data)
            self.test_results[f"{method} {endpoint}"] = result
    
    async def test_settings_endpoints(self):
        """Tester les endpoints des paramètres"""
        logger.info("⚙️ Test des endpoints des paramètres...")
        
        tests = [
            ("GET", "/settings/database-first"),
            ("POST", "/settings/database-first", {"category": "test", "key_name": "test_key", "value": "test_value"}),
            ("POST", "/settings/database-first/validate"),
            ("GET", "/settings/database-first/campus/KINYUMBA"),
            ("POST", "/settings/database-first/terminal/HIK001/validate"),
            ("POST", "/settings/database-first/refresh-cache"),
            ("GET", "/settings/database-first/export"),
        ]
        
        for method, endpoint in tests:
            data = None
            if method in ["POST", "PUT"] and not "validate" in endpoint and not "refresh" in endpoint and not "export" in endpoint:
                data = {"category": "test", "key_name": "test_key", "value": "test_value"}
            result = await self.test_endpoint(method, endpoint, data)
            self.test_results[f"{method} {endpoint}"] = result
    
    async def test_hikvision_endpoints(self):
        """Tester les endpoints Hikvision"""
        logger.info("📷 Test des endpoints Hikvision...")
        
        tests = [
            ("GET", "/hikvision/status"),
            ("POST", "/hikvision/start"),
            ("POST", "/hikvision/stop"),
            ("POST", "/hikvision/restart"),
            ("GET", "/hikvision/terminals"),
            ("GET", "/hikvision/events"),
            ("GET", "/hikvision/statistics"),
            ("GET", "/hikvision/health"),
        ]
        
        for method, endpoint in tests:
            data = None
            if "terminals" in endpoint and method == "POST":
                data = {
                    "device_id": "TEST001",
                    "name": "Terminal Test",
                    "location": "Test Location",
                    "campus": "KINYUMBA",
                    "enabled": True,
                    "config": {"ip": "192.168.1.100", "port": 80}
                }
            result = await self.test_endpoint(method, endpoint, data)
            self.test_results[f"{method} {endpoint}"] = result
    
    async def test_system_endpoints(self):
        """Tester les endpoints système"""
        logger.info("🖥️ Test des endpoints système...")
        
        tests = [
            ("GET", "/health"),
            ("GET", "/"),
        ]
        
        for method, endpoint in tests:
            result = await self.test_endpoint(method, endpoint)
            self.test_results[f"{method} {endpoint}"] = result
    
    def generate_report(self):
        """Générer le rapport de test"""
        total_tests = len(self.test_results)
        successful_tests = sum(1 for result in self.test_results.values() if result["success"])
        failed_tests = total_tests - successful_tests
        
        report = {
            "test_summary": {
                "total_tests": total_tests,
                "successful_tests": successful_tests,
                "failed_tests": failed_tests,
                "success_rate": round((successful_tests / total_tests) * 100, 2) if total_tests > 0 else 0,
                "timestamp": datetime.now().isoformat()
            },
            "endpoint_results": self.test_results,
            "failed_endpoints": [
                f"{endpoint}: {result['data']}" 
                for endpoint, result in self.test_results.items() 
                if not result["success"]
            ]
        }
        
        return report
    
    async def run_all_tests(self):
        """Exécuter tous les tests"""
        logger.info("🚀 DÉMARRAGE DES TESTS COMPLETS")
        logger.info("=" * 50)
        
        try:
            # Connexion
            if not await self.login():
                logger.error("❌ Impossible de se connecter - tests arrêtés")
                return
            
            # Tests par catégorie
            await self.test_system_endpoints()
            await self.test_auth_endpoints()
            await self.test_dashboard_endpoints()
            await self.test_employees_endpoints()
            await self.test_absences_endpoints()
            await self.test_scans_endpoints()
            await self.test_reports_endpoints()
            await self.test_settings_endpoints()
            await self.test_hikvision_endpoints()
            
            # Générer le rapport
            report = self.generate_report()
            
            # Afficher le résumé
            logger.info("\n" + "=" * 50)
            logger.info("📊 RAPPORT DE TEST COMPLET")
            logger.info("=" * 50)
            logger.info(f"✅ Tests réussis: {report['test_summary']['successful_tests']}/{report['test_summary']['total_tests']}")
            logger.info(f"❌ Tests échoués: {report['test_summary']['failed_tests']}/{report['test_summary']['total_tests']}")
            logger.info(f"📈 Taux de réussite: {report['test_summary']['success_rate']}%")
            
            if report['failed_endpoints']:
                logger.info("\n❌ ENDPOINTS EN ÉCHEC:")
                for endpoint in report['failed_endpoints']:
                    logger.info(f"   - {endpoint}")
            
            # Sauvegarder le rapport
            report_file = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            logger.info(f"\n📄 Rapport sauvegardé: {report_file}")
            logger.info("🎉 TESTS TERMINÉS")
            
        except Exception as e:
            logger.error(f"❌ Erreur durant les tests: {e}")
            import traceback
            traceback.print_exc()

async def main():
    """Fonction principale"""
    tester = EndpointTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    # Vérifier les dépendances
    try:
        import aiohttp
    except ImportError:
        print("❌ aiohttp non installé. Installez-le avec: pip install aiohttp")
        sys.exit(1)
    
    # Exécuter les tests
    asyncio.run(main())
