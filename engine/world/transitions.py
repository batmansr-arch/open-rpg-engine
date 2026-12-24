import pygame
import math
from typing import Optional, Tuple
from ..graphics.pixel_assets import AssetManager

class TransitionTrigger:
    """
    Zone de téléportation ou de passage entre différentes cartes du monde.
    Prend en charge les verrouillages (ex: nécessite une clé spécifique).
    """
    def __init__(
        self,
        rect: pygame.Rect,
        target_map_id: str,
        target_spawn: tuple[int, int],
        required_item_id: str = None,
        lock_message: str = "Cette porte est fermee a cle."
    ):
        self.rect = rect
        self.target_map_id = target_map_id
        self.target_spawn = target_spawn
        self.required_item_id = required_item_id
        self.lock_message = lock_message

    def can_pass(self, player) -> bool:
        if not self.required_item_id:
            return True
        return player.inventory.has_item(self.required_item_id)


class ChestObject:
    """Coffre ou réceptacle interactif sur la carte avec sprites personnalisables."""
    def __init__(
        self,
        chest_id: str,
        x: int,
        y: int,
        item=None,
        gold: int = 0,
        is_open: bool = False,
        closed_sprite: str = "tile_chest_closed",
        open_sprite: str = "tile_chest_open"
    ):
        self.id = chest_id
        self.rect = pygame.Rect(x, y, 16, 16)
        self.item = item
        self.gold = gold
        self.is_open = is_open
        self.closed_sprite = closed_sprite
        self.open_sprite = open_sprite

    def open(self, player) -> tuple[bool, str]:
        if self.is_open:
            return False, "Le coffre est deja vide."

        self.is_open = True
        msg_parts = []
        if self.item:
            player.inventory.add_item(self.item)
            msg_parts.append(f"{self.item.name}")
        if self.gold > 0:
            player.gold += self.gold
            msg_parts.append(f"{self.gold} or")

        reward_str = " & ".join(msg_parts) if msg_parts else "Rien"
        return True, f"Coffre ouvert : Obtenu {reward_str} !"

    def render(self, surface: pygame.Surface, camera):
        screen_pos = camera.apply(self.rect)
        sprite_key = self.open_sprite if self.is_open else self.closed_sprite
        surface.blit(AssetManager.get(sprite_key), screen_pos.topleft)


class PickupItem:
    """
    Objet ramassable au sol dans le monde (item drop).
    Comporte une légère oscillation flottante rétro, et peut être collecté au contact
    ou via la touche d'interaction [E].
    """
    def __init__(
        self,
        item,
        x: float,
        y: float,
        quantity: int = 1,
        auto_pickup: bool = True
    ):
        self.item = item
        self.x = float(x)
        self.y = float(y)
        self.quantity = quantity
        self.auto_pickup = auto_pickup
        self.rect = pygame.Rect(int(x), int(y), 12, 12)
        self.timer = 0.0
        self.is_collected = False

    def update(self, dt: float):
        self.timer += dt * 3.5

    def check_pickup(self, player) -> bool:
        if self.is_collected:
            return False

        if self.rect.colliderect(player.rect):
            if player.inventory.add_item(self.item, self.quantity):
                self.is_collected = True
                return True
        return False

    def render(self, surface: pygame.Surface, camera):
        if self.is_collected:
            return

        # Flottement vertical de 2 pixels
        bounce_y = int(math.sin(self.timer) * 2)
        screen_pos = camera.apply_point((self.x, self.y + bounce_y))

        # Ombre au sol
        shadow_rect = pygame.Rect(screen_pos[0] + 1, screen_pos[1] + 10 - bounce_y, 10, 3)
        pygame.draw.ellipse(surface, (20, 20, 25, 120), shadow_rect)

        # Sprite de l'objet
        icon = AssetManager.get(self.item.sprite_key)
        surface.blit(pygame.transform.scale(icon, (12, 12)), screen_pos)
