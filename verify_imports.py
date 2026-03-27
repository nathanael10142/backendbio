#!/usr/bin/env python3
"""
Test script to verify BiometricTerminal import fix
"""

import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Testing imports...")
    
    # Test Admin import
    from app.models.presence import Admin
    print("✅ Admin imported successfully from app.models.presence")
    
    # Test BiometricTerminal import
    from app.models.settings import BiometricTerminal
    print("✅ BiometricTerminal imported successfully from app.models.settings")
    
    # Test settings routes import
    from app.api.routes.settings import router
    print("✅ Settings routes imported successfully")
    
    print("\n🎉 ALL IMPORTS WORKING CORRECTLY!")
    print("The backend should now start without ImportError.")
    
except ImportError as e:
    print(f"❌ Import Error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Unexpected Error: {e}")
    sys.exit(1)
