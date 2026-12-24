import pygame
import os
import json
import logging
from typing import Optional, Union

logger = logging.getLogger("OpenRPG.AssetManager")

class AssetManager:
    """
    Système de gestion et d'intégration d'assets pour Open RPG Engine.
    L'engine est 100% agnostique et vierge d'assets : aucune texture de jeu n'est codée en dur.
    
    Fournit l'API pour :
    - Charger des images individuelles (PNG, BMP, etc.) avec transparence et colorkey.
    - Découper et charger des planches de sprites (Spritesheets / Tilesets) automatiquement.
    - Auto-découvrir et charger des répertoires entiers d'assets selon conventions documentées.
    - Prendre en charge les fichiers JSON de métadonnées de spritesheets.
    - Enregistrer des surfaces créées par le code du jeu.
    - Fournir un placeholder 'grille magenta/noire' standard si une texture est manquante (évite tout crash).
    - Mettre en cache et libérer les ressources inutilisées.
    """
    _textures: dict[str, pygame.Surface] = {}
    _placeholder_cache: dict[tuple[int, int], pygame.Surface] = {}
    _access_count: dict[str, int] = {}

    @classmethod
    def load_image(cls, key: str, filepath: str, colorkey: tuple = None) -> pygame.Surface:
        """Charge une image depuis le disque et l'enregistre sous la clé donnée."""
        if not os.path.exists(filepath):
            logger.warning("Fichier introuvable '%s' pour la cle '%s'. Fallback placeholder.", filepath, key)
            placeholder = cls.get_placeholder(16, 16)
            cls._textures[key] = placeholder
            return placeholder

        try:
            surface = pygame.image.load(filepath)
            if colorkey is not None:
                surface = surface.convert()
                surface.set_colorkey(colorkey)
            else:
                surface = surface.convert_alpha()
            cls._textures[key] = surface
            cls._access_count[key] = 0
            return surface
        except Exception as e:
            logger.error("Erreur de chargement pour '%s': %s", filepath, e)
            placeholder = cls.get_placeholder(16, 16)
            cls._textures[key] = placeholder
            return placeholder

    @classmethod
    def load_spritesheet(
        cls,
        filepath: str,
        frame_width: int,
        frame_height: int,
        key_prefix: str,
        colorkey: tuple = None,
        spacing: int = 0
    ) -> list[str]:
        """
        Découpe une planche de sprites en frames individuelles et les enregistre
        automatiquement sous le format : '{key_prefix}_{index}'.
        Renvoie la liste des clés enregistrées.
        """
        sheet = cls.load_image(f"__sheet_{key_prefix}", filepath, colorkey=colorkey)
        sheet_w, sheet_h = sheet.get_size()

        cols = sheet_w // (frame_width + spacing)
        rows = sheet_h // (frame_height + spacing)
        registered_keys = []

        idx = 0
        for r in range(rows):
            for c in range(cols):
                x = c * (frame_width + spacing)
                y = r * (frame_height + spacing)
                frame_rect = pygame.Rect(x, y, frame_width, frame_height)

                frame_surf = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                frame_surf.blit(sheet, (0, 0), frame_rect)

                frame_key = f"{key_prefix}_{idx}"
                cls._textures[frame_key] = frame_surf
                cls._access_count[frame_key] = 0
                registered_keys.append(frame_key)
                idx += 1

        return registered_keys

    @classmethod
    def load_spritesheet_grid(
        cls,
        filepath: str,
        frame_width: int,
        frame_height: int,
        key_prefix: str,
        colorkey: tuple = None,
        spacing: int = 0
    ) -> dict[tuple[int, int], str]:
        """
        Découpe une planche et enregistre sous le format '{key_prefix}_{row}_{col}'.
        Renvoie un dictionnaire {(row, col): key}.
        """
        sheet = cls.load_image(f"__sheet_{key_prefix}", filepath, colorkey=colorkey)
        sheet_w, sheet_h = sheet.get_size()

        cols = sheet_w // (frame_width + spacing)
        rows = sheet_h // (frame_height + spacing)
        grid_keys = {}

        for r in range(rows):
            for c in range(cols):
                x = c * (frame_width + spacing)
                y = r * (frame_height + spacing)
                frame_rect = pygame.Rect(x, y, frame_width, frame_height)

                frame_surf = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                frame_surf.blit(sheet, (0, 0), frame_rect)

                frame_key = f"{key_prefix}_{r}_{c}"
                cls._textures[frame_key] = frame_surf
                cls._access_count[frame_key] = 0
                grid_keys[(r, c)] = frame_key

        return grid_keys

    @classmethod
    def slice_surface(cls, surface: pygame.Surface, frame_width: int, frame_height: int) -> list[pygame.Surface]:
        """Découpe une surface Pygame en une liste de surfaces de taille uniforme."""
        w, h = surface.get_size()
        cols = max(1, w // frame_width)
        rows = max(1, h // frame_height)
        frames = []

        for r in range(rows):
            for c in range(cols):
                frame_rect = pygame.Rect(c * frame_width, r * frame_height, frame_width, frame_height)
                frame_surf = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                frame_surf.blit(surface, (0, 0), frame_rect)
                frames.append(frame_surf)

        return frames

    @classmethod
    def load_spritesheet_with_json(cls, json_path: str) -> dict:
        """
        Charge une planche de sprites avec son fichier de configuration JSON.
        Le JSON peut spécifier :
        {
            "image": "hero.png",
            "frame_width": 16,
            "frame_height": 16,
            "key_prefix": "hero",
            "spacing": 0,
            "animations": {
                "walk_down": {"row": 0, "frames": [0, 1, 2], "duration": 0.15, "loop": true}
            }
        }
        """
        if not os.path.exists(json_path):
            logger.warning("Fichier JSON de spritesheet introuvable: %s", json_path)
            return {}

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        base_dir = os.path.dirname(json_path)
        img_filename = data.get("image")
        if not img_filename:
            return data

        img_path = os.path.join(base_dir, img_filename) if base_dir else img_filename
        fw = data.get("frame_width", 16)
        fh = data.get("frame_height", 16)
        prefix = data.get("key_prefix", os.path.splitext(os.path.basename(json_path))[0])
        spacing = data.get("spacing", 0)

        # Découpe en grille
        cls.load_spritesheet_grid(img_path, fw, fh, prefix, spacing=spacing)
        cls.load_spritesheet(img_path, fw, fh, prefix, spacing=spacing)
        return data

    @classmethod
    def load_directory(cls, directory_path: str, recursive: bool = True) -> int:
        """
        Parcourt automatiquement un dossier et charge tous les assets :
        - Images individuelles (.png, .bmp, .jpg)
        - Détection automatique des spritesheets selon conventions de nommage :
          * 'nom_WxH.png' (ex: 'hero_16x16.png', 'chest_16x16.png') -> découpé automatiquement !
          * 'nom.json' associé à 'nom.png' -> chargé via `load_spritesheet_with_json` !
        Renvoie le nombre d'assets découverts et chargés.
        """
        if not os.path.isdir(directory_path):
            logger.warning("Dossier introuvable: %s", directory_path)
            return 0

        loaded_count = 0
        json_configs = set()

        # Première passe : repérer les fichiers .json de spritesheets
        for root, _, files in os.walk(directory_path) if recursive else [(directory_path, [], os.listdir(directory_path))]:
            for file in files:
                if file.endswith(".json"):
                    full_json_path = os.path.join(root, file)
                    try:
                        with open(full_json_path, "r", encoding="utf-8") as f:
                            info = json.load(f)
                            if "image" in info and ("frame_width" in info or "animations" in info):
                                cls.load_spritesheet_with_json(full_json_path)
                                json_configs.add(os.path.splitext(file)[0])
                                loaded_count += 1
                    except Exception:
                        pass

        # Deuxième passe : images
        for root, _, files in os.walk(directory_path) if recursive else [(directory_path, [], os.listdir(directory_path))]:
            for file in files:
                lower = file.lower()
                if lower.endswith((".png", ".bmp", ".jpg", ".jpeg")):
                    base_name, _ = os.path.splitext(file)
                    if base_name in json_configs:
                        continue  # Déjà traité par le JSON

                    full_path = os.path.join(root, file)

                    # Convention 'nom_WxH' (ex: hero_16x16, tiles_16x16)
                    parts = base_name.split("_")
                    is_sheet = False
                    if len(parts) >= 2 and "x" in parts[-1]:
                        size_str = parts[-1].lower()
                        subparts = size_str.split("x")
                        if len(subparts) == 2 and subparts[0].isdigit() and subparts[1].isdigit():
                            fw, fh = int(subparts[0]), int(subparts[1])
                            prefix = "_".join(parts[:-1])
                            cls.load_spritesheet(full_path, fw, fh, prefix)
                            cls.load_spritesheet_grid(full_path, fw, fh, prefix)
                            is_sheet = True
                            loaded_count += 1

                    if not is_sheet:
                        # Image simple
                        cls.load_image(base_name, full_path)
                        loaded_count += 1

        return loaded_count

    @classmethod
    def register_surface(cls, key: str, surface: pygame.Surface):
        """Permet au jeu d'enregistrer n'importe quelle surface Pygame en mémoire sous une clé."""
        cls._textures[key] = surface
        cls._access_count[key] = 0

    @classmethod
    def get(cls, key: str, default_size: tuple[int, int] = (16, 16)) -> pygame.Surface:
        """Récupère une texture par sa clé. Si absente, renvoie un placeholder sans jamais crasher."""
        if key in cls._textures:
            cls._access_count[key] = cls._access_count.get(key, 0) + 1
            return cls._textures[key]

        logger.warning("Texture manquante pour la cle: '%s'. Utilisation du placeholder.", key)
        placeholder = cls.get_placeholder(default_size[0], default_size[1])
        cls._textures[key] = placeholder
        cls._access_count[key] = 1
        return placeholder

    @classmethod
    def has(cls, key: str) -> bool:
        """Vérifie si une texture est enregistrée."""
        return key in cls._textures

    @classmethod
    def get_placeholder(cls, width: int = 16, height: int = 16) -> pygame.Surface:
        """Génère un damier magenta/noir standard indiquant une texture manquante."""
        size = (max(2, width), max(2, height))
        if size in cls._placeholder_cache:
            return cls._placeholder_cache[size]

        surf = pygame.Surface(size)
        half_w = max(1, size[0] // 2)
        half_h = max(1, size[1] // 2)
        # Damier magenta / noir
        surf.fill((255, 0, 255))
        pygame.draw.rect(surf, (0, 0, 0), (0, 0, half_w, half_h))
        pygame.draw.rect(surf, (0, 0, 0), (half_w, half_h, half_w, half_h))
        pygame.draw.rect(surf, (255, 255, 255), (0, 0, size[0], size[1]), 1)

        cls._placeholder_cache[size] = surf
        return surf

    @classmethod
    def purge_unused(cls, min_access: int = 0) -> int:
        """
        Libère de la mémoire les textures dont le compteur d'accès est inférieur ou égal à min_access.
        Ne supprime pas les textures dont le nom commence par '__'.
        Renvoie le nombre de textures libérées.
        """
        keys_to_remove = [
            k for k, v in cls._access_count.items()
            if v <= min_access and not k.startswith("__")
        ]
        for k in keys_to_remove:
            cls._textures.pop(k, None)
            cls._access_count.pop(k, None)
        return len(keys_to_remove)

    @classmethod
    def get_stats(cls) -> dict:
        """Renvoie les statistiques du cache d'assets."""
        return {
            "total_textures": len(cls._textures),
            "placeholder_variants": len(cls._placeholder_cache)
        }

    @classmethod
    def clear(cls):
        """Vide l'intégralité du cache des textures."""
        cls._textures.clear()
        cls._placeholder_cache.clear()
        cls._access_count.clear()
