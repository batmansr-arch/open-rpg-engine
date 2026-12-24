import pygame
from typing import Optional
from ..graphics.pixel_font import PixelFont
from ..rpg.quests import QuestManager, Quest

class PixelQuestLogUI:
    """
    Journal des Quêtes en pixel art pur :
    - Affiche la liste des quêtes en cours et terminées.
    - Présente en détail les objectifs, leur progression et les récompenses.
    - Navigation au clavier / manette.
    - Ouverture/fermeture via toggle (par ex. touche [J] ou [L]).
    """
    def __init__(self, virtual_width: int, virtual_height: int):
        self.width = virtual_width
        self.height = virtual_height
        self.rect = pygame.Rect(20, 14, virtual_width - 40, virtual_height - 28)
        self.is_open = False
        self.selected_index = 0

    def toggle(self):
        self.is_open = not self.is_open
        self.selected_index = 0

    def navigate(self, direction: int, total_quests: int):
        if total_quests > 0:
            self.selected_index = (self.selected_index + direction) % total_quests

    def render(self, surface: pygame.Surface, quest_manager: QuestManager):
        if not self.is_open or not quest_manager:
            return

        # Voile d'assombrissement
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((10, 12, 18, 195))
        surface.blit(overlay, (0, 0))

        # Cadre principal avec bordure dorée
        pygame.draw.rect(surface, (22, 25, 36), self.rect, border_radius=4)
        pygame.draw.rect(surface, (215, 175, 65), self.rect, 1, border_radius=4)
        pygame.draw.rect(surface, (60, 65, 80), self.rect.inflate(-4, -4), 1, border_radius=2)

        # En-tête
        PixelFont.draw_text(surface, "JOURNAL DES QUETES", self.rect.x + 10, self.rect.y + 8, size=12, color=(255, 215, 0))

        # Séparation
        sep_y = self.rect.y + 24
        pygame.draw.line(surface, (60, 65, 80), (self.rect.x + 8, sep_y), (self.rect.right - 8, sep_y), 1)

        quest_list = list(quest_manager.quests.values())
        if not quest_list:
            PixelFont.draw_text(surface, "Aucune quete en cours.", self.rect.x + 14, sep_y + 12, size=11, color=(140, 140, 150))
            return

        self.selected_index = max(0, min(self.selected_index, len(quest_list) - 1))

        # Découpage en 2 panneaux : Gauche = Liste des quêtes, Droite = Détails
        panel_w = 110
        left_panel_rect = pygame.Rect(self.rect.x + 8, sep_y + 6, panel_w, self.rect.height - 42)
        right_panel_rect = pygame.Rect(left_panel_rect.right + 6, sep_y + 6, self.rect.right - left_panel_rect.right - 14, self.rect.height - 42)

        # 1. Panneau gauche (liste)
        pygame.draw.rect(surface, (16, 18, 26), left_panel_rect, border_radius=2)
        pygame.draw.rect(surface, (45, 50, 65), left_panel_rect, 1, border_radius=2)

        for idx, q in enumerate(quest_list):
            is_sel = (idx == self.selected_index)
            y_item = left_panel_rect.y + 6 + (idx * 16)
            if y_item + 14 > left_panel_rect.bottom:
                break

            if is_sel:
                pygame.draw.rect(surface, (45, 52, 75), (left_panel_rect.x + 2, y_item - 2, panel_w - 4, 14), border_radius=2)
                color = (255, 215, 0)
                prefix = "> "
            else:
                color = (130, 220, 140) if q.is_completed else (200, 205, 215)
                prefix = "[V] " if q.is_completed else "    "

            truncated_title = q.title[:12] + ".." if len(q.title) > 14 else q.title
            PixelFont.draw_text(surface, f"{prefix}{truncated_title}", left_panel_rect.x + 4, y_item, size=10, color=color)

        # 2. Panneau droit (détails de la quête sélectionnée)
        pygame.draw.rect(surface, (16, 18, 26), right_panel_rect, border_radius=2)
        pygame.draw.rect(surface, (45, 50, 65), right_panel_rect, 1, border_radius=2)

        selected_quest = quest_list[self.selected_index]

        # Titre et Statut
        q_stat = " (Terminée)" if selected_quest.is_completed else " (En cours)"
        stat_col = (130, 220, 140) if selected_quest.is_completed else (255, 200, 60)
        PixelFont.draw_text(surface, selected_quest.title, right_panel_rect.x + 8, right_panel_rect.y + 6, size=11, color=(255, 215, 0))
        PixelFont.draw_text(surface, q_stat, right_panel_rect.x + 8 + len(selected_quest.title) * 6 + 4, right_panel_rect.y + 6, size=10, color=stat_col)

        # Description
        PixelFont.draw_text(surface, selected_quest.description, right_panel_rect.x + 8, right_panel_rect.y + 20, size=10, color=(180, 185, 195))

        # Ligne de séparation
        pygame.draw.line(surface, (45, 50, 65), (right_panel_rect.x + 6, right_panel_rect.y + 34), (right_panel_rect.right - 6, right_panel_rect.y + 34), 1)

        # Objectifs
        PixelFont.draw_text(surface, "Objectifs :", right_panel_rect.x + 8, right_panel_rect.y + 38, size=10, color=(255, 230, 120))
        obj_y = right_panel_rect.y + 50
        for obj in selected_quest.objectives:
            chk = "[X]" if obj.is_completed else "[ ]"
            chk_col = (130, 220, 140) if obj.is_completed else (160, 165, 175)
            obj_text = f"{chk} {obj.description} ({obj.current_count}/{obj.required_count})"
            PixelFont.draw_text(surface, obj_text, right_panel_rect.x + 10, obj_y, size=9, color=chk_col)
            obj_y += 12

        # Récompenses
        r_parts = []
        if selected_quest.reward_xp > 0:
            r_parts.append(f"{selected_quest.reward_xp} XP")
        if selected_quest.reward_gold > 0:
            r_parts.append(f"{selected_quest.reward_gold} Or")
        if selected_quest.reward_item:
            r_parts.append(f"{selected_quest.reward_item.name}")

        rew_str = " | ".join(r_parts) if r_parts else "Aucune"
        PixelFont.draw_text(surface, f"Recompenses : {rew_str}", right_panel_rect.x + 8, right_panel_rect.bottom - 16, size=9, color=(255, 215, 80))

        # Instructions de bas de page
        PixelFont.draw_text(surface, "[Z/S ou Fleches] Choisir | [J ou Echap] Fermer", self.rect.x + 10, self.rect.bottom - 10, size=9, color=(130, 135, 150))
