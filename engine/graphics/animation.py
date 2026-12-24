import pygame
import json
import os
from typing import Union, Optional
from .pixel_assets import AssetManager

class Animation:
    """
    Séquence d'animation temporelle.
    Supporte soit une liste de clés d'assets (chaînes enregistrées dans AssetManager),
    soit directement une liste de surfaces Pygame.
    """
    def __init__(self, frames: list, frame_duration: float = 0.15, loop: bool = True):
        self.frames = frames  # list[str] ou list[pygame.Surface]
        self.frame_duration = max(0.01, frame_duration)
        self.loop = loop

    @classmethod
    def from_spritesheet(
        cls,
        sheet_surface: pygame.Surface,
        row: int,
        num_frames: int,
        frame_width: int,
        frame_height: int,
        frame_duration: float = 0.15,
        loop: bool = True,
        flip_x: bool = False
    ):
        """Extrait directement une ligne d'une planche de sprites pour former une animation."""
        frames = []
        y = row * frame_height
        for col in range(num_frames):
            x = col * frame_width
            frame_surf = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
            frame_surf.blit(sheet_surface, (0, 0), pygame.Rect(x, y, frame_width, frame_height))
            if flip_x:
                frame_surf = pygame.transform.flip(frame_surf, True, False)
            frames.append(frame_surf)
        return cls(frames=frames, frame_duration=frame_duration, loop=loop)


