import pygame

class PixelFont:
    """
    Rendu de texte pixel art net et lisible à basse résolution.
    Prend en charge une police bitmap intégrée ou un rendu Pygame sans antialiasing.
    """
    _font_cache: dict[int, pygame.font.Font] = {}

    @classmethod
    def get_font(cls, size: int = 14) -> pygame.font.Font:
        if size not in cls._font_cache:
            # Police système par défaut rendue sans lissage (aliased) pour le look rétro
            font = pygame.font.SysFont("consolas", size, bold=True)
            cls._font_cache[size] = font
        return cls._font_cache[size]

    @classmethod
    def render(cls, text: str, size: int = 14, color: tuple = (255, 255, 255), shadow: bool = True, shadow_color: tuple = (20, 20, 25)) -> pygame.Surface:
        """
        Rend un texte avec une ombre portée pixel pour une lisibilité parfaite sur n'importe quel décor.
        """
        font = cls.get_font(size)
        text_surf = font.render(text, False, color)

        if not shadow:
            return text_surf

        w, h = text_surf.get_width() + 1, text_surf.get_height() + 1
        combined = pygame.Surface((w, h), pygame.SRCALPHA)

        shadow_surf = font.render(text, False, shadow_color)
        combined.blit(shadow_surf, (1, 1))
        combined.blit(text_surf, (0, 0))
        return combined

    @classmethod
    def draw_text(cls, surface: pygame.Surface, text: str, x: int, y: int, size: int = 14, color: tuple = (255, 255, 255), shadow: bool = True, shadow_color: tuple = (20, 20, 25)):
        rendered = cls.render(text, size=size, color=color, shadow=shadow, shadow_color=shadow_color)
        surface.blit(rendered, (x, y))
        return rendered.get_width(), rendered.get_height()
