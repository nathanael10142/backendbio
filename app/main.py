import asyncio
import logging
import os
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pytz
from datetime import datetime

# 🔥 Configuration globale
from app.core.config import settings as global_settings

# ✅ IMPORT DES ROUTES
from app.api.routes import auth, dashboard, employees, absences, absences_ultra, scans, reports
from app.api.routes import settings as settings_api
from app.api.routes import absences_complete
from app.api import hikvision
from app.api import attendance_settings  # NOUVELLE API attendance-settings
from app.services.hikvision_service import get_hikvision_service 

from app.services.absence_service_final import start_ultra_absence_monitor
from app.services.biometric_service import BiometricService
from app.services.config_manager import init_config_manager

# ✅ IMPORT DES SESSIONS
from app.database import SessionProduction, SessionPresence

# Configuration du logging
logging.basicConfig(
    level=logging.INFO if not global_settings.DEBUG else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

biometric_service = None  

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Démarrage automatique complet"""
    tasks = []
    db_prod = None
    db_pres = None
    
    try:
        logger.info("🚀 DÉMARRAGE AUTOMATIQUE UNIGOM BIOMÉTRIE")
        logger.info("=" * 50)
        
        db_prod = SessionProduction()
        db_pres = SessionPresence()
        
        init_config_manager(db_pres)
        
        global biometric_service
        biometric_service = BiometricService(db_pres)
        
        hikvision_service = get_hikvision_service(db_pres)
        if hikvision_service.start_service():
            logger.info("✅ Service Hikvision démarré")
        else:
            logger.warning("⚠️ Service Hikvision non disponible - Mode dégradé")
            logger.info("📊 Dashboard et autres services fonctionnent")
        
        task_absences = asyncio.create_task(start_ultra_absence_monitor())
        task_scheduler = asyncio.create_task(schedule_absent_marking())
        
        tasks.extend([task_absences, task_scheduler])
        logger.info(f"✅ {len(tasks)} services de fond démarrés")
        
        yield
        
    except Exception as e:
        logger.error(f"❌ Erreur critique au démarrage: {e}")
        raise
    finally:
        logger.info("\n🛑 Arrêt propre des services...")
        for task in tasks:
            task.cancel()
        
        if db_pres:
            get_hikvision_service(db_pres).stop_service()
        
        if db_prod: db_prod.close()
        if db_pres: db_pres.close()

app = FastAPI(
    title=global_settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
    redirect_slashes=False
)

# 🛡️ CONFIGURATION CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Simplifié pour le debug, à restreindre en prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ ROUTERS
app.include_router(auth.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(employees.router, prefix="/api/v1")
app.include_router(absences.router, prefix="/api/v1")
app.include_router(absences_ultra.router, prefix="/api/v1")
app.include_router(scans.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(absences_complete.router, prefix="/api/v1", tags=["Absences"])
app.include_router(settings_api.router, prefix="/api/v1", tags=["Settings"])
app.include_router(attendance_settings.router, prefix="/api/v1", tags=["Attendance-Settings"])  # NOUVELLE API
app.include_router(hikvision.router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "online", "ports": [8000, 7660]}

async def schedule_absent_marking():
    tz = pytz.timezone('Africa/Lubumbashi')
    last_run_date = None
    while True:
        try:
            now = datetime.now(tz)
            if now.hour >= 16 and last_run_date != now.date():
                with SessionPresence() as db:
                    if biometric_service:
                        biometric_service.mark_absent_employees(db)
                last_run_date = now.date()
            await asyncio.sleep(600)
        except asyncio.CancelledError: break
        except Exception as e:
            logger.error(f"⚠️ Erreur Scheduler: {e}")
            await asyncio.sleep(300)

# 🔥 LOGIQUE MULTI-PORT (Problem Solver Mode)
async def start_servers():
    # Serveur Principal (API & Dashboard)
    config_main = uvicorn.Config(app, host="0.0.0.0", port=8000, log_level="info")
    server_main = uvicorn.Server(config_main)

    # Serveur EHome (Réception terminaux)
    config_ehome = uvicorn.Config(app, host="0.0.0.0", port=7660, log_level="info")
    server_ehome = uvicorn.Server(config_ehome)

    logger.info("📡 Écoute simultanée : Port 8000 (API) & Port 7660 (EHome)")
    
    # Lance les deux serveurs en parallèle
    await asyncio.gather(
        server_main.serve(),
        server_ehome.serve()
    )

if __name__ == "__main__":
    try:
        asyncio.run(start_servers())
    except KeyboardInterrupt:
        logger.info("Arêt par l'utilisateur.")