from enum import Enum
from typing import Callable, Any

class ItemCategory(Enum):
    CONSUMABLE = "consumable"
    WEAPON = "weapon"
    ARMOR = "armor"
    WAND = "wand"
    KEY = "key"


class Item:
    """Représente un objet dans le jeu avec ses propriétés et effets."""
    def __init__(
        self,
        item_id: str,
        name: str,
        description: str,
        category: ItemCategory,
        sprite_key: str = None,
        value: int = 0,
        effect_callback: Callable[[Any], bool] = None
    ):
        self.id = item_id
        self.name = name
        self.description = description
        self.category = category
        self.sprite_key = sprite_key or f"item_{item_id}"
        self.value = value  # Bonus d'ATK si arme, bonus DEF si armure, PV soignés si potion
        self.effect_callback = effect_callback

    def use(self, user) -> bool:
        if self.effect_callback:
            return self.effect_callback(user)

        if self.category == ItemCategory.CONSUMABLE:
            # Effet par défaut selon l'id
            if "heal" in self.id:
                if user.stats.hp < user.stats.max_hp:
                    user.stats.heal(self.value if self.value else 35)
                    return True
            elif "mana" in self.id or "mp" in self.id:
                if user.stats.mp < user.stats.max_mp:
                    user.stats.restore_mp(self.value if self.value else 25)
                    return True
            elif "xp" in self.id:
                user.stats.add_xp(self.value if self.value else 50)
                return True

        elif self.category in (ItemCategory.WEAPON, ItemCategory.ARMOR, ItemCategory.WAND):
            old = user.equipment.equip(self, user)
            if old:
                user.inventory.add_item(old)
            return True

        return False


class ItemStack:
    def __init__(self, item: Item, quantity: int = 1):
        self.item = item
        self.quantity = quantity


class Inventory:
    """Gestionnaire de sac / inventaire avec gestion des piles et de la capacité."""
    def __init__(self, capacity: int = 12):
        self.capacity = capacity
        self.slots: list[ItemStack] = []

    def add_item(self, item: Item, quantity: int = 1) -> bool:
        # Seuls les consommables s'empilent
        if item.category == ItemCategory.CONSUMABLE:
            for stack in self.slots:
                if stack.item.id == item.id:
                    stack.quantity += quantity
                    return True

        if len(self.slots) < self.capacity:
            self.slots.append(ItemStack(item, quantity))
            return True
        return False

    def remove_item(self, item_id: str, quantity: int = 1) -> bool:
        for i, stack in enumerate(self.slots):
            if stack.item.id == item_id:
                if stack.quantity >= quantity:
                    stack.quantity -= quantity
                    if stack.quantity <= 0:
                        self.slots.pop(i)
                    return True
        return False

    def has_item(self, item_id: str, quantity: int = 1) -> bool:
        for stack in self.slots:
            if stack.item.id == item_id and stack.quantity >= quantity:
                return True
        return False

    def use_item(self, index: int, user) -> bool:
        if 0 <= index < len(self.slots):
            stack = self.slots[index]
            if stack.item.use(user):
                if stack.item.category == ItemCategory.CONSUMABLE:
                    stack.quantity -= 1
                    if stack.quantity <= 0:
                        self.slots.pop(index)
                else:
                    # Équipé, donc retiré de l'inventaire
                    self.slots.pop(index)
                return True
        return False