class AnimationController:
    """
    Contrôleur d'états d'animation modulaire, prêt à l'emploi et universel.
    Supporte :
    - Les profils standards : '4dir' (top-down 4 directions), '8dir' (8 directions), 'sideview' (vue de côté avec flip automatique).
    - La détection et configuration automatique depuis une planche de sprites, des clés d'assets, ou un JSON.
    - La création automatique d'animations pour n'importe quel personnage sans configuration manuelle.
    """
    PROFILE_4DIR = "4dir"
    PROFILE_8DIR = "8dir"
    PROFILE_SIDEVIEW = "sideview"

    # Mapping standard des lignes de spritesheets RPG 4-directions (ex: standard RPG Maker / LPC)
    # Ligne 0: Down, Ligne 1: Left, Ligne 2: Right, Ligne 3: Up
    ROW_MAP_4DIR = {
        0: "down",
        1: "left",
        2: "right",
        3: "up"
    }

    DIR_8_TO_4_FALLBACK = {
        "down_right": "right",
        "down_left": "left",
        "up_right": "right",
        "up_left": "left"
    }

    def __init__(self, profile: str = PROFILE_4DIR):
        self.profile = profile
        self.animations: dict[str, Animation] = {}
        self.current_state = "idle_down"
        self.current_anim: Optional[Animation] = None
        self.frame_index = 0
        self.timer = 0.0

    def add_animation(self, name: str, animation: Animation):
        """Enregistre une animation sous un nom d'état (ex: 'walk_down', 'attack_right', 'idle')."""
        self.animations[name] = animation
        if not self.current_anim:
            self.current_state = name
            self.current_anim = animation

    def has_animation(self, name: str) -> bool:
        return name in self.animations

    def set_animation(self, name: str):
        """Bascule vers l'animation demandée."""
        if name not in self.animations:
            # Fallback 8 directions -> 4 directions si absent
            if self.profile == self.PROFILE_8DIR:
                for diag, card in self.DIR_8_TO_4_FALLBACK.items():
                    if diag in name:
                        fallback_name = name.replace(diag, card)
                        if fallback_name in self.animations:
                            name = fallback_name
                            break

        if name not in self.animations:
            # Fallback général sur l'animation par défaut
            return

        if name != self.current_state:
            self.current_state = name
            self.current_anim = self.animations[name]
            self.frame_index = 0
            self.timer = 0.0

    def update(self, dt: float):
        if not self.current_anim or len(self.current_anim.frames) <= 1:
            return

        self.timer += dt
        if self.timer >= self.current_anim.frame_duration:
            self.timer -= self.current_anim.frame_duration
            if self.frame_index + 1 < len(self.current_anim.frames):
                self.frame_index += 1
            elif self.current_anim.loop:
                self.frame_index = 0

    def get_current_frame(self) -> pygame.Surface:
        if not self.current_anim or not self.current_anim.frames:
            return AssetManager.get_placeholder(16, 16)

        raw_frame = self.current_anim.frames[min(self.frame_index, len(self.current_anim.frames) - 1)]
        if isinstance(raw_frame, pygame.Surface):
            return raw_frame
        elif isinstance(raw_frame, str):
            return AssetManager.get(raw_frame)
        return AssetManager.get_placeholder(16, 16)

    # --- MÉTHODES USINES AUTOMATIQUES ---

    @classmethod
    def from_spritesheet_surface(
        cls,
        sheet_surface: pygame.Surface,
        frame_width: int = 16,
        frame_height: int = 16,
        profile: str = PROFILE_4DIR,
        walk_duration: float = 0.16,
        idle_duration: float = 0.8
    ) -> "AnimationController":
        """
        Découpe automatiquement une planche de sprites en mémoire et configure
        instantanément toutes les animations idle et walk selon le profil choisi.
        """
        controller = cls(profile=profile)
        sheet_w, sheet_h = sheet_surface.get_size()
        cols = max(1, sheet_w // frame_width)
        rows = max(1, sheet_h // frame_height)

        if profile == cls.PROFILE_SIDEVIEW:
            # Ligne 0 = Idle, Ligne 1 = Walk
            idle_frames = [
                sheet_surface.subsurface(pygame.Rect(c * frame_width, 0, frame_width, frame_height))
                for c in range(cols)
            ]
            controller.add_animation("idle_right", Animation(idle_frames, frame_duration=idle_duration))
            # Miroir automatique pour la gauche
            controller.add_animation("idle_left", Animation(
                [pygame.transform.flip(f, True, False) for f in idle_frames], frame_duration=idle_duration
            ))

            if rows > 1:
                walk_frames = [
                    sheet_surface.subsurface(pygame.Rect(c * frame_width, frame_height, frame_width, frame_height))
                    for c in range(cols)
                ]
            else:
                walk_frames = idle_frames

            controller.add_animation("walk_right", Animation(walk_frames, frame_duration=walk_duration))
            controller.add_animation("walk_left", Animation(
                [pygame.transform.flip(f, True, False) for f in walk_frames], frame_duration=walk_duration
            ))
            # Alias génériques
            controller.add_animation("idle", controller.animations["idle_right"])
            controller.add_animation("walk", controller.animations["walk_right"])

        else:
            # Profil 4 directions (Standard : Row 0=down, 1=left, 2=right, 3=up)
            # Si 3 lignes seulement (down, right, up) -> left est généré par flip de right !
            for row_idx, direction in cls.ROW_MAP_4DIR.items():
                if row_idx < rows:
                    frames = [
                        sheet_surface.subsurface(pygame.Rect(c * frame_width, row_idx * frame_height, frame_width, frame_height))
                        for c in range(cols)
                    ]
                elif direction == "left" and rows >= 2:
                    # Miroir de right
                    right_row = 2 if rows > 2 else 1
                    frames = [
                        pygame.transform.flip(
                            sheet_surface.subsurface(pygame.Rect(c * frame_width, right_row * frame_height, frame_width, frame_height)),
                            True, False
                        )
                        for c in range(cols)
                    ]
                else:
                    frames = [
                        sheet_surface.subsurface(pygame.Rect(c * frame_width, 0, frame_width, frame_height))
                        for c in range(cols)
                    ]

                # Frame 0 ou frame centrale comme idle
                idle_f = [frames[1]] if len(frames) >= 3 else [frames[0]]
                controller.add_animation(f"idle_{direction}", Animation(idle_f, frame_duration=idle_duration))
                controller.add_animation(f"walk_{direction}", Animation(frames, frame_duration=walk_duration))

            # Si profil 8 directions demandé, on peuple les diagonales avec les directions composées
            if profile == cls.PROFILE_8DIR:
                for diag, card in cls.DIR_8_TO_4_FALLBACK.items():
                    controller.add_animation(f"idle_{diag}", controller.animations[f"idle_{card}"])
                    controller.add_animation(f"walk_{diag}", controller.animations[f"walk_{card}"])

        controller.set_animation("idle_down" if "idle_down" in controller.animations else "idle")
        return controller

    @classmethod
    def from_json(cls, json_path_or_dict: Union[str, dict]) -> "AnimationController":
        """
        Crée un AnimationController complet à partir d'un fichier ou d'un dictionnaire JSON.
        Exemple :
        {
            "image": "hero.png",
            "frame_width": 16,
            "frame_height": 16,
            "profile": "4dir",
            "animations": {
                "walk_down": {"row": 0, "frames": [0, 1, 2], "duration": 0.15, "loop": true}
            }
        }
        """
        if isinstance(json_path_or_dict, str):
            with open(json_path_or_dict, "r", encoding="utf-8") as f:
                data = json.load(f)
            base_dir = os.path.dirname(json_path_or_dict)
        else:
            data = json_path_or_dict
            base_dir = ""

        profile = data.get("profile", cls.PROFILE_4DIR)
        fw = data.get("frame_width", 16)
        fh = data.get("frame_height", 16)
        img_name = data.get("image")

        sheet_surface = None
        if img_name:
            full_img_path = os.path.join(base_dir, img_name) if base_dir else img_name
            if os.path.exists(full_img_path):
                sheet_surface = pygame.image.load(full_img_path).convert_alpha()
            elif AssetManager.has(img_name):
                sheet_surface = AssetManager.get(img_name)

        if sheet_surface and "animations" not in data:
            return cls.from_spritesheet_surface(sheet_surface, fw, fh, profile=profile)

        controller = cls(profile=profile)
        anims_data = data.get("animations", {})

        for anim_name, anim_info in anims_data.items():
            duration = anim_info.get("duration", 0.15)
            loop = anim_info.get("loop", True)
            flip_x = anim_info.get("flip_x", False)

            if "keys" in anim_info:
                frames = anim_info["keys"]
                controller.add_animation(anim_name, Animation(frames, frame_duration=duration, loop=loop))
            elif sheet_surface:
                row = anim_info.get("row", 0)
                frame_indices = anim_info.get("frames", [0])
                surfs = []
                for col in frame_indices:
                    f_surf = pygame.Surface((fw, fh), pygame.SRCALPHA)
                    f_surf.blit(sheet_surface, (0, 0), pygame.Rect(col * fw, row * fh, fw, fh))
                    if flip_x:
                        f_surf = pygame.transform.flip(f_surf, True, False)
                    surfs.append(f_surf)
                controller.add_animation(anim_name, Animation(surfs, frame_duration=duration, loop=loop))

        return controller

    @classmethod
    def auto(cls, sprite_name_or_key: str, profile: str = PROFILE_4DIR) -> "AnimationController":
        """
        Solution 'Zéro Configuration' :
        Génère ou résout automatiquement le contrôleur d'animation pour un nom de sprite donné :
        1. Si des frames nommées '{name}_{direction}_{frame}' existent déjà dans AssetManager, les assemble.
        2. Si un spritesheet quadrillé '{name}_{row}_{col}' existe, le transforme en animations selon le profil.
        3. Si une surface simple est enregistrée sous 'sprite_name_or_key', l'utilise avec animations directionnelles.
        4. Si aucune texture n'existe, génère un sprite dynamique avec indicateur visuel de direction (ne crashe jamais !).
        """
        controller = cls(profile=profile)

        # 1. Vérifier si des frames individuelles existent (ex: 'player_down_0')
        has_directional_keys = any(
            AssetManager.has(f"{sprite_name_or_key}_down_{i}") for i in range(2)
        )
        if has_directional_keys:
            for direction in ("down", "up", "left", "right"):
                walk_keys = [
                    f"{sprite_name_or_key}_{direction}_{i}"
                    for i in range(4)
                    if AssetManager.has(f"{sprite_name_or_key}_{direction}_{i}")
                ]
                if not walk_keys:
                    walk_keys = [f"{sprite_name_or_key}_{direction}_0"]

                controller.add_animation(f"idle_{direction}", Animation([walk_keys[0]], frame_duration=0.8))
                controller.add_animation(f"walk_{direction}", Animation(walk_keys, frame_duration=0.18))

            if profile == cls.PROFILE_8DIR:
                for diag, card in cls.DIR_8_TO_4_FALLBACK.items():
                    controller.add_animation(f"idle_{diag}", controller.animations[f"idle_{card}"])
                    controller.add_animation(f"walk_{diag}", controller.animations[f"walk_{card}"])

            controller.set_animation("idle_down")
            return controller

        # 2. Vérifier si la surface globale existe dans AssetManager
        if AssetManager.has(sprite_name_or_key):
            surf = AssetManager.get(sprite_name_or_key)
            w, h = surf.get_size()
            # Si c'est une planche (plus grand que 16x16 et divisible par 16)
            if w > 16 or h > 16:
                return cls.from_spritesheet_surface(surf, 16, 16, profile=profile)
            else:
                # Surface unique -> idle et walk avec cette même surface
                for direction in ("down", "up", "left", "right"):
                    controller.add_animation(f"idle_{direction}", Animation([surf], frame_duration=1.0))
                    controller.add_animation(f"walk_{direction}", Animation([surf], frame_duration=1.0))
                controller.set_animation("idle_down")
                return controller

        # 3. Fallback élégant : génération procédurale d'un personnage pixel art de test avec direction
        for direction in ("down", "up", "left", "right"):
            frames = []
            for frame_idx in (0, 1):
                s = pygame.Surface((16, 16), pygame.SRCALPHA)
                # Corps
                pygame.draw.rect(s, (80, 120, 200), (4, 4, 8, 8), border_radius=2)
                pygame.draw.rect(s, (40, 60, 120), (4, 4, 8, 8), 1, border_radius=2)
                # Tête
                pygame.draw.circle(s, (230, 190, 150), (8, 5), 3)

                # Yeux / regard selon direction
                if direction == "down":
                    s.set_at((7, 5), (20, 20, 30))
                    s.set_at((9, 5), (20, 20, 30))
                elif direction == "up":
                    # Cheveux vus de dos
                    pygame.draw.circle(s, (100, 60, 30), (8, 4), 3)
                elif direction == "left":
                    s.set_at((6, 5), (20, 20, 30))
                elif direction == "right":
                    s.set_at((10, 5), (20, 20, 30))

                # Jambes avec oscillation de marche
                leg_offset = 1 if frame_idx == 1 else -1
                if direction in ("down", "up"):
                    s.set_at((6, 13 + leg_offset), (30, 30, 40))
                    s.set_at((9, 13 - leg_offset), (30, 30, 40))
                else:
                    s.set_at((7 + leg_offset, 13), (30, 30, 40))
                    s.set_at((7 - leg_offset, 14), (30, 30, 40))

                frames.append(s)

            controller.add_animation(f"idle_{direction}", Animation([frames[0]], frame_duration=0.8))
            controller.add_animation(f"walk_{direction}", Animation(frames, frame_duration=0.18))

        if profile == cls.PROFILE_8DIR:
            for diag, card in cls.DIR_8_TO_4_FALLBACK.items():
                controller.add_animation(f"idle_{diag}", controller.animations[f"idle_{card}"])
                controller.add_animation(f"walk_{diag}", controller.animations[f"walk_{card}"])

        controller.set_animation("idle_down")
        return controller
