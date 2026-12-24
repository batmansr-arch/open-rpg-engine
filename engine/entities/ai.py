import pygame
import random
from typing import Optional
from .character import Character
from ..rpg.stats import Stats
from ..rpg.combat import Projectile
from ..graphics.animation import AnimationController

class Enemy(Character):
    """
    Ennemi autonome avec détection du joueur, poursuite et attaque de contact.
    Création simplifiée : `Enemy(x, y, enemy_type="slime", sprite="enemy_slime")`.
    """
    def __init__(
        self,
        entity_id: str,
        x: float,
        y: float,
        enemy_type: str = "monster",
        sprite: Optional[str] = None,
        animator: Optional[AnimationController] = None,
        width: int = 16,
        height: int = 16,
        hp: int = 35,
        attack: int = 12,
        defense: int = 2,
        speed: float = 55.0,
        xp_reward: int = 30,
        gold_reward: int = 8
    ):
        super().__init__(
            x=x,
            y=y,
            width=width,
            height=height,
            speed=speed,
            sprite=sprite or f"enemy_{enemy_type}",
            animator=animator,
            tags=["enemy"]
        )
        self.id = entity_id
        self.enemy_type = enemy_type
        self.stats = Stats(max_hp=hp, attack=attack, defense=defense)
        self.xp_reward = xp_reward
        self.gold_reward = gold_reward

        self.detection_radius = 110.0
        self.attack_cooldown = 0.0

    def update_ai(self, dt: float, player_rect: pygame.Rect, obstacles_or_tilemap: any):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt

        player_center = pygame.Vector2(player_rect.center)
        my_center = pygame.Vector2(self.rect.center)
        dist = my_center.distance_to(player_center)

        if 8 < dist < self.detection_radius:
            self.velocity = (player_center - my_center).normalize()
        else:
            self.velocity = pygame.Vector2(0, 0)

        self.move_with_collision(dt, obstacles_or_tilemap)

    def take_hit(self, damage: int, knockback_dir: pygame.Vector2, obstacles_or_tilemap: any = None) -> int:
        if self.invincibility_timer <= 0:
            actual = self.stats.take_damage(damage)
            self.invincibility_timer = 0.20

            if knockback_dir.length_squared() > 0:
                self.pos += knockback_dir.normalize() * 10
                self.sync_collision_rect()
            return actual
        return 0

    def render(self, surface: pygame.Surface, camera):
        super().render(surface, camera)
        # Jauge de vie au-dessus de la tête si blessé
        if 0 < self.stats.hp < self.stats.max_hp:
            screen_pos = camera.apply(self.rect)
            bar_w = 16
            bar_h = 2
            bx = screen_pos.centerx - 8
            by = screen_pos.top - 4

            pygame.draw.rect(surface, (25, 25, 30), (bx, by, bar_w, bar_h))
            fill_w = int(bar_w * (self.stats.hp / self.stats.max_hp))
            if fill_w > 0:
                pygame.draw.rect(surface, (230, 40, 40), (bx, by, fill_w, bar_h))


class BossEnemy(Enemy):
    """
    Boss d'arène multi-phases avec attaques de corps-à-corps et projectiles.
    Enrage sous 50% de vie (vitesse et puissance accrues).
    """
    def __init__(
        self,
        entity_id: str,
        x: float,
        y: float,
        name: str = "Boss",
        sprite: Optional[str] = None,
        animator: Optional[AnimationController] = None,
        projectile_sprite: str = "fx_fireball",
        hp: int = 220,
        attack: int = 22,
        defense: int = 5,
        speed: float = 45.0,
        xp_reward: int = 250,
        gold_reward: int = 100
    ):
        super().__init__(
            entity_id=entity_id,
            x=x,
            y=y,
            enemy_type="boss",
            sprite=sprite or "enemy_boss",
            animator=animator,
            width=28,
            height=28,
            hp=hp,
            attack=attack,
            defense=defense,
            speed=speed,
            xp_reward=xp_reward,
            gold_reward=gold_reward
        )
        self.name = name
        self.projectile_sprite = projectile_sprite
        self.detection_radius = 200.0

        self.phase = 1
        self.is_enraged = False
        self.cast_timer = 2.0
        self.spawn_adds_cooldown = 8.0

    def update_ai_boss(
        self,
        dt: float,
        player_rect: pygame.Rect,
        obstacles_or_tilemap: any,
        projectiles_list: list
    ):
        # Déclenchement de la phase enragée sous 50% de PV
        if not self.is_enraged and self.stats.hp <= self.stats.max_hp * 0.5:
            self.is_enraged = True
            self.phase = 2
            self.speed = 65.0
            self.stats.bonus_attack += 8

        self.update_ai(dt, player_rect, obstacles_or_tilemap)

        # Attaque à distance magique périodique
        self.cast_timer -= dt
        if self.cast_timer <= 0:
            self.cast_timer = 2.2 if not self.is_enraged else 1.3
            boss_center = pygame.Vector2(self.rect.center)
            target_dir = (pygame.Vector2(player_rect.center) - boss_center).normalize()

            proj = Projectile(
                x=boss_center.x,
                y=boss_center.y,
                direction=target_dir,
                speed=130.0 if not self.is_enraged else 170.0,
                damage=self.stats.attack,
                sprite_key=self.projectile_sprite,
                is_hostile=True
            )
            projectiles_list.append(proj)

    def render(self, surface: pygame.Surface, camera):
        super().render(surface, camera)
        # Aura rougeoyante en phase enragée
        if self.is_enraged:
            screen_pos = camera.apply(self.rect)
            aura = pygame.Surface((self.rect.width + 8, self.rect.height + 8), pygame.SRCALPHA)
            pygame.draw.ellipse(aura, (255, 40, 40, 75), aura.get_rect())
            surface.blit(aura, (screen_pos.x - 4, screen_pos.y - 4))
