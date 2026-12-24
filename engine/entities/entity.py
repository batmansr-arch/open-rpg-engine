import pygame

class Entity:
    """
    Entité de base du monde 2D.
    Dispose d'une position, d'un rectangle d'affichage, et d'un ordre de tri en Z (depth)
    basé sur l'axe Y pour un rendu en perspective 2D top-down naturel.
    """
    def __init__(self, x: float, y: float, width: int = 16, height: int = 16, tags: list[str] = None):
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(int(x), int(y), width, height)
        self.tags = set(tags or [])
        self.is_active = True

    @property
    def depth(self) -> float:
        """Les entités plus bas sur l'écran (Y plus grand) sont dessinées au premier plan."""
        return self.rect.bottom

    def update(self, dt: float):
        pass

    def render(self, surface: pygame.Surface, camera):
        pass
