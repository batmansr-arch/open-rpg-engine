import pygame
from typing import Optional, Union, List, Tuple
from .entity import Entity
from ..graphics.animation import AnimationController, Animation

class Character(Entity):
    """
    Entité mobile RPG universelle :
    - Hitbox indépendante du sprite configurable au pixel près.
    - Physique de déplacement avec glissement fluide le long des obstacles.
    - Contrôleur d'animations automatique (idle/walk selon déplacements et directions).
    - Support natif des collisions accélérées via Tilemap spatiale ou listes de rects.
    - Création simplifiée en une ligne : `Character(x, y, sprite="hero")`.
    """
    def __init__(
        self,
        x: float,
        y: float,
        width: int = 16,
        height: int = 16,
        speed: float = 85.0,
        sprite: Optional[str] = None,
        animator: Optional[AnimationController] = None,
        hitbox_size: Optional[Tuple[int, int]] = None,
        hitbox_offset: Optional[Tuple[int, int]] = None,
        tags: Optional[List[str]] = None
    ):
        super().__init__(x, y, width, height, tags=tags)
        self.speed = speed
        self.velocity = pygame.Vector2(0, 0)
        self.facing_direction = "down"

        # Résolution automatique du contrôleur d'animation si non fourni
        if animator is not None:
            self.animator = animator
        else:
            sprite_name = sprite or "character"
            self.animator = AnimationController.auto(sprite_name)

        # Hitbox indépendante du sprite (par défaut : pieds du personnage)
        if hitbox_offset is not None:
            self.collision_offset_x = hitbox_offset[0]
            self.collision_offset_y = hitbox_offset[1]
        else:
            self.collision_offset_x = 2
            self.collision_offset_y = max(4, height - 8)

        if hitbox_size is not None:
            hitbox_w = hitbox_size[0]
            hitbox_h = hitbox_size[1]
        else:
            hitbox_w = max(4, width - 4)
            hitbox_h = 8

        self.collision_rect = pygame.Rect(
            int(x + self.collision_offset_x),
            int(y + self.collision_offset_y),
            hitbox_w,
            hitbox_h
        )

        self.invincibility_timer = 0.0

    def set_hitbox(self, width: int, height: int, offset_x: int, offset_y: int):
        """Permet de reconfigurer dynamiquement la hitbox physique."""
        self.collision_offset_x = offset_x
        self.collision_offset_y = offset_y
        self.collision_rect.size = (width, height)
        self.sync_collision_rect()

    def sync_collision_rect(self):
        self.collision_rect.x = int(round(self.pos.x)) + self.collision_offset_x
        self.collision_rect.y = int(round(self.pos.y)) + self.collision_offset_y
        self.rect.topleft = (int(round(self.pos.x)), int(round(self.pos.y)))

    def move_with_collision(self, dt: float, obstacles_or_tilemap: Union[list, any]):
        """
        Déplacement physique avec glissement indépendant sur les axes X et Y.
        Prend en charge une `Tilemap` (requête spatiale O(1) ultra-rapide)
        ou une liste de `pygame.Rect`.
        """
        # Récupération optimisée des obstacles
        if hasattr(obstacles_or_tilemap, "get_nearby_solid_rects"):
            obstacles = obstacles_or_tilemap.get_nearby_solid_rects(self.collision_rect, padding_tiles=1)
        elif isinstance(obstacles_or_tilemap, list):
            obstacles = obstacles_or_tilemap
        else:
            obstacles = []

        if self.velocity.length_squared() > 0:
            vel = self.velocity.normalize() * (self.speed * dt)

            # Mise à jour de la direction
            if abs(vel.x) > abs(vel.y):
                self.facing_direction = "right" if vel.x > 0 else "left"
            else:
                self.facing_direction = "down" if vel.y > 0 else "up"

            # 1. Déplacement horizontal (Axe X)
            self.pos.x += vel.x
            self.sync_collision_rect()
            for obs in obstacles:
                if self.collision_rect.colliderect(obs):
                    if vel.x > 0:
                        self.collision_rect.right = obs.left
                    elif vel.x < 0:
                        self.collision_rect.left = obs.right
                    self.pos.x = self.collision_rect.x - self.collision_offset_x

            # 2. Déplacement vertical (Axe Y)
            self.pos.y += vel.y
            self.sync_collision_rect()
            for obs in obstacles:
                if self.collision_rect.colliderect(obs):
                    if vel.y > 0:
                        self.collision_rect.bottom = obs.top
                    elif vel.y < 0:
                        self.collision_rect.top = obs.bottom
                    self.pos.y = self.collision_rect.y - self.collision_offset_y

            self.sync_collision_rect()

            # Animation de marche
            walk_key = f"walk_{self.facing_direction}"
            if self.animator.has_animation(walk_key):
                self.animator.set_animation(walk_key)
            elif self.animator.has_animation("walk"):
                self.animator.set_animation("walk")
        else:
            # Animation d'arrêt (idle)
            idle_key = f"idle_{self.facing_direction}"
            if self.animator.has_animation(idle_key):
                self.animator.set_animation(idle_key)
            elif self.animator.has_animation("idle"):
                self.animator.set_animation("idle")

        self.animator.update(dt)
        if self.invincibility_timer > 0:
            self.invincibility_timer -= dt

    def render(self, surface: pygame.Surface, camera):
        # Clignotement en cas d'invincibilité après dégâts
        if self.invincibility_timer > 0 and int(self.invincibility_timer * 15) % 2 == 0:
            return

        screen_pos = camera.apply(self.rect)
        frame = self.animator.get_current_frame()
        surface.blit(frame, screen_pos.topleft)
