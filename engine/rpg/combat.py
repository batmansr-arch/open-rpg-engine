import pygame
import math
from ..graphics.pixel_assets import AssetManager
from ..graphics.pixel_font import PixelFont

class DamageText:
    """Nombre flottant de dégâts en pixel art."""
    def __init__(self, x: float, y: float, damage: int, color: tuple = (255, 60, 60)):
        self.x = x
        self.y = y
        self.text = str(damage)
        self.color = color
        self.lifetime = 0.65
        self.initial_lifetime = 0.65

    def update(self, dt: float) -> bool:
        self.y -= 22 * dt
        self.lifetime -= dt
        return self.lifetime > 0

    def render(self, surface: pygame.Surface, camera):
        screen_x, screen_y = camera.apply_point((self.x, self.y))
        PixelFont.draw_text(surface, self.text, screen_x, screen_y, size=12, color=self.color)


class MeleeSlash:
    """Arc tranchant d'épée orienté selon la visée."""
    def __init__(
        self,
        origin: pygame.Vector2,
        aim_dir: pygame.Vector2,
        damage: int = 20,
        reach: float = 22.0,
        duration: float = 0.14,
        slash_sprite_key: str = "fx_slash"
    ):
        self.origin = origin
        self.aim_dir = aim_dir.normalize() if aim_dir.length_squared() > 0 else pygame.Vector2(0, 1)
        self.damage = damage
        self.reach = reach
        self.duration = duration
        self.initial_duration = duration
        self.slash_sprite_key = slash_sprite_key
        self.hit_entities = set()

        center_x = self.origin.x + self.aim_dir.x * (self.reach * 0.7)
        center_y = self.origin.y + self.aim_dir.y * (self.reach * 0.7)
        self.hitbox = pygame.Rect(center_x - self.reach / 2, center_y - self.reach / 2, self.reach, self.reach)

    def update(self, dt: float, current_pos: pygame.Vector2) -> bool:
        self.origin = current_pos
        center_x = self.origin.x + self.aim_dir.x * (self.reach * 0.7)
        center_y = self.origin.y + self.aim_dir.y * (self.reach * 0.7)
        self.hitbox.center = (int(center_x), int(center_y))

        self.duration -= dt
        return self.duration > 0

    def check_hit(self, target_rect: pygame.Rect) -> bool:
        return self.hitbox.colliderect(target_rect)

    def render(self, surface: pygame.Surface, camera):
        screen_box = camera.apply(self.hitbox)
        slash_sprite = AssetManager.get(self.slash_sprite_key)

        angle = math.degrees(math.atan2(-self.aim_dir.y, self.aim_dir.x)) - 45
        rotated = pygame.transform.rotate(slash_sprite, angle)
        rot_rect = rotated.get_rect(center=screen_box.center)
        surface.blit(rotated, rot_rect.topleft)


class Projectile:
    """Sort magique ou flèche balistique."""
    def __init__(
        self,
        x: float,
        y: float,
        direction: pygame.Vector2,
        speed: float = 180.0,
        damage: int = 25,
        sprite_key: str = "fx_fireball",
        is_hostile: bool = False,
        max_range: float = 240.0
    ):
        self.pos = pygame.Vector2(x, y)
        self.direction = direction.normalize() if direction.length_squared() > 0 else pygame.Vector2(1, 0)
        self.speed = speed
        self.damage = damage
        self.sprite_key = sprite_key
        self.is_hostile = is_hostile
        self.max_range = max_range
        self.distance_traveled = 0.0
        self.rect = pygame.Rect(x - 4, y - 4, 8, 8)

    def update(self, dt: float, solid_obstacles: list[pygame.Rect]) -> bool:
        step = self.speed * dt
        self.pos += self.direction * step
        self.distance_traveled += step
        self.rect.center = (int(self.pos.x), int(self.pos.y))

        if self.distance_traveled >= self.max_range:
            return False

        for obs in solid_obstacles:
            if self.rect.colliderect(obs):
                return False

        return True

    def render(self, surface: pygame.Surface, camera):
        screen_pos = camera.apply(self.rect)
        sprite = AssetManager.get(self.sprite_key)
        surface.blit(sprite, (screen_pos.centerx - sprite.get_width() // 2, screen_pos.centery - sprite.get_height() // 2))
