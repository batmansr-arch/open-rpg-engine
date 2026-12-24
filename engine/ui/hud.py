import pygame
from ..graphics.pixel_font import PixelFont

class PixelHUD:
    """
    Affichage tête haute (HUD) en pixel art pur :
    - Barres de Vie (PV) et de Mana (MP)
    - Niveau et indicateur Jour/Nuit
    - Suivi de la quête active
    - Grande jauge de Boss lors des affrontements majeurs
    - Toast notifications d'objets et d'accomplissements
    """
    def __init__(self, virtual_width: int, virtual_height: int):
        self.width = virtual_width
        self.height = virtual_height
        self.toast_message = ""
        self.toast_timer = 0.0

    def show_toast(self, message: str, duration: float = 2.5):
        self.toast_message = message
        self.toast_timer = duration

    def update(self, dt: float):
        if self.toast_timer > 0:
            self.toast_timer -= dt

    def render(self, surface: pygame.Surface, player, active_quest=None, time_of_day_label: str = "Jour", active_boss=None):
        stats = player.stats

        # 1. Barres de PV et MP (en haut à gauche)
        # Cadre noir de fond
        pygame.draw.rect(surface, (20, 20, 28), (8, 6, 84, 20), border_radius=3)
        pygame.draw.rect(surface, (70, 75, 90), (8, 6, 84, 20), 1, border_radius=3)

        # Barre HP (Rouge)
        hp_pct = max(0.0, min(1.0, stats.hp / stats.max_hp))
        pygame.draw.rect(surface, (50, 20, 20), (12, 9, 76, 5))
        if hp_pct > 0:
            pygame.draw.rect(surface, (230, 45, 45), (12, 9, int(76 * hp_pct), 5))
        PixelFont.draw_text(surface, f"{stats.hp}/{stats.max_hp}", 96, 6, size=11, color=(255, 230, 230))

        # Barre MP (Bleu)
        mp_pct = max(0.0, min(1.0, stats.mp / stats.max_mp))
        pygame.draw.rect(surface, (20, 30, 60), (12, 17, 76, 5))
        if mp_pct > 0:
            pygame.draw.rect(surface, (50, 140, 255), (12, 17, int(76 * mp_pct), 5))

        # Niveau & Temps
        lvl_str = f"Niv.{stats.level} | {time_of_day_label}"
        PixelFont.draw_text(surface, lvl_str, 12, 28, size=11, color=(255, 215, 0))

        # 2. Quête Active (en haut à droite)
        if active_quest and not active_quest.is_completed:
            q_title = f"{active_quest.title}"
            q_prog = active_quest.get_progress_label()

            tw = max(len(q_title), len(q_prog)) * 6 + 12
            qx = self.width - tw - 8
            pygame.draw.rect(surface, (20, 20, 28, 200), (qx, 6, tw, 26), border_radius=3)
            pygame.draw.rect(surface, (255, 200, 50), (qx, 6, tw, 26), 1, border_radius=3)

            PixelFont.draw_text(surface, q_title, qx + 5, 8, size=11, color=(255, 215, 0))
            PixelFont.draw_text(surface, q_prog, qx + 5, 18, size=10, color=(220, 220, 225))

        # 3. Barre de Boss (centrée en haut)
        if active_boss and active_boss.stats.hp > 0:
            bw = 140
            bh = 8
            bx = (self.width - bw) // 2
            by = 12

            # Nom du Boss
            PixelFont.draw_text(surface, active_boss.name, bx + 10, by - 9, size=11, color=(255, 80, 80))

            pygame.draw.rect(surface, (20, 20, 25), (bx - 1, by - 1, bw + 2, bh + 2), border_radius=2)
            boss_pct = max(0.0, min(1.0, active_boss.stats.hp / active_boss.stats.max_hp))
            fill_color = (255, 30, 30) if active_boss.is_enraged else (190, 40, 50)
            if boss_pct > 0:
                pygame.draw.rect(surface, fill_color, (bx, by, int(bw * boss_pct), bh))
            pygame.draw.rect(surface, (255, 255, 255), (bx - 1, by - 1, bw + 2, bh + 2), 1, border_radius=2)

        # 4. Toast notification
        if self.toast_timer > 0 and self.toast_message:
            tw = len(self.toast_message) * 6 + 16
            tx = (self.width - tw) // 2
            ty = 42

            pygame.draw.rect(surface, (30, 45, 35), (tx, ty, tw, 16), border_radius=3)
            pygame.draw.rect(surface, (100, 220, 120), (tx, ty, tw, 16), 1, border_radius=3)
            PixelFont.draw_text(surface, self.toast_message, tx + 8, ty + 3, size=11, color=(240, 255, 240))
