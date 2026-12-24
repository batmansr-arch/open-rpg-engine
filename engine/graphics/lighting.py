import pygame
import math
import random

class LightSource:
    """Représente une source lumineuse ponctuelle (torche, projectile, lanterne)."""
    def __init__(self, x: float, y: float, radius: int = 48, color: tuple = (255, 200, 120), flicker: bool = True):
        self.x = x
        self.y = y
        self.base_radius = radius
        self.radius = radius
        self.color = color
        self.flicker = flicker
        self.flicker_timer = random.uniform(0, 10)

    def update(self, dt: float):
        if self.flicker:
            self.flicker_timer += dt * 8
            # Variation organique de rayon
            offset = math.sin(self.flicker_timer) * 2 + math.cos(self.flicker_timer * 2.3) * 1.5
            self.radius = max(8, int(self.base_radius + offset))


class LightingSystem:
    """
    Système de lumière 2D pour moteur RPG pixel art.
    Gère le cycle jour/nuit dynamique, l'obscurité ambiante et les halos lumineux
    (ex: lanterne du joueur, torches de donjon, sorts).
    """
    def __init__(self, virtual_width: int, virtual_height: int):
        self.width = virtual_width
        self.height = virtual_height
        self.darkness_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.lights: list[LightSource] = []

        # Cycle Jour/Nuit (par défaut 90 secondes par cycle complet)
        self.cycle_timer = 20.0  # Commence en plein jour
        self.cycle_duration = 90.0
        self.is_cycle_enabled = True

    def add_light(self, light: LightSource):
        self.lights.append(light)

    def remove_light(self, light: LightSource):
        if light in self.lights:
            self.lights.remove(light)

    def clear_lights(self):
        self.lights.clear()

    def get_time_of_day_label(self) -> str:
        p = (self.cycle_timer % self.cycle_duration) / self.cycle_duration
        if p < 0.20:
            return "Aube"
        elif p < 0.60:
            return "Jour"
        elif p < 0.75:
            return "Crepuscule"
        else:
            return "Nuit"

    def get_ambient_color_and_alpha(self) -> tuple[tuple[int, int, int], int]:
        """Calcule la teinte et l'opacité de l'ombre en fonction de l'heure du monde."""
        if not self.is_cycle_enabled:
            return (0, 0, 0), 0

        p = (self.cycle_timer % self.cycle_duration) / self.cycle_duration

        if p < 0.20:  # Aube : éclaircissement progressif avec teinte rosée/dorée
            ratio = p / 0.20
            alpha = int(180 * (1.0 - ratio))
            color = (20, 20, 45)
        elif p < 0.60:  # Plein jour : pas d'ombre
            alpha = 0
            color = (0, 0, 0)
        elif p < 0.75:  # Crépuscule : assombrissement violet/orangé
            ratio = (p - 0.60) / 0.15
            alpha = int(190 * ratio)
            color = (35, 15, 40)
        else:  # Nuit profonde : bleu sombre intense
            alpha = 215
            color = (8, 10, 24)

        return color, alpha

    def update(self, dt: float):
        if self.is_cycle_enabled:
            self.cycle_timer += dt
        for light in self.lights:
            light.update(dt)

    def render(self, surface: pygame.Surface, camera, player_pos: tuple[float, float] = None, player_has_lantern: bool = True):
        color, alpha = self.get_ambient_color_and_alpha()

        # En plein jour sans obscurité, rien à dessiner
        if alpha <= 0 and not self.lights:
            return

        self.darkness_surface.fill((color[0], color[1], color[2], alpha))

        # Sources lumineuses à découper
        all_lights = list(self.lights)
        if player_pos and player_has_lantern and alpha > 30:
            all_lights.append(LightSource(player_pos[0], player_pos[1], radius=56, flicker=True))

        for light in all_lights:
            screen_x, screen_y = camera.apply_point((light.x, light.y))
            rad = light.radius

            # Ne dessine que si visible à l'écran
            if -rad <= screen_x <= self.width + rad and -rad <= screen_y <= self.height + rad:
                light_mask = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
                # Dégradé circulaire doux
                for r in range(rad, 0, -4):
                    fade = int(alpha * (1.0 - (r / rad)))
                    pygame.draw.circle(light_mask, (0, 0, 0, fade), (rad, rad), r)

                self.darkness_surface.blit(
                    light_mask,
                    (screen_x - rad, screen_y - rad),
                    special_flags=pygame.BLEND_RGBA_SUB
                )

        surface.blit(self.darkness_surface, (0, 0))
