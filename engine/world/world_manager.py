import pygame
from typing import Optional, Dict, Any, Tuple
from .tilemap import Tilemap
from .weather import WeatherSystem
from ..camera import Camera

class WorldManager:
    """
    Gestionnaire universel de monde et de cartes RPG pour Open RPG Engine :
    - Enregistrement et chargement facile de plusieurs cartes (Tiled JSON ou Tilemap).
    - Gestion automatique des transitions entre cartes et du repositionnement du joueur.
    - Synchronisation automatique avec la caméra, la météo et l'EventBus.
    - Évite au développeur de recoder manuellement la logique de bascule de scène/monde.
    """
    def __init__(self, camera: Camera, weather: Optional[WeatherSystem] = None, event_bus=None):
        self.camera = camera
        self.weather = weather
        self.event_bus = event_bus

        self.maps: Dict[str, dict] = {}
        self.current_map_id: Optional[str] = None
        self.current_tilemap: Optional[Tilemap] = None

        self.npcs = []
        self.chests = []
        self.enemies = []
        self.transitions = []
        self.pickups = []

    def register_map(
        self,
        map_id: str,
        tilemap_or_path: Any,
        weather: str = "none",
        npcs: list = None,
        chests: list = None,
        enemies: list = None,
        transitions: list = None,
        custom_data: dict = None
    ):
        """Enregistre une carte dans le monde."""
        self.maps[map_id] = {
            "tilemap_source": tilemap_or_path,
            "weather": weather,
            "npcs": npcs or [],
            "chests": chests or [],
            "enemies": enemies or [],
            "transitions": transitions or [],
            "custom_data": custom_data or {}
        }

    def change_map(self, map_id: str, player, spawn_pos: Optional[Tuple[int, int]] = None):
        """
        Bascule vers une nouvelle carte :
        - Charge la carte (si pas encore en cache)
        - Repositionne le joueur et recalibre la caméra
        - Met à jour la météo et notifie l'EventBus
        """
        if map_id not in self.maps:
            print(f"[WorldManager] Avertissement: Carte '{map_id}' non enregistrée.")
            return

        m_info = self.maps[map_id]

        # Résolution de la Tilemap (instance ou chemin)
        if isinstance(m_info["tilemap_source"], Tilemap):
            self.current_tilemap = m_info["tilemap_source"]
        elif isinstance(m_info["tilemap_source"], str):
            self.current_tilemap = Tilemap.from_tiled_json(m_info["tilemap_source"])
            m_info["tilemap_source"] = self.current_tilemap
        else:
            self.current_tilemap = m_info["tilemap_source"]

        self.current_map_id = map_id

        # Extraction automatique si non spécifié manuellement
        self.transitions = m_info["transitions"] or self.current_tilemap.extract_transitions()
        self.chests = m_info["chests"] or self.current_tilemap.extract_chests()
        self.npcs = m_info["npcs"]
        self.enemies = m_info["enemies"]

        # Météo
        if self.weather:
            self.weather.set_weather(m_info["weather"])

        # Caméra
        self.camera.set_bounds(self.current_tilemap.pixel_width, self.current_tilemap.pixel_height)

        # Positionnement joueur
        target_pos = spawn_pos or self.current_tilemap.get_spawn_point()
        player.pos = pygame.Vector2(target_pos)
        player.sync_collision_rect()
        self.camera.follow(player.rect, instant=True)

        # Notification EventBus (pour validation des quêtes de visite)
        if self.event_bus:
            self.event_bus.emit("area_entered", map_id=map_id)

    def check_transitions(self, player) -> Optional[dict]:
        """Vérifie si le joueur marche sur un déclencheur de téléportation."""
        for tr in self.transitions:
            if player.collision_rect.colliderect(tr.rect):
                if tr.can_pass(player):
                    return {
                        "target_map": tr.target_map_id,
                        "target_spawn": tr.target_spawn,
                        "success": True
                    }
                else:
                    return {
                        "success": False,
                        "message": tr.lock_message
                    }
        return None

    def update(self, dt: float):
        if self.current_tilemap:
            self.current_tilemap.update(dt)
        if self.weather:
            self.weather.update(dt)

        for p in self.pickups:
            p.update(dt)

    def render_background(self, surface: pygame.Surface):
        if self.current_tilemap:
            self.current_tilemap.render_ground(surface, self.camera)
        for c in self.chests:
            c.render(surface, self.camera)
        for p in self.pickups:
            p.render(surface, self.camera)

    def render_foreground(self, surface: pygame.Surface):
        if self.current_tilemap:
            self.current_tilemap.render_fringe(surface, self.camera)
        if self.weather:
            self.weather.render(surface)
