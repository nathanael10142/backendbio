"""
Configuration des campus UNIGOM - Constantes officielles
"""

# Campus officiels UNIGOM
CAMPUSES = {
    'KINYUMBA': {
        'name': 'Campus du Lac',
        'code': 'KINYUMBA',
        'location': 'Lac Kivu',
        'is_main': True,
        'timezone': 'Africa/Lubumbashi'
    },
    'MUGUNGA': {
        'name': 'Campus du Lac Vert', 
        'code': 'MUGUNGA',
        'location': 'Lac Vert',
        'is_main': False,
        'timezone': 'Africa/Lubumbashi'
    }
}

# Campus par défaut
DEFAULT_CAMPUS = 'KINYUMBA'
MAIN_CAMPUS = 'KINYUMBA'

# Liste des campus valides
VALID_CAMPUSES = list(CAMPUSES.keys())
CAMPUS_CODES = [campus['code'] for campus in CAMPUSES.values()]

# Configuration multi-campus
MULTI_CAMPUS_ENABLED = True
CAMPUS_LIST = ['KINYUMBA', 'MUGUNGA']

def get_campus_name(campus_code):
    """Retourne le nom complet d'un campus"""
    return CAMPUSES.get(campus_code, {}).get('name', campus_code)

def is_valid_campus(campus_code):
    """Vérifie si un campus est valide"""
    return campus_code in VALID_CAMPUSES

def get_main_campus():
    """Retourne le campus principal"""
    return MAIN_CAMPUS

def get_all_campuses():
    """Retourne tous les campus"""
    return list(CAMPUSES.values())
