import pygame
import random

class Camera:
    """
    Caméra 2D adaptée aux résolutions pixel art.
    Gère le suivi fluide de cibles (lerp), le verrouillage aux bordures de la map,
    et les secousses d'écran (screen shake) avec décroissance.
    """
    def __init__(self, viewport_width: int, viewport_height: int):
        self.width = viewport_width
        self.height = viewport_height
        self.x = 0.0
        self.y = 0.0
        self.target_x = 0.0
        self.target_y = 0.0
        self.smoothness = 0.15  # Vitesse de lerp (0 = instantané, plus haut = plus doux)

        # Limites du monde
        self.world_bounds: pygame.Rect = None

        # Screen Shake
        self.shake_timer = 0.0
        self.shake_magnitude = 0.0
        self.shake_offset_x = 0
        self.shake_offset_y = 0

    def set_bounds(self, width: int, height: int):
        """Définit la zone rectangulaire maximale explorable par la caméra."""
        self.world_bounds = pygame.Rect(0, 0, width, height)

    def follow(self, target_rect: pygame.Rect, instant: bool = False):
        """Centre la caméra sur une cible."""
        self.target_x = target_rect.centerx - (self.width // 2)
        self.target_y = target_rect.centery - (self.height // 2)

        if instant:
            self.x = self.target_x
            self.y = self.target_y

    def add_shake(self, magnitude: float = 4.0, duration: float = 0.15):
        """Déclenche une secousse d'écran."""
        self.shake_magnitude = max(self.shake_magnitude, magnitude)
        self.shake_timer = max(self.shake_timer, duration)

    def update(self, dt: float):
        # Interpolation fluide vers la cible
        self.x += (self.target_x - self.x) * (1.0 - (1.0 - self.smoothness) ** (dt * 60))
        self.y += (self.target_y - self.y) * (1.0 - (1.0 - self.smoothness) ** (dt * 60))

        # Clamp dans les limites de la map
        if self.world_bounds:
            max_x = max(0, self.world_bounds.width - self.width)
            max_y = max(0, self.world_bounds.height - self.height)
            self.x = max(0.0, min(self.x, float(max_x)))
            self.y = max(0.0, min(self.y, float(max_y)))

        # Calcul du shake
        if self.shake_timer > 0:
            self.shake_timer -= dt
            mag = int(self.shake_magnitude)
            if mag > 0:
                self.shake_offset_x = random.randint(-mag, mag)
                self.shake_offset_y = random.randint(-mag, mag)
            else:
                self.shake_offset_x = 0
                self.shake_offset_y = 0
        else:
            self.shake_magnitude = 0.0
            self.shake_offset_x = 0
            self.shake_offset_y = 0

    @property
    def offset_x(self) -> int:
        return int(round(self.x)) + self.shake_offset_x

    @property
    def offset_y(self) -> int:
        return int(round(self.y)) + self.shake_offset_y

    def apply(self, rect: pygame.Rect) -> pygame.Rect:
        """Applique l'offset de caméra à un rectangle pour affichage à l'écran."""
        return rect.move(-self.offset_x, -self.offset_y)

    def apply_point(self, point: tuple[float, float]) -> tuple[int, int]:
        return (int(point[0] - self.offset_x), int(point[1] - self.offset_y))

    def screen_to_world(self, screen_pos: tuple[int, int]) -> tuple[int, int]:
        """Convertit des coordonnées écran en coordonnées monde."""
        return (screen_pos[0] + self.offset_x, screen_pos[1] + self.offset_y)

    def get_viewport_rect(self) -> pygame.Rect:
        """Renvoie la zone rectangulaire actuellement visible dans le monde."""
        return pygame.Rect(self.offset_x, self.offset_y, self.width, self.height)
