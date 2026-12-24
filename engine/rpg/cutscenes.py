from typing import Callable, Any
import pygame

class CutsceneAction:
    def start(self, context):
        pass

    def update(self, dt: float, context) -> bool:
        """Renvoie True quand l'action est terminée."""
        return True


class WaitAction(CutsceneAction):
    def __init__(self, duration: float):
        self.duration = duration
        self.timer = 0.0

    def start(self, context):
        self.timer = self.duration

    def update(self, dt: float, context) -> bool:
        self.timer -= dt
        return self.timer <= 0


class MoveEntityAction(CutsceneAction):
    """Déplace une entité vers des coordonnées spécifiques pendant la cinématique."""
    def __init__(self, entity, target_pos: tuple[float, float], speed: float = 80.0):
        self.entity = entity
        self.target_pos = pygame.Vector2(target_pos)
        self.speed = speed

    def update(self, dt: float, context) -> bool:
        curr = pygame.Vector2(self.entity.pos)
        diff = self.target_pos - curr
        dist = diff.length()
        if dist <= self.speed * dt:
            self.entity.pos = self.target_pos
            self.entity.rect.topleft = (int(self.target_pos.x), int(self.target_pos.y))
            self.entity.velocity = pygame.Vector2(0, 0)
            return True
        else:
            step = diff.normalize() * self.speed
            self.entity.velocity = step
            self.entity.pos += step * dt
            self.entity.rect.topleft = (int(self.entity.pos.x), int(self.entity.pos.y))
            return False


class FunctionAction(CutsceneAction):
    """Exécute une fonction callback arbitraire."""
    def __init__(self, fn: Callable[[Any], None]):
        self.fn = fn

    def start(self, context):
        self.fn(context)

    def update(self, dt: float, context) -> bool:
        return True


class CutscenePlayer:
    """Gestionnaire de cinématique séquentielle."""
    def __init__(self):
        self.actions: list[CutsceneAction] = []
        self.current_action: CutsceneAction = None
        self.is_playing = False
        self.on_complete_callback: Callable = None

    def play(self, actions: list[CutsceneAction], on_complete: Callable = None):
        self.actions = list(actions)
        self.on_complete_callback = on_complete
        self.is_playing = True
        self._next_action()

    def _next_action(self):
        if self.actions:
            self.current_action = self.actions.pop(0)
            self.current_action.start(self)
        else:
            self.current_action = None
            self.is_playing = False
            if self.on_complete_callback:
                self.on_complete_callback()

    def update(self, dt: float):
        if not self.is_playing or not self.current_action:
            return

        if self.current_action.update(dt, self):
            self._next_action()
