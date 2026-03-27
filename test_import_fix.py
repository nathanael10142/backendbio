#!/usr/bin/env python3
"""
Test script to verify BiometricTerminal import fix
"""

try:
    from app.models.presence import Admin
    from app.models.settings import BiometricTerminal
    print("✅ SUCCESS: All imports working correctly")
    print(f"   - Admin model imported from app.models.presence")
    print(f"   - BiometricTerminal model imported from app.models.settings")
except ImportError as e:
    print(f"❌ FAILED: Import error - {e}")
    exit(1)

print("✅ Import fix verified - backend should start without ImportError")
