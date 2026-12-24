import pygame
from ..graphics.pixel_font import PixelFont
from ..rpg.dialogue import DialogueTree

class PixelDialogueBox:
    """
    Boîte de dialogue en pixel art inspirée des grands RPG 16-bits.
    Affiche le nom de l'orateur, le texte, et les choix interactifs à embranchements.
    """
    def __init__(self, virtual_width: int, virtual_height: int):
        self.width = virtual_width
        self.height = virtual_height
        self.box_height = 56
        self.box_rect = pygame.Rect(12, virtual_height - self.box_height - 8, virtual_width - 24, self.box_height)
        self.tree: DialogueTree = None
        self.is_active = False

    def start_dialogue(self, tree: DialogueTree):
        self.tree = tree
        self.tree.reset()
        self.is_active = True

    def close(self):
        self.is_active = False
        self.tree = None

    def render(self, surface: pygame.Surface, game_context):
        if not self.is_active or not self.tree:
            return

        node = self.tree.current_node
        if not node:
            return

        # Fond de la boîte avec bordure dorée
        pygame.draw.rect(surface, (20, 22, 32), self.box_rect, border_radius=4)
        pygame.draw.rect(surface, (220, 180, 70), self.box_rect, 1, border_radius=4)
        pygame.draw.rect(surface, (70, 75, 95), self.box_rect.inflate(-4, -4), 1, border_radius=2)

        # Étiquette de l'orateur
        speaker_rect = pygame.Rect(self.box_rect.x + 8, self.box_rect.y - 7, len(node.speaker) * 7 + 10, 13)
        pygame.draw.rect(surface, (30, 35, 50), speaker_rect, border_radius=2)
        pygame.draw.rect(surface, (255, 215, 0), speaker_rect, 1, border_radius=2)
        PixelFont.draw_text(surface, node.speaker, speaker_rect.x + 5, speaker_rect.y + 1, size=11, color=(255, 215, 0))

        # Texte principal du dialogue
        PixelFont.draw_text(surface, node.text, self.box_rect.x + 8, self.box_rect.y + 10, size=11, color=(240, 240, 245))

        # Choix de réponses
        choices = self.tree.get_valid_choices(game_context)
        if choices:
            for idx, choice in enumerate(choices):
                is_selected = (idx == self.tree.selected_index)
                prefix = "> " if is_selected else "  "
                color = (255, 220, 60) if is_selected else (170, 175, 190)
                y_pos = self.box_rect.y + 24 + (idx * 12)
                PixelFont.draw_text(surface, f"{prefix}{choice.text}", self.box_rect.x + 12, y_pos, size=10, color=color)
        else:
            # Indicateur pour continuer
            PixelFont.draw_text(surface, "[E / Entree] Continuer...", self.box_rect.right - 120, self.box_rect.bottom - 12, size=10, color=(140, 145, 160))
