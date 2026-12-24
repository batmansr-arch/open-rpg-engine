import pygame
from typing import Optional, Tuple
from .character import Character
from ..rpg.stats import Stats
from ..rpg.inventory import Inventory
from ..rpg.equipment import Equipment
from ..rpg.combat import MeleeSlash, Projectile
from ..graphics.animation import AnimationController

class Player(Character):
    """
    Contrôleur du Joueur principal.
    Prend en charge :
    - Déplacements fluides et direction de regard.
    - Attaques au corps-à-corps et projectiles magiques.
    - Inventaire, équipement et gestion de l'or.
    - Zone d'interaction automatique [E].
    - Création instantanée en une ligne : `Player(x=80, y=110, sprite="hero")`.
    """
    def __init__(
        self,
        x: float = 0.0,
        y: float = 0.0,
        sprite: Optional[str] = "player",
        animator: Optional[AnimationController] = None,
        width: int = 16,
        height: int = 16,
        speed: float = 95.0,
        slash_sprite: str = "fx_slash",
        spell_sprite: str = "fx_fireball",
        hitbox_size: Optional[Tuple[int, int]] = None,
        hitbox_offset: Optional[Tuple[int, int]] = None
    ):
        super().__init__(
            x=x,
            y=y,
            width=width,
            height=height,
            speed=speed,
            sprite=sprite,
            animator=animator,
            hitbox_size=hitbox_size,
            hitbox_offset=hitbox_offset,
            tags=["player"]
        )
        self.stats = Stats(max_hp=100, max_mp=50, attack=16, defense=3)
        self.inventory = Inventory(capacity=16)
        self.equipment = Equipment()
        self.gold = 0

        self.slash_sprite = slash_sprite
        self.spell_sprite = spell_sprite

        self.aim_dir = pygame.Vector2(0, 1)
        self.attack_cooldown = 0.0
        self.cast_cooldown = 0.0

        # Zone d'interaction devant le joueur
        self.interaction_rect = pygame.Rect(0, 0, 18, 18)
        self.update_interaction_zone()

    def update_interaction_zone(self):
        reach = 14
        ox, oy = 0, 0
        if self.facing_direction == "down":
            oy = reach
        elif self.facing_direction == "up":
            oy = -reach
        elif self.facing_direction == "left":
            ox = -reach
        elif self.facing_direction == "right":
            ox = reach

        self.interaction_rect.center = (int(self.rect.centerx + ox), int(self.rect.centery + oy))

    def update_aim(self, mouse_world_pos: tuple[int, int]):
        diff = pygame.Vector2(mouse_world_pos) - pygame.Vector2(self.rect.center)
        if diff.length_squared() > 0:
            self.aim_dir = diff.normalize()

    def melee_attack(self) -> Optional[MeleeSlash]:
        """Déclenche une attaque au corps-à-corps avec arme équipée."""
        if self.attack_cooldown <= 0:
            self.attack_cooldown = 0.28
            reach = 26.0 if self.equipment.weapon else 20.0
            return MeleeSlash(
                origin=pygame.Vector2(self.rect.center),
                aim_dir=self.aim_dir,
                damage=self.stats.attack,
                reach=reach,
                slash_sprite_key=self.slash_sprite
            )
        return None

    def cast_spell(self) -> Optional[Projectile]:
        """Lance un projectile magique en consommant du Mana."""
        mana_cost = 12
        if self.cast_cooldown <= 0 and self.stats.consume_mp(mana_cost):
            self.cast_cooldown = 0.40
            dmg = self.stats.attack + (self.equipment.wand.value if self.equipment.wand else 10)
            return Projectile(
                x=self.rect.centerx,
                y=self.rect.centery,
                direction=self.aim_dir,
                speed=190.0,
                damage=dmg,
                sprite_key=self.spell_sprite,
                is_hostile=False
            )
        return None

    def update(self, dt: float):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
        if self.cast_cooldown > 0:
            self.cast_cooldown -= dt
        self.stats.update(dt)
        self.update_interaction_zone()
