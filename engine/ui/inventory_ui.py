import pygame
from ..graphics.pixel_font import PixelFont
from ..graphics.pixel_assets import AssetManager

class PixelInventoryMenu:
    """
    Menu d'inventaire et d'équipement en pixel art.
    Permet d'inspecter les objets, de s'équiper d'armes/armures,
    et de consommer des potions de soin et de mana.
    """
    def __init__(self, virtual_width: int, virtual_height: int):
        self.width = virtual_width
        self.height = virtual_height
        self.rect = pygame.Rect(24, 16, virtual_width - 48, virtual_height - 32)
        self.is_open = False
        self.selected_index = 0

    def toggle(self):
        self.is_open = not self.is_open
        self.selected_index = 0

    def navigate(self, direction: int, total_items: int):
        if total_items > 0:
            self.selected_index = (self.selected_index + direction) % total_items

    def render(self, surface: pygame.Surface, player):
        if not self.is_open:
            return

        # Voile d'assombrissement
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((10, 12, 18, 190))
        surface.blit(overlay, (0, 0))

        # Cadre principal
        pygame.draw.rect(surface, (22, 25, 36), self.rect, border_radius=4)
        pygame.draw.rect(surface, (200, 160, 60), self.rect, 1, border_radius=4)
        pygame.draw.rect(surface, (60, 65, 80), self.rect.inflate(-4, -4), 1, border_radius=2)

        # Titre
        PixelFont.draw_text(surface, "INVENTAIRE & EQUIPEMENT", self.rect.x + 10, self.rect.y + 8, size=12, color=(255, 215, 0))

        # Statistiques et Or
        gold_str = f"Or: {player.gold} | ATK: {player.stats.attack} | DEF: {player.stats.defense}"
        PixelFont.draw_text(surface, gold_str, self.rect.right - 145, self.rect.y + 8, size=11, color=(255, 230, 100))

        # Équipement actuel
        eq = player.equipment
        w_name = eq.weapon.name if eq.weapon else "Aucune"
        wand_name = eq.wand.name if eq.wand else "Aucune"
        a_name = eq.armor.name if eq.armor else "Aucune"
        eq_text = f"Arme : {w_name} | Baguette : {wand_name} | Armure : {a_name}"
        PixelFont.draw_text(surface, eq_text, self.rect.x + 10, self.rect.y + 24, size=10, color=(120, 220, 140))

        # Ligne de séparation
        pygame.draw.line(surface, (60, 65, 80), (self.rect.x + 8, self.rect.y + 36), (self.rect.right - 8, self.rect.y + 36), 1)

        # Liste des objets
        inv = player.inventory
        start_y = self.rect.y + 42

        if not inv.slots:
            PixelFont.draw_text(surface, "Le sac est vide.", self.rect.x + 14, start_y, size=11, color=(140, 140, 150))
            self.selected_index = 0
        else:
            self.selected_index = max(0, min(self.selected_index, len(inv.slots) - 1))
            for idx, stack in enumerate(inv.slots):
                is_sel = (idx == self.selected_index)
                item_y = start_y + (idx * 14)

                if is_sel:
                    pygame.draw.rect(surface, (45, 52, 75), (self.rect.x + 8, item_y - 2, self.rect.width - 16, 13), border_radius=2)
                    prefix = "> "
                    text_color = (255, 215, 0)
                else:
                    prefix = "  "
                    text_color = (220, 220, 230)

                # Icône de l'objet
                icon = AssetManager.get(stack.item.sprite_key)
                surface.blit(pygame.transform.scale(icon, (10, 10)), (self.rect.x + 14, item_y))

                label = f"{prefix}   {stack.item.name} x{stack.quantity}"
                PixelFont.draw_text(surface, label, self.rect.x + 16, item_y, size=11, color=text_color)

            # Détail de l'objet sélectionné
            sel_item = inv.slots[self.selected_index].item
            desc_rect = pygame.Rect(self.rect.x + 8, self.rect.bottom - 34, self.rect.width - 16, 20)
            pygame.draw.rect(surface, (15, 18, 25), desc_rect, border_radius=2)
            pygame.draw.rect(surface, (50, 55, 70), desc_rect, 1, border_radius=2)
            PixelFont.draw_text(surface, sel_item.description, desc_rect.x + 6, desc_rect.y + 5, size=10, color=(190, 195, 205))

        # Instructions
        PixelFont.draw_text(surface, "[Z/S ou Fleches] Choisir | [Entree] Utiliser/Equiper | [I] Fermer", self.rect.x + 10, self.rect.bottom - 11, size=9, color=(130, 135, 150))
