from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # App
    APP_NAME: str = "UNIGOM Biométrie"
    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    TIMEZONE: str = "Africa/Lubumbashi"
    
    # Database URLs
    DATABASE_URL: str
    DATABASE_PROD_URL: str
    DATABASE_PRESENCE_URL: str
    
    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440
    
    # CORS
    CORS_ORIGINS: str = ""
    
    @property
    def cors_origins_list(self) -> List[str]:
        """🔥 PRODUCTION : Configuration CORS sécurisée uniquement pour production"""
        # Parse CORS_ORIGINS string into list
        if not self.CORS_ORIGINS:
            # Production fallbacks - plus de localhost
            return [
                "https://presence.rhunigom.com",
                "https://www.presence.rhunigom.com",
                "https://api-presence.rhunigom.com",
                "https://www.api-presence.rhunigom.com",
                "https://95.216.18.174"
            ]
            
        # Parser les origines depuis l'environnement
        env_origins = [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
        
        # Ajouter les fallbacks production uniquement
        fallback_origins = [
            "https://presence.rhunigom.com",
            "https://www.presence.rhunigom.com",
            "https://api-presence.rhunigom.com",
            "https://www.api-presence.rhunigom.com",
            "https://95.216.18.174"
        ]
        
        # Combiner et dédupliquer
        all_origins = list(set(env_origins + fallback_origins))
        
        # Logging pour debugging
        print(f"🔥 CORS Origins configurées ({len(all_origins)}):")
        for origin in all_origins:
            print(f"   ✅ {origin}")
        
        return all_origins
    
    # Hikvision
    HIKVISION_IP: str
    HIKVISION_USER: str
    HIKVISION_PASSWORD: str
    HIKVISION_TIMEOUT: int = 30
    
    # EHome/ISAPI
    EHOME_PORT: int = 7660
    EHOME_SERVER_IP: str
    EHOME_DEVICE_ACCOUNT: str
    EHOME_KEY: str
    
    # Device Config
    CAMPUS_ID: str = "KINYUMBA"
    DEVICE_ID: str = "HIK001"
    DEVICE_SENDS_LOCAL_TIME: bool = True
    MAX_FAILED_ATTEMPTS: int = 5
    LOCKOUT_MINUTES: int = 15
    
    # Business Logic - PLUS DE HARDCODING - Tout depuis system_settings
    # ENTRY_START_TIME, ENTRY_END_TIME, etc. sont maintenant dans la BDD
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
