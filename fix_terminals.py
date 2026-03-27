#!/usr/bin/env python3
"""
CORRECTION DES TERMINAUX BIOMÉTRIQUES
Ajout des terminaux HIK001 et HIK002 manquants
"""

import sqlite3
from datetime import datetime

def main():
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()
    
    print('🔧 CORRECTION DES TERMINAUX BIOMÉTRIQUES')
    print('=' * 50)
    
    # Vérifier les terminaux existants
    cursor.execute('SELECT id, name, ip, enabled FROM biometric_terminals')
    existing = cursor.fetchall()
    
    print('📋 Terminaux existants:')
    for term_id, name, ip, enabled in existing:
        status = '✅ Actif' if enabled else '❌ Inactif'
        print(f'   • {term_id} | {name} | {ip} | {status}')
    
    # Terminaux manquants détectés dans les logs
    missing_terminals = [
        {
            'id': 'HIK001',
            'name': 'Terminal Principal - Entrée',
            'ip': '192.168.1.100',
            'location': 'Entrée Principale',
            'enabled': 1
        },
        {
            'id': 'HIK002', 
            'name': 'Terminal Secondaire - Sortie',
            'ip': '192.168.1.101',
            'location': 'Sortie Secondaire',
            'enabled': 1
        }
    ]
    
    print(f'\n➕ Ajout des terminaux manquants:')
    
    for terminal in missing_terminals:
        # Vérifier si le terminal existe déjà
        cursor.execute('SELECT id FROM biometric_terminals WHERE id = ?', (terminal['id'],))
        exists = cursor.fetchone()
        
        if not exists:
            # Insérer le nouveau terminal
            cursor.execute('''
                INSERT INTO biometric_terminals 
                (id, name, location, ip, port, ehome_port, ehome_server_ip, 
                 ehome_device_account, ehome_key, device_model, firmware_version,
                 status, enabled, config, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                terminal['id'],
                terminal['name'],
                terminal['location'],
                terminal['ip'],
                8000,  # port
                7660,  # ehome_port
                'localhost',  # ehome_server_ip
                'admin',  # ehome_device_account
                'UNIGOM2026',  # ehome_key
                'HIKVISION DS-K1T',  # device_model
                'v3.2.0',  # firmware_version
                'ONLINE',  # status
                terminal['enabled'],
                '{"timezone": "Africa/Lubumbashi", "sync_mode": "realtime"}',  # config JSON
                datetime.now(),  # created_at
                datetime.now()   # updated_at
            ))
            
            print(f'   ✅ {terminal["id"]} ajouté - {terminal["name"]}')
        else:
            print(f'   ⏭️  {terminal["id"]} existe déjà')
    
    # Sauvegarder
    db.commit()
    
    # Vérification finale
    cursor.execute('SELECT id, name, ip, enabled FROM biometric_terminals ORDER BY id')
    final_terminals = cursor.fetchall()
    
    print(f'\n📊 Liste finale des terminaux ({len(final_terminals)}):')
    for term_id, name, ip, enabled in final_terminals:
        status = '✅ Actif' if enabled else '❌ Inactif'
        print(f'   • {term_id} | {name} | {ip} | {status}')
    
    print(f'\n🎯 Les terminaux HIK001 et HIK002 sont maintenant configurés!')
    print(f'📡 Les événements biométriques devraient maintenant être traités correctement.')
    
    db.close()

if __name__ == '__main__':
    main()
