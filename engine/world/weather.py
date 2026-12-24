import pygame
import random
import math

class WeatherParticle:
    def __init__(self, x: float, y: float, vx: float, vy: float, color: tuple, size: int = 2, lifetime: float = 3.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.initial_lifetime = lifetime
        self.oscillation = random.uniform(0, 6.28)


class WeatherSystem:
    """
    Système météo et ambiance particulaire 2D en pixel art :
    - 'leaves' : Feuilles d'automne virevoltantes (forêt)
    - 'embers' : Braises incandescentes flottantes (donjon / crypte)
    - 'rain'   : Pluie battante avec gouttelettes
    - 'snow'   : Flocons de neige
    - 'none'   : Ciel dégagé
    """
    def __init__(self, viewport_width: int, viewport_height: int):
        self.width = viewport_width
        self.height = viewport_height
        self.current_weather = "none"
        self.particles: list[WeatherParticle] = []
        self.spawn_timer = 0.0

    def set_weather(self, weather_type: str):
        self.current_weather = weather_type
        self.particles.clear()

    def update(self, dt: float):
        if self.current_weather == "none":
            return

        self.spawn_timer += dt

        # Taux de génération selon le climat
        spawn_rate = 0.08 if self.current_weather in ("leaves", "embers") else 0.02
        while self.spawn_timer >= spawn_rate:
            self.spawn_timer -= spawn_rate
            self._spawn_particle()

        for p in self.particles[:]:
            p.lifetime -= dt
            p.oscillation += dt * 3.0

            if self.current_weather == "leaves":
                # Oscillation sinusoïdale portée par le vent
                p.x += (p.vx + math.sin(p.oscillation) * 18) * dt
                p.y += p.vy * dt
            elif self.current_weather == "embers":
                # Braises qui montent vers le haut
                p.x += (p.vx + math.sin(p.oscillation) * 8) * dt
                p.y += p.vy * dt
            else:
                p.x += p.vx * dt
                p.y += p.vy * dt

            if p.lifetime <= 0 or p.y > self.height + 10 or p.y < -10 or p.x < -10 or p.x > self.width + 10:
                self.particles.remove(p)

    def _spawn_particle(self):
        if self.current_weather == "leaves":
            x = random.randint(-20, self.width)
            y = -10
            vx = random.uniform(25, 55)
            vy = random.uniform(35, 65)
            color = random.choice([(215, 110, 45), (230, 160, 50), (180, 70, 30)])
            self.particles.append(WeatherParticle(x, y, vx, vy, color, size=2, lifetime=random.uniform(4.0, 7.0)))

        elif self.current_weather == "embers":
            x = random.randint(0, self.width)
            y = self.height + 5
            vx = random.uniform(-15, 15)
            vy = random.uniform(-25, -45)
            color = random.choice([(255, 120, 30), (255, 70, 20), (255, 200, 50)])
            self.particles.append(WeatherParticle(x, y, vx, vy, color, size=1, lifetime=random.uniform(3.0, 5.5)))

        elif self.current_weather == "rain":
            x = random.randint(0, self.width + 50)
            y = -10
            vx = -40
            vy = random.uniform(220, 280)
            color = (160, 200, 255, 200)
            self.particles.append(WeatherParticle(x, y, vx, vy, color, size=1, lifetime=1.5))

    def render(self, surface: pygame.Surface):
        if self.current_weather == "none":
            return

        for p in self.particles:
            px, py = int(p.x), int(p.y)
            if self.current_weather == "rain":
                # Trait de pluie
                pygame.draw.line(surface, (160, 200, 255), (px, py), (px - 2, py + 5), 1)
            else:
                pygame.draw.rect(surface, p.color, (px, py, p.size, p.size))
