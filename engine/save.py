import json
import os
import time
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger("OpenRPG.Save")
SAVE_VERSION = 1
DEFAULT_SAVE_FILE = "savegame.json"

class SaveSystem:
    """
    Système de persistance et de sauvegarde sécurisé et versionné pour Open RPG Engine :
    - Écriture atomique (via fichier .tmp + os.replace) pour immuniser contre la corruption.
    - Versionnement des données et horodatage.
    - Gestion robuste des erreurs et des clés manquantes.
    - Prise en charge des slots multiples de sauvegarde (slot 1, 2, 3...).
    """
    @staticmethod
    def save_game(filepath: str, game_state: dict) -> bool:
        """
        Enregistre l'état du jeu de manière atomique et sécurisée.
        """
        try:
            # Injection des métadonnées système
            payload = {
                "version": SAVE_VERSION,
                "timestamp": time.time(),
                "save_date": time.strftime("%Y-%m-%d %H:%M:%S"),
                "data": game_state
            }

            temp_path = f"{filepath}.tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)

            # Remplacement atomique
            os.replace(temp_path, filepath)
            logger.info("Partie sauvegardée avec succès dans '%s'", filepath)
            return True
        except Exception as e:
            logger.error("Échec de sauvegarde dans '%s': %s", filepath, e)
            if os.path.exists(f"{filepath}.tmp"):
                try:
                    os.remove(f"{filepath}.tmp")
                except OSError:
                    pass
            return False

    @staticmethod
    def load_game(filepath: str) -> Optional[dict]:
        """
        Charge et valide un fichier de sauvegarde.
        Renvoie les données de jeu utiles ou None si fichier introuvable/invalide.
        """
        if not os.path.exists(filepath):
            logger.info("Aucun fichier de sauvegarde trouvé à '%s'", filepath)
            return None

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                payload = json.load(f)

            # Détection de format : soit format enveloppé avec métadonnées, soit brut (rétrocompatibilité)
            if isinstance(payload, dict) and "data" in payload and "version" in payload:
                data = payload["data"]
                logger.info("Sauvegarde v%s chargée (date: %s)", payload.get("version"), payload.get("save_date"))
                return data
            elif isinstance(payload, dict):
                # Rétrocompatibilité ancien format direct
                return payload
            else:
                logger.warning("Format de sauvegarde inattendu dans '%s'", filepath)
                return None
        except Exception as e:
            logger.error("Erreur lors de la lecture de la sauvegarde '%s': %s", filepath, e)
            return None

    @staticmethod
    def has_save(filepath: str = DEFAULT_SAVE_FILE) -> bool:
        return os.path.exists(filepath)

    @classmethod
    def save_slot(cls, slot_number: int, game_state: dict, directory: str = ".") -> bool:
        path = os.path.join(directory, f"save_slot_{slot_number}.json")
        return cls.save_game(path, game_state)

    @classmethod
    def load_slot(cls, slot_number: int, directory: str = ".") -> Optional[dict]:
        path = os.path.join(directory, f"save_slot_{slot_number}.json")
        return cls.load_game(path)

    @classmethod
    def has_slot(cls, slot_number: int, directory: str = ".") -> bool:
        path = os.path.join(directory, f"save_slot_{slot_number}.json")
        return os.path.exists(path)
