import pygame
import json
import os
import logging
from typing import Optional, Union, Any
from ..graphics.pixel_assets import AssetManager

logger = logging.getLogger("OpenRPG.Tilemap")
TILE_SIZE = 16

class TileLayer:
    """Couche de tuiles 2D (ex: sol, détails, obstacles, toits)."""
    def __init__(self, width_tiles: int, height_tiles: int):
        self.width = width_tiles
        self.height = height_tiles
        self.data: list[list[str]] = [["" for _ in range(width_tiles)] for _ in range(height_tiles)]

    def set_tile(self, x: int, y: int, tile_key: str):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.data[y][x] = tile_key or ""

    def get_tile(self, x: int, y: int) -> str:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.data[y][x]
        return ""


class Tilemap:
    """
    Système universel de cartes en tuiles (Tilemap) :
    - Format natif multi-couches : ground, detail, solid, fringe (au-dessus du joueur).
    - Importateur complet Tiled Map Editor (fichiers JSON .json / .tmj).
    - Gestion des tilesets, firstgid, couches, propriétés, objets et tuiles animées.
    - Indexation spatiale O(1) pour détection de collisions ultra-rapide sur grandes cartes.
    - Rendu optimisé avec culling de visibilité caméra (viewport culling).
    - Création facile via Tiled JSON, grilles ASCII ou matrices.
    """
    def __init__(self, map_id: str, width_tiles: int, height_tiles: int, tile_size: int = TILE_SIZE):
        self.id = map_id
        self.width_tiles = width_tiles
        self.height_tiles = height_tiles
        self.tile_size = tile_size

        self.pixel_width = width_tiles * tile_size
        self.pixel_height = height_tiles * tile_size

        # Couches standard de tuiles
        self.ground = TileLayer(width_tiles, height_tiles)
        self.detail = TileLayer(width_tiles, height_tiles)
        self.solid = TileLayer(width_tiles, height_tiles)
        self.fringe = TileLayer(width_tiles, height_tiles)

        # Couches additionnelles personnalisées
        self.extra_layers: dict[str, TileLayer] = {}

        # Collisions : liste classique (rétrocompatibilité) + Grille spatiale O(1)
        self.solid_rects: list[pygame.Rect] = []
        self._solid_grid: dict[tuple[int, int], pygame.Rect] = {}

        # Tuiles animées
        self.animated_tiles: dict[str, dict] = {}

        # Objets de carte extraits (points de spawn, PNJ, coffres, transitions, etc.)
        self.objects: list[dict] = []
        self.properties: dict[str, Any] = {}

    def register_animated_tile(self, base_key: str, frame_keys: list[str], frame_duration: float = 0.30):
        """Enregistre une tuile animée dynamique (ex: eau, lave, flambeaux, cascade)."""
        self.animated_tiles[base_key] = {
            "frames": frame_keys,
            "duration": frame_duration,
            "timer": 0.0,
            "index": 0
        }

    def build_collision_cache(self):
        """
        Calcule les rectangles de collision à partir de la couche solide et
        construit la grille spatiale indexée par tuile pour des requêtes de collision en O(1).
        """
        self.solid_rects.clear()
        self._solid_grid.clear()

        for y in range(self.height_tiles):
            for x in range(self.width_tiles):
                tile = self.solid.get_tile(x, y)
                if tile:
                    r = pygame.Rect(x * self.tile_size, y * self.tile_size, self.tile_size, self.tile_size)
                    self.solid_rects.append(r)
                    self._solid_grid[(x, y)] = r

    def get_nearby_solid_rects(self, query_rect: pygame.Rect, padding_tiles: int = 1) -> list[pygame.Rect]:
        """
        Optimisation critique : renvoie UNIQUEMENT les rectangles solides immédiatement
        adjacents au rectangle cible, évitant de tester des milliers de tuiles à chaque frame.
        """
        min_tx = max(0, int((query_rect.left // self.tile_size) - padding_tiles))
        max_tx = min(self.width_tiles - 1, int((query_rect.right // self.tile_size) + padding_tiles))
        min_ty = max(0, int((query_rect.top // self.tile_size) - padding_tiles))
        max_ty = min(self.height_tiles - 1, int((query_rect.bottom // self.tile_size) + padding_tiles))

        nearby = []
        for ty in range(min_ty, max_ty + 1):
            for tx in range(min_tx, max_tx + 1):
                r = self._solid_grid.get((tx, ty))
                if r:
                    nearby.append(r)
        return nearby

    def is_solid(self, x_pixel: float, y_pixel: float) -> bool:
        tx = int(x_pixel // self.tile_size)
        ty = int(y_pixel // self.tile_size)
        return (tx, ty) in self._solid_grid

    def update(self, dt: float):
        """Met à jour le timer des tuiles animées."""
        for anim in self.animated_tiles.values():
            anim["timer"] += dt
            if anim["timer"] >= anim["duration"]:
                anim["timer"] -= anim["duration"]
                anim["index"] = (anim["index"] + 1) % len(anim["frames"])

    def _resolve_tile_sprite(self, tile_key: str) -> pygame.Surface:
        if tile_key in self.animated_tiles:
            anim = self.animated_tiles[tile_key]
            current_frame_key = anim["frames"][anim["index"]]
            return AssetManager.get(current_frame_key, (self.tile_size, self.tile_size))
        return AssetManager.get(tile_key, (self.tile_size, self.tile_size))

    def render_ground(self, surface: pygame.Surface, camera):
        """Dessine les couches sol, détail et solides avec culling de visibilité caméra."""
        vp = camera.get_viewport_rect()
        start_x = max(0, vp.left // self.tile_size)
        end_x = min(self.width_tiles, (vp.right // self.tile_size) + 2)
        start_y = max(0, vp.top // self.tile_size)
        end_y = min(self.height_tiles, (vp.bottom // self.tile_size) + 2)

        cam_ox = camera.offset_x
        cam_oy = camera.offset_y
        ts = self.tile_size

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                screen_x = (x * ts) - cam_ox
                screen_y = (y * ts) - cam_oy

                # 1. Ground
                g = self.ground.get_tile(x, y)
                if g:
                    surface.blit(self._resolve_tile_sprite(g), (screen_x, screen_y))

                # 2. Detail
                d = self.detail.get_tile(x, y)
                if d:
                    surface.blit(self._resolve_tile_sprite(d), (screen_x, screen_y))

                # 3. Solid
                s = self.solid.get_tile(x, y)
                if s:
                    surface.blit(self._resolve_tile_sprite(s), (screen_x, screen_y))

    def render_fringe(self, surface: pygame.Surface, camera):
        """Dessine la couche supérieure (toits, canopées) au-dessus des personnages."""
        vp = camera.get_viewport_rect()
        start_x = max(0, vp.left // self.tile_size)
        end_x = min(self.width_tiles, (vp.right // self.tile_size) + 2)
        start_y = max(0, vp.top // self.tile_size)
        end_y = min(self.height_tiles, (vp.bottom // self.tile_size) + 2)

        cam_ox = camera.offset_x
        cam_oy = camera.offset_y
        ts = self.tile_size

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                f = self.fringe.get_tile(x, y)
                if f:
                    screen_x = (x * ts) - cam_ox
                    screen_y = (y * ts) - cam_oy
                    surface.blit(self._resolve_tile_sprite(f), (screen_x, screen_y))

    # --- EXTRACTION DES OBJETS DU MONDE ---

    def get_spawn_point(self, default: tuple[int, int] = (80, 110)) -> tuple[int, int]:
        """Recherche un point de spawn de joueur défini dans la carte."""
        for obj in self.objects:
            obj_type = obj.get("type", "").lower()
            obj_name = obj.get("name", "").lower()
            if obj_type in ("spawn", "player_spawn", "player") or obj_name in ("spawn", "player_spawn", "start"):
                return (int(obj.get("x", default[0])), int(obj.get("y", default[1])))
        return default

    def extract_transitions(self) -> list:
        """Instancie automatiquement les TransitionTrigger depuis les objets Tiled."""
        from .transitions import TransitionTrigger
        triggers = []
        for obj in self.objects:
            obj_type = obj.get("type", "").lower()
            if obj_type in ("transition", "portal", "door"):
                props = obj.get("properties", {})
                target_map = props.get("target_map") or props.get("map")
                spawn_str = props.get("target_spawn") or props.get("spawn") or "80,110"
                if isinstance(spawn_str, str) and "," in spawn_str:
                    parts = spawn_str.split(",")
                    target_spawn = (int(parts[0].strip()), int(parts[1].strip()))
                else:
                    target_spawn = (props.get("spawn_x", 80), props.get("spawn_y", 110))

                req_item = props.get("required_item")
                lock_msg = props.get("lock_message", "Cette porte est fermee a cle.")

                rect = pygame.Rect(
                    int(obj.get("x", 0)),
                    int(obj.get("y", 0)),
                    max(16, int(obj.get("width", 16))),
                    max(16, int(obj.get("height", 16)))
                )
                triggers.append(TransitionTrigger(
                    rect=rect,
                    target_map_id=target_map,
                    target_spawn=target_spawn,
                    required_item_id=req_item,
                    lock_message=lock_msg
                ))
        return triggers

    def extract_chests(self, items_lookup: dict = None) -> list:
        """Instancie automatiquement les ChestObject depuis les objets Tiled."""
        from .transitions import ChestObject
        chests = []
        for obj in self.objects:
            obj_type = obj.get("type", "").lower()
            if obj_type in ("chest", "coffre"):
                props = obj.get("properties", {})
                chest_id = obj.get("name") or f"chest_{int(obj.get('x', 0))}_{int(obj.get('y', 0))}"
                item_id = props.get("item")
                item = items_lookup.get(item_id) if (items_lookup and item_id) else None
                gold = int(props.get("gold", 0))

                chests.append(ChestObject(
                    chest_id=chest_id,
                    x=int(obj.get("x", 0)),
                    y=int(obj.get("y", 0)),
                    item=item,
                    gold=gold
                ))
        return chests

    # --- IMPORTATEUR TILED MAP EDITOR (JSON) ---

    @classmethod
    def from_tiled_json(cls, filepath_or_dict: Union[str, dict], tile_size: int = None) -> "Tilemap":
        """
        Charge une carte complète depuis un export JSON de Tiled Map Editor (.json / .tmj).
        Prend en charge :
        - Les tilesets intégrés et externes avec firstgid.
        - Le découpage automatique des planches de tilesets dans l'AssetManager.
        - Le mapping des calques de tuiles (ground, detail, solid, fringe) selon nom ou propriétés.
        - Les calques d'objets (objectgroup) : spawns, transitions, coffres, PNJ, collision boxes.
        - Les tuiles animées (animation de tuiles Tiled).
        - Les propriétés personnalisées globales et par calque/objet.
        """
        if isinstance(filepath_or_dict, str):
            with open(filepath_or_dict, "r", encoding="utf-8") as f:
                data = json.load(f)
            base_dir = os.path.dirname(filepath_or_dict)
            map_id = os.path.splitext(os.path.basename(filepath_or_dict))[0]
        else:
            data = filepath_or_dict
            base_dir = ""
            map_id = data.get("id", "tiled_map")

        w = data.get("width", 20)
        h = data.get("height", 15)
        tw = data.get("tilewidth", 16)
        th = data.get("tileheight", 16)
        actual_tile_size = tile_size or tw

        tmap = cls(map_id=map_id, width_tiles=w, height_tiles=h, tile_size=actual_tile_size)

        # 1. Traitement des tilesets
        gid_to_key: dict[int, str] = {}
        tilesets_data = data.get("tilesets", [])

        for ts in tilesets_data:
            firstgid = ts.get("firstgid", 1)

            # Si le tileset est externe (source .json / .tsj)
            if "source" in ts and "image" not in ts:
                source_path = os.path.join(base_dir, ts["source"]) if base_dir else ts["source"]
                if os.path.exists(source_path):
                    with open(source_path, "r", encoding="utf-8") as sf:
                        ext_ts = json.load(sf)
                        ext_ts["firstgid"] = firstgid
                        ts = ext_ts
                        base_dir_ts = os.path.dirname(source_path)
                else:
                    base_dir_ts = base_dir
            else:
                base_dir_ts = base_dir

            ts_tile_w = ts.get("tilewidth", tw)
            ts_tile_h = ts.get("tileheight", th)
            ts_margin = ts.get("margin", 0)
            ts_spacing = ts.get("spacing", 0)
            img_rel = ts.get("image")

            # Découpage du tileset image si présent
            if img_rel:
                img_path = os.path.join(base_dir_ts, img_rel) if base_dir_ts else img_rel
                if os.path.exists(img_path):
                    sheet_surf = pygame.image.load(img_path).convert_alpha()
                    sheet_w, sheet_h = sheet_surf.get_size()

                    cols = (sheet_w - ts_margin * 2 + ts_spacing) // (ts_tile_w + ts_spacing)
                    rows = (sheet_h - ts_margin * 2 + ts_spacing) // (ts_tile_h + ts_spacing)

                    local_id = 0
                    for r in range(rows):
                        for c in range(cols):
                            x_pos = ts_margin + c * (ts_tile_w + ts_spacing)
                            y_pos = ts_margin + r * (ts_tile_h + ts_spacing)
                            tile_surf = pygame.Surface((ts_tile_w, ts_tile_h), pygame.SRCALPHA)
                            tile_surf.blit(sheet_surf, (0, 0), pygame.Rect(x_pos, y_pos, ts_tile_w, ts_tile_h))

                            global_gid = firstgid + local_id
                            tile_key = f"__tiled_{map_id}_gid_{global_gid}"
                            AssetManager.register_surface(tile_key, tile_surf)
                            gid_to_key[global_gid] = tile_key
                            local_id += 1

            # Tuiles individuelles ou animations
            for t_info in ts.get("tiles", []):
                local_id = t_info.get("id", 0)
                global_gid = firstgid + local_id

                # Tuile animée déclarée dans Tiled
                if "animation" in t_info:
                    anim_frames = []
                    frame_dur = 0.20
                    for frame_desc in t_info["animation"]:
                        f_gid = firstgid + frame_desc["tileid"]
                        f_dur = frame_desc.get("duration", 200) / 1000.0
                        frame_dur = f_dur
                        anim_frames.append(gid_to_key.get(f_gid, f"__tiled_{map_id}_gid_{f_gid}"))

                    base_key = gid_to_key.get(global_gid, f"__tiled_{map_id}_gid_{global_gid}")
                    tmap.register_animated_tile(base_key, anim_frames, frame_duration=frame_dur)

        # 2. Traitement des calques (Layers)
        layers_data = data.get("layers", [])

        for layer in layers_data:
            layer_type = layer.get("type", "tilelayer")
            layer_name = layer.get("name", "").lower()
            visible = layer.get("visible", True)

            # Extraction des propriétés custom de layer
            raw_props = layer.get("properties", [])
            layer_props = {}
            if isinstance(raw_props, list):
                for p in raw_props:
                    if isinstance(p, dict) and "name" in p:
                        layer_props[p["name"]] = p.get("value")
            elif isinstance(raw_props, dict):
                layer_props = raw_props

            custom_role = layer_props.get("role") or layer_props.get("layer_type")

            if layer_type == "tilelayer" and visible:
                # Détermination de la cible (ground, detail, solid, fringe)
                if custom_role == "solid" or any(k in layer_name for k in ("solid", "collision", "wall", "mur", "obstacle")):
                    target_layer = tmap.solid
                elif custom_role == "fringe" or any(k in layer_name for k in ("fringe", "roof", "toit", "above", "canopy", "haut")):
                    target_layer = tmap.fringe
                elif custom_role == "detail" or any(k in layer_name for k in ("detail", "deco", "decor")):
                    target_layer = tmap.detail
                else:
                    # Premier calque sol, sinon détail
                    target_layer = tmap.ground

                raw_data = layer.get("data", [])
                for idx, raw_gid in enumerate(raw_data):
                    if raw_gid == 0:
                        continue
                    # Masquer les flags de rotation / flip de Tiled
                    clean_gid = raw_gid & 0x1FFFFFFF
                    tx = idx % w
                    ty = idx // w

                    tile_key = gid_to_key.get(clean_gid)
                    if not tile_key:
                        tile_key = f"__tiled_{map_id}_gid_{clean_gid}"

                    target_layer.set_tile(tx, ty, tile_key)

            elif layer_type == "objectgroup":
                # Calque d'objets (spawns, coffres, PNJ, etc.)
                for obj in layer.get("objects", []):
                    # Normalisation des propriétés d'objet
                    o_props = {}
                    raw_oprops = obj.get("properties", [])
                    if isinstance(raw_oprops, list):
                        for p in raw_oprops:
                            if isinstance(p, dict) and "name" in p:
                                o_props[p["name"]] = p.get("value")
                    elif isinstance(raw_oprops, dict):
                        o_props = raw_oprops

                    obj_info = dict(obj)
                    obj_info["properties"] = o_props

                    # Tiled : Pour les tuiles-objets (avec gid), l'origine Y est en bas de l'objet
                    if "gid" in obj and obj["gid"] != 0:
                        obj_info["y"] = obj.get("y", 0) - obj.get("height", 0)

                    tmap.objects.append(obj_info)

                    # Si l'objet est un rectangle de collision physique
                    obj_type = obj.get("type", "").lower()
                    if obj_type in ("collision", "solid") or layer_name in ("collisions", "solids"):
                        rect = pygame.Rect(
                            int(obj.get("x", 0)),
                            int(obj.get("y", 0)),
                            int(obj.get("width", 16)),
                            int(obj.get("height", 16))
                        )
                        tmap.solid_rects.append(rect)
                        # Ajout à la grille spatiale
                        tx_start = rect.left // tmap.tile_size
                        tx_end = rect.right // tmap.tile_size
                        ty_start = rect.top // tmap.tile_size
                        ty_end = rect.bottom // tmap.tile_size
                        for ty in range(ty_start, ty_end + 1):
                            for tx in range(tx_start, tx_end + 1):
                                tmap._solid_grid[(tx, ty)] = rect

        tmap.build_collision_cache()
        return tmap

    # --- MÉTHODES USINES CLASSIQUES (RÉTROCOMPATIBILITÉ) ---

    @classmethod
    def from_ascii(
        cls,
        map_id: str,
        layers: dict[str, list[str]],
        legend: dict[str, str],
        tile_size: int = TILE_SIZE
    ) -> "Tilemap":
        """Crée une Tilemap complète à partir de grilles ASCII simples."""
        first_layer = next(iter(layers.values()))
        height_tiles = len(first_layer)
        width_tiles = len(first_layer[0]) if height_tiles > 0 else 0

        tmap = cls(map_id, width_tiles, height_tiles, tile_size)

        for layer_name, ascii_rows in layers.items():
            target_layer = getattr(tmap, layer_name, None)
            if not target_layer or not isinstance(target_layer, TileLayer):
                continue

            if layer_name in legend and isinstance(legend[layer_name], dict):
                layer_legend = legend[layer_name]
            else:
                layer_legend = legend

            for y, row in enumerate(ascii_rows):
                for x, char in enumerate(row):
                    if layer_name in ("solid", "fringe", "detail") and char in (" ", ".") and layer_name not in legend:
                        continue

                    tile_key = layer_legend.get(char)
                    if tile_key and tile_key.lower() not in ("none", ""):
                        target_layer.set_tile(x, y, tile_key)

        tmap.build_collision_cache()
        return tmap

    @classmethod
    def from_matrices(
        cls,
        map_id: str,
        ground: list[list[str]],
        solid: list[list[str]] = None,
        detail: list[list[str]] = None,
        fringe: list[list[str]] = None,
        tile_size: int = TILE_SIZE
    ) -> "Tilemap":
        """Crée une Tilemap à partir de matrices 2D de clés de tuiles."""
        height_tiles = len(ground)
        width_tiles = len(ground[0]) if height_tiles > 0 else 0
        tmap = cls(map_id, width_tiles, height_tiles, tile_size)

        for y in range(height_tiles):
            for x in range(width_tiles):
                if ground and ground[y][x]:
                    tmap.ground.set_tile(x, y, ground[y][x])
                if solid and solid[y][x]:
                    tmap.solid.set_tile(x, y, solid[y][x])
                if detail and detail[y][x]:
                    tmap.detail.set_tile(x, y, detail[y][x])
                if fringe and fringe[y][x]:
                    tmap.fringe.set_tile(x, y, fringe[y][x])

        tmap.build_collision_cache()
        return tmap

    @classmethod
    def from_json(cls, filepath_or_dict: Union[str, dict], tile_size: int = TILE_SIZE) -> "Tilemap":
        """Charge une carte depuis un JSON (détecte automatiquement le format Tiled si applicable)."""
        if isinstance(filepath_or_dict, str):
            with open(filepath_or_dict, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = filepath_or_dict

        # Détection du format Tiled
        if "tilewidth" in data and "layers" in data and isinstance(data["layers"], list):
            return cls.from_tiled_json(filepath_or_dict, tile_size=tile_size)

        # Format propriétaire simple
        map_id = data.get("id", "map")
        w = data["width"]
        h = data["height"]
        ts = data.get("tile_size", tile_size)

        tmap = cls(map_id, w, h, ts)
        for layer_name in ("ground", "detail", "solid", "fringe"):
            if layer_name in data.get("layers", {}):
                layer_obj = getattr(tmap, layer_name)
                matrix = data["layers"][layer_name]
                for y in range(min(h, len(matrix))):
                    for x in range(min(w, len(matrix[y]))):
                        layer_obj.set_tile(x, y, matrix[y][x])

        tmap.build_collision_cache()
        return tmap

    def to_json(self, filepath: str = None) -> dict:
        """Exporte la carte au format JSON simple."""
        data = {
            "id": self.id,
            "width": self.width_tiles,
            "height": self.height_tiles,
            "tile_size": self.tile_size,
            "layers": {
                "ground": self.ground.data,
                "detail": self.detail.data,
                "solid": self.solid.data,
                "fringe": self.fringe.data
            }
        }
        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        return data
