from .inventory import Item, ItemCategory

class Equipment:
    """
    Système d'équipement modulaire (Arme de corps-à-corps, Baguette de sorts, Armure).
    Applique automatiquement les modificateurs de caractéristiques.
    """
    def __init__(self):
        self.weapon: Item = None
        self.wand: Item = None
        self.armor: Item = None

    def equip(self, item: Item, user) -> Item:
        old_item = None
        if item.category == ItemCategory.WEAPON:
            old_item = self.weapon
            self.weapon = item
        elif item.category == ItemCategory.WAND:
            old_item = self.wand
            self.wand = item
        elif item.category == ItemCategory.ARMOR:
            old_item = self.armor
            self.armor = item

        self.recalculate(user.stats)
        return old_item

    def unequip(self, slot: str, user) -> Item:
        item = None
        if slot == "weapon":
            item = self.weapon
            self.weapon = None
        elif slot == "wand":
            item = self.wand
            self.wand = None
        elif slot == "armor":
            item = self.armor
            self.armor = None

        self.recalculate(user.stats)
        return item

    def recalculate(self, stats):
        atk_bonus = 0
        def_bonus = 0
        if self.weapon:
            atk_bonus += self.weapon.value
        if self.armor:
            def_bonus += self.armor.value

        stats.bonus_attack = atk_bonus
        stats.bonus_defense = def_bonus
