import pygame
import random
from typing import Optional, Union
from .character import Character
from ..rpg.dialogue import DialogueTree
from ..graphics.pixel_font import PixelFont
from ..graphics.animation import AnimationController

class NPC(Character):
    """
    Personnage Non Joueur interactif.
    - Possède un arbre de dialogue (objet ou chemin JSON).
    - Indicateur d'interaction [E] contextuel.
    - Routine d'errance optionnelle.
    - Création simplifiée en une ligne : `NPC(x, y, name="Sage", sprite="elder", dialogue="eldrin.json")`.
    """
    def __init__(
        self,
        x: float,
        y: float,
        name: str = "PNJ",
        sprite: Optional[str] = None,
        animator: Optional[AnimationController] = None,
        dialogue_tree: Optional[DialogueTree] = None,
        dialogue: Optional[Union[str, dict]] = None,
        can_wander: bool = False,
        speed: float = 35.0
    ):
        super().__init__(x=x, y=y, speed=speed, sprite=sprite or name.lower(), animator=animator, tags=["npc"])
        self.name = name

        # Chargement automatique du dialogue si chemin ou dict fourni
        if dialogue_tree is not None:
            self.dialogue_tree = dialogue_tree
        elif dialogue is not None:
            self.dialogue_tree = DialogueTree.from_json(dialogue)
        else:
            self.dialogue_tree = None

        self.can_wander = can_wander
        self.wander_timer = random.uniform(1.0, 4.0)

    def update_ai(self, dt: float, obstacles_or_tilemap: any):
        if not self.can_wander:
            self.velocity = pygame.Vector2(0, 0)
            self.move_with_collision(dt, obstacles_or_tilemap)
            return

        self.wander_timer -= dt
        if self.wander_timer <= 0:
            self.wander_timer = random.uniform(2.0, 5.0)
            if random.random() < 0.4:
                self.velocity = pygame.Vector2(0, 0)
            else:
                dx, dy = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
                self.velocity = pygame.Vector2(dx, dy)

        self.move_with_collision(dt, obstacles_or_tilemap)

    def render(self, surface: pygame.Surface, camera, show_prompt: bool = False):
        super().render(surface, camera)
        screen_pos = camera.apply(self.rect)

        # Indicateur d'interaction [E] au-dessus de la tête
        if show_prompt:
            prompt_x = screen_pos.centerx - 6
            prompt_y = screen_pos.top - 12
            pygame.draw.rect(surface, (20, 20, 28), (prompt_x - 1, prompt_y - 1, 13, 11), border_radius=2)
            pygame.draw.rect(surface, (255, 215, 0), (prompt_x - 1, prompt_y - 1, 13, 11), 1, border_radius=2)
            PixelFont.draw_text(surface, "E", prompt_x + 3, prompt_y - 1, size=11, color=(255, 255, 255), shadow=False)
