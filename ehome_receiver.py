import socket
import logging
from logging.handlers import RotatingFileHandler
import xml.etree.ElementTree as ET
from datetime import datetime
import os
import sys

# Configuration du chemin pour les modules internes
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

try:
    from app.database import SessionPresence
    from app.models.production import Attendance
except ImportError as e:
    print(f"❌ Erreur critique d'importation : {e}")
    sys.exit(1)

# Configuration des Logs (Rotation à 10MB pour protéger le serveur)
logger = logging.getLogger("UNIGOM_Biometrie")
logger.setLevel(logging.INFO)
handler = RotatingFileHandler("ehome_prod.log", maxBytes=10*1024*1024, backupCount=5)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.addHandler(logging.StreamHandler())

def save_to_db(agent_uuid, raw_xml):
    """Enregistre le pointage dans la table 'attendances' de la base SGAD."""
    try:
        with SessionPresence() as db:
            now = datetime.now()
            new_entry = Attendance(
                agent_uuid=agent_uuid,
                date=now.date(),
                time_in=now.time(),
                status='present',
                device_id='HIK_7660_STARLINK',
                raw_data=raw_xml[:1000]  # On garde une trace du XML pour audit
            )
            db.add(new_entry)
            db.commit()
            logger.info(f"💾 [DB SUCCESS] Agent: {agent_uuid}")
    except Exception as e:
        logger.error(f"❌ [DB ERROR] Impossible d'insérer {agent_uuid}: {e}")

def extract_xml_content(data):
    """Nettoie les données binaires pour extraire uniquement le XML."""
    try:
        start_idx = data.find(b'<')
        if start_idx == -1:
            return None
        # On décode en ignorant les erreurs pour éviter les crashs sur caractères spéciaux
        return data[start_idx:].decode('utf-8', errors='ignore')
    except Exception:
        return None

def find_matricule(root):
    """Cherche le matricule dans les balises possibles du protocole EHome."""
    # Liste des tags probables (insensible à la casse via .lower())
    for node in root.iter():
        tag_lower = node.tag.lower()
        if 'employeeno' in tag_lower or 'cardno' in tag_lower:
            if node.text:
                return node.text.strip()
    return None

def start_receiver():
    """Démarre le serveur TCP sur le port 7660."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind(("0.0.0.0", 7660))
        server.listen(200) # File d'attente renforcée pour 5000 profs
        logger.info("🔥 RÉCEPTEUR ULTRA-PRO ACTIF SUR LE PORT 7660")

        while True:
            conn, addr = server.accept()
            try:
                # Lecture du paquet (16KB max pour les gros XML de logs)
                raw_data = conn.recv(16384)
                if not raw_data:
                    continue

                xml_string = extract_xml_content(raw_data)
                if not xml_string:
                    #logger.debug(f"☁️ Header binaire ignoré de {addr[0]}")
                    continue

                # Parsing XML
                try:
                    root = ET.fromstring(xml_string)
                    matricule = find_matricule(root)
                    
                    if matricule:
                        save_to_db(matricule, xml_string)
                    else:
                        logger.warning(f"⚠️ XML valide mais matricule introuvable de {addr[0]}")
                except ET.ParseError:
                    # Parfois le paquet est tronqué, on log juste l'erreur
                    logger.error(f"🧩 Paquet XML malformé de {addr[0]}")
            
            except Exception as e:
                logger.error(f"⚠️ Erreur de traitement client {addr[0]}: {e}")
            finally:
                conn.close()
                
    except Exception as e:
        logger.critical(f"💀 CRASH DU RÉCEPTEUR : {e}")
    finally:
        server.close()

if __name__ == "__main__":
    start_receiver()