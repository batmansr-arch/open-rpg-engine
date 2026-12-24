class Stats:
    """
    Système de statistiques RPG complet et paramétrable :
    - Points de Vie (HP / Max HP)
    - Points de Mana (MP / Max MP) avec régénération passive
    - Attaque et Défense (de base + bonus d'équipement)
    - Système d'Expérience et montée de niveau paramétrable
    """
    def __init__(self, max_hp: int = 100, max_mp: int = 40, attack: int = 15, defense: int = 4, mp_regen: float = 4.0):
        self.max_hp = max_hp
        self.hp = max_hp

        self.max_mp = max_mp
        self.mp = max_mp
        self.mp_regen = mp_regen

        self.base_attack = attack
        self.base_defense = defense

        self.bonus_attack = 0
        self.bonus_defense = 0

        self.level = 1
        self.xp = 0
        self.xp_to_next = 80

    @property
    def attack(self) -> int:
        return max(1, self.base_attack + self.bonus_attack)

    @property
    def defense(self) -> int:
        return max(0, self.base_defense + self.bonus_defense)

    def update(self, dt: float):
        if self.mp < self.max_mp:
            self.mp = min(self.max_mp, self.mp + self.mp_regen * dt)

    def heal(self, amount: int) -> int:
        old = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old

    def restore_mp(self, amount: int) -> int:
        old = self.mp
        self.mp = min(self.max_mp, self.mp + amount)
        return int(self.mp - old)

    def consume_mp(self, amount: int) -> bool:
        if self.mp >= amount:
            self.mp -= amount
            return True
        return False

    def take_damage(self, raw_damage: int) -> int:
        actual = max(1, raw_damage - self.defense)
        self.hp = max(0, self.hp - actual)
        return actual

    def add_xp(self, amount: int) -> bool:
        self.xp += amount
        leveled_up = False
        while self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level_up()
            leveled_up = True
        return leveled_up

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.max_mp += 10
        self.hp = self.max_hp
        self.mp = self.max_mp
        self.base_attack += 3
        self.base_defense += 2
        self.xp_to_next = int(self.xp_to_next * 1.5)

    def to_dict(self) -> dict:
        return {
            "hp": self.hp,
            "max_hp": self.max_hp,
            "mp": self.mp,
            "max_mp": self.max_mp,
            "level": self.level,
            "xp": self.xp,
            "xp_to_next": self.xp_to_next,
            "base_attack": self.base_attack,
            "base_defense": self.base_defense
        }

    def from_dict(self, data: dict):
        self.hp = data.get("hp", self.hp)
        self.max_hp = data.get("max_hp", self.max_hp)
        self.mp = data.get("mp", self.mp)
        self.max_mp = data.get("max_mp", self.max_mp)
        self.level = data.get("level", self.level)
        self.xp = data.get("xp", self.xp)
        self.xp_to_next = data.get("xp_to_next", self.xp_to_next)
        self.base_attack = data.get("base_attack", self.base_attack)
        self.base_defense = data.get("base_defense", self.base_defense)
