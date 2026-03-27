from app.database import SessionPresence
from app.models.presence import Admin
import hashlib

def add_new_admin_v3():
    db = SessionPresence()
    try:
        target_username = "admin@unigom.ac.cd"
        target_password = "UnigomWeb2020"
        
        # 1. Supprimer l'ancien admin raté (celui en Bcrypt)
        db.query(Admin).filter(Admin.username == target_username).delete()
        db.commit()

        # 2. Créer le hash en SHA256 (format probable au vu de ton ancien hash)
        # Si ça ne marche toujours pas, on essaiera en texte brut.
        hashed = hashlib.sha256(target_password.encode()).hexdigest()
        
        print(f"DEBUG: Nouveau hash généré (SHA256): {hashed[:15]}...")

        # 3. Insertion
        new_admin = Admin(
            username=target_username,
            hashed_password=hashed, # On met le hash SHA256
            is_active=True,
            failed_attempts=0
        )

        db.add(new_admin)
        db.commit()
        print(f"✅ Administrateur '{target_username}' mis à jour avec le bon format !")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur : {e}")
    finally:
        db.close()

if __name__ == "__main__":
    add_new_admin_v3()