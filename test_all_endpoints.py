#!/usr/bin/env python3
"""
Test COMPLET de TOUS les endpoints pour widgets dynamiques
"""

import requests
import json

def get_token():
    """Obtenir un token JWT"""
    
    url = "http://localhost:8000/api/v1/auth/login"
    headers = {"Content-Type": "application/json"}
    data = {
        "username": "admin",
        "password": "admin"
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        if response.status_code == 200:
            return response.json()["access_token"]
        else:
            print(f"❌ Erreur login: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur connexion login: {e}")
        return None

def test_all_endpoints():
    """Tester TOUS les endpoints requis par les widgets"""
    
    token = get_token()
    if not token:
        print("❌ Impossible d'obtenir le token")
        return
    
    print(f"✅ Token obtenu: {token[:50]}...")
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    # 🎯 TOUS LES ENDPOINTS REQUIS PAR LES WIDGETS
    endpoints = [
        # Dashboard Principal
        {"path": "/dashboard/stats", "method": "GET", "widget": "Stats Widget"},
        {"path": "/dashboard/attendance-today", "method": "GET", "widget": "Attendance Widget"},
        {"path": "/dashboard/real-time-status", "method": "GET", "widget": "Real-time Widget"},
        {"path": "/dashboard/weekly-stats", "method": "GET", "widget": "Weekly Stats Widget"},
        {"path": "/dashboard/rejected-logs", "method": "GET", "widget": "Rejected Logs Widget"},
        
        # Employés
        {"path": "/employees", "method": "GET", "widget": "Employees List Widget"},
        
        # Absences
        {"path": "/absences/manual", "method": "POST", "widget": "Manual Absence Widget", 
         "data": {"employee_id": "TEST001", "notes": "Test absence", "reason": "Test"}},
        {"path": "/absences/summary?period=today", "method": "GET", "widget": "Absence Summary Widget"},
        {"path": "/absences/list", "method": "GET", "widget": "Absence List Widget"},
        
        # Settings
        {"path": "/settings", "method": "GET", "widget": "Settings Widget"},
        {"path": "/settings/database-first", "method": "GET", "widget": "Database-First Settings Widget"},
    ]
    
    results = []
    
    for endpoint in endpoints:
        try:
            url = f"http://localhost:8000/api/v1{endpoint['path']}"
            method = endpoint['method'].lower()
            widget = endpoint['widget']
            data = endpoint.get('data')
            
            print(f"\n🚀 Test: {widget}")
            print(f"   URL: {url}")
            print(f"   Method: {method}")
            
            if method == "get":
                response = requests.get(url, headers=headers, timeout=30)
            elif method == "post":
                response = requests.post(url, headers=headers, json=data, timeout=30)
            
            print(f"📥 Status: {response.status_code}")
            
            if response.status_code in [200, 201]:
                print("✅ SUCCÈS!")
                try:
                    resp_data = response.json()
                    if isinstance(resp_data, dict):
                        print(f"📄 Keys: {list(resp_data.keys())[:5]}")
                    elif isinstance(resp_data, list):
                        print(f"📄 Count: {len(resp_data)} items")
                    else:
                        print(f"📄 Type: {type(resp_data)}")
                except:
                    print("📄 Response non-JSON")
                
                results.append({"widget": widget, "status": "✅ SUCCÈS", "code": response.status_code})
                
            else:
                print(f"❌ ÉCHEC: {response.text[:200]}")
                results.append({"widget": widget, "status": "❌ ÉCHEC", "code": response.status_code})
                
        except Exception as e:
            print(f"❌ ERREUR: {e}")
            results.append({"widget": widget, "status": "❌ ERREUR", "error": str(e)})
    
    # 📊 RÉSUMÉ COMPLET
    print("\n" + "="*80)
    print("📊 RÉSUMÉ COMPLET DES TESTS - TOUS LES WIDGETS DYNAMIQUES")
    print("="*80)
    
    success_count = 0
    error_count = 0
    
    for result in results:
        status = result["status"]
        widget = result["widget"]
        code = result.get("code", "N/A")
        
        if "✅" in status:
            success_count += 1
            print(f"✅ {widget:<30} - Status {code}")
        else:
            error_count += 1
            print(f"❌ {widget:<30} - Status {code}")
    
    print("\n" + "-"*80)
    print(f"📈 RÉSULTAT FINAL: {success_count} ✅ succès | {error_count} ❌ erreurs")
    
    if error_count == 0:
        print("🎉 TOUS LES WIDGETS SONT 100% DYNAMIQUES ET FONCTIONNELS!")
    else:
        print(f"⚠️  {error_count} widgets nécessitent encore des corrections")
    
    print("="*80)

if __name__ == "__main__":
    print("🚀 TEST COMPLET - TOUS LES ENDPOINTS POUR WIDGETS DYNAMIQUES")
    print("="*80)
    test_all_endpoints()
