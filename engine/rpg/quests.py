import json
import os
import logging
from typing import Any, Optional, Union, Dict, List

logger = logging.getLogger("OpenRPG.Quests")

class QuestObjective:
    """Représente un sous-objectif de quête (ex: tuer 3 slimes, parler à Rowan, collecter un objet)."""
    def __init__(
        self,
        obj_id: str,
        description: str,
        target_type: str,
        target_id: str,
        required_count: int = 1,
        current_count: int = 0,
        is_completed: bool = False
    ):
        self.id = obj_id
        self.description = description
        self.target_type = target_type  # 'kill', 'talk', 'collect', 'chest', 'visit'
        self.target_id = target_id
        self.required_count = max(1, required_count)
        self.current_count = current_count
        self.is_completed = is_completed

    def notify(self, event_type: str, entity_id: str, count: int = 1) -> bool:
        if self.is_completed:
            return False

        if event_type == self.target_type and (self.target_id == "*" or entity_id == self.target_id):
            self.current_count = min(self.required_count, self.current_count + count)
            if self.current_count >= self.required_count:
                self.is_completed = True
                return True
        return False

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "description": self.description,
            "type": self.target_type,
            "target": self.target_id,
            "required_count": self.required_count,
            "current_count": self.current_count,
            "is_completed": self.is_completed
        }

    @classmethod
    def from_dict(cls, data: dict) -> "QuestObjective":
        return cls(
            obj_id=data.get("id", "obj"),
            description=data.get("description", ""),
            target_type=data.get("type", data.get("target_type", "kill")),
            target_id=data.get("target", data.get("target_id", "")),
            required_count=data.get("required_count", data.get("count", 1)),
            current_count=data.get("current_count", data.get("current", 0)),
            is_completed=data.get("is_completed", False)
        )


class Quest:
    """
    Quête RPG complète avec objectifs multiples, récompenses d'XP, d'or et d'objets,
    entièrement sérialisable et configurable en JSON.
    """
    def __init__(
        self,
        quest_id: str,
        title: str,
        description: str,
        objectives: List[QuestObjective],
        reward_xp: int = 100,
        reward_gold: int = 0,
        reward_item: Any = None,
        reward_item_id: Optional[str] = None,
        is_completed: bool = False,
        is_claimed: bool = False
    ):
        self.id = quest_id
        self.title = title
        self.description = description
        self.objectives = objectives
        self.reward_xp = reward_xp
        self.reward_gold = reward_gold
        self.reward_item = reward_item
        self.reward_item_id = reward_item_id or (reward_item.id if hasattr(reward_item, "id") else None)
        self.is_completed = is_completed
        self.is_claimed = is_claimed

    def check_completion(self) -> bool:
        if all(obj.is_completed for obj in self.objectives):
            self.is_completed = True
            return True
        return False

    def get_progress_label(self) -> str:
        for obj in self.objectives:
            if not obj.is_completed:
                return f"{obj.description} ({obj.current_count}/{obj.required_count})"
        return "Quête prête à être validée !"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "reward_xp": self.reward_xp,
            "reward_gold": self.reward_gold,
            "reward_item": self.reward_item_id,
            "is_completed": self.is_completed,
            "is_claimed": self.is_claimed,
            "objectives": [obj.to_dict() for obj in self.objectives]
        }

    @classmethod
    def from_dict(cls, data: dict, items_lookup: dict = None) -> "Quest":
        objs = [QuestObjective.from_dict(o) for o in data.get("objectives", [])]
        item_id = data.get("reward_item")
        item_obj = items_lookup.get(item_id) if (items_lookup and item_id) else None

        return cls(
            quest_id=data.get("id", "quest"),
            title=data.get("title", "Quête"),
            description=data.get("description", ""),
            objectives=objs,
            reward_xp=data.get("reward_xp", 100),
            reward_gold=data.get("reward_gold", 0),
            reward_item=item_obj,
            reward_item_id=item_id,
            is_completed=data.get("is_completed", False),
            is_claimed=data.get("is_claimed", False)
        )

    @classmethod
    def from_json(cls, filepath_or_dict: Union[str, dict], items_lookup: dict = None) -> "Quest":
        if isinstance(filepath_or_dict, str):
            with open(filepath_or_dict, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = filepath_or_dict
        return cls.from_dict(data, items_lookup)


class QuestManager:
    """
    Gestionnaire central des quêtes automatisé :
    - Écoute automatique des événements de jeu (kills, dialogues, collectes, etc.).
    - Chargement des quêtes depuis un fichier JSON unique ou multiple.
    - Distribution automatique ou manuelle des récompenses (XP, or, objets).
    """
    def __init__(self, event_bus=None, auto_claim_rewards: bool = False):
        self.quests: Dict[str, Quest] = {}
        self.active_quest_id: Optional[str] = None
        self.event_bus = event_bus
        self.auto_claim_rewards = auto_claim_rewards
        self.player_ref = None

        if self.event_bus:
            self.event_bus.on("entity_killed", self._on_entity_killed)
            self.event_bus.on("npc_talked", self._on_npc_talked)
            self.event_bus.on("item_collected", self._on_item_collected)
            self.event_bus.on("chest_opened", self._on_chest_opened)
            self.event_bus.on("area_entered", self._on_area_entered)

    def bind_player(self, player):
        """Attache la référence du joueur pour la distribution automatique des récompenses."""
        self.player_ref = player

    def add_quest(self, quest: Quest, set_active: bool = True):
        self.quests[quest.id] = quest
        if set_active or not self.active_quest_id:
            self.active_quest_id = quest.id

    def load_from_json(self, filepath: str, items_lookup: dict = None, set_first_active: bool = True) -> int:
        """Charge une ou plusieurs quêtes depuis un fichier JSON."""
        if not os.path.exists(filepath):
            logger.warning("Fichier de quêtes introuvable: %s", filepath)
            return 0

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        loaded = 0
        if isinstance(data, list):
            for q_data in data:
                q = Quest.from_dict(q_data, items_lookup)
                self.add_quest(q, set_active=(set_first_active and loaded == 0))
                loaded += 1
        elif isinstance(data, dict):
            # Soit un dictionnaire de quêtes, soit une seule quête
            if "id" in data and "objectives" in data:
                q = Quest.from_dict(data, items_lookup)
                self.add_quest(q, set_active=set_first_active)
                loaded = 1
            else:
                for q_id, q_data in data.items():
                    if "id" not in q_data:
                        q_data["id"] = q_id
                    q = Quest.from_dict(q_data, items_lookup)
                    self.add_quest(q, set_active=(set_first_active and loaded == 0))
                    loaded += 1
        return loaded

    def get_active_quest(self) -> Optional[Quest]:
        if self.active_quest_id:
            return self.quests.get(self.active_quest_id)
        return None

    def set_active_quest(self, quest_id: str):
        if quest_id in self.quests:
            self.active_quest_id = quest_id

    def claim_reward(self, quest_id: str, player=None) -> Optional[str]:
        """Distribue les récompenses de la quête au joueur."""
        quest = self.quests.get(quest_id)
        target_player = player or self.player_ref
        if not quest or not quest.is_completed or quest.is_claimed or not target_player:
            return None

        quest.is_claimed = True
        msg_parts = []

        if quest.reward_xp > 0:
            target_player.stats.add_xp(quest.reward_xp)
            msg_parts.append(f"+{quest.reward_xp} XP")

        if quest.reward_gold > 0:
            target_player.gold += quest.reward_gold
            msg_parts.append(f"+{quest.reward_gold} Or")

        if quest.reward_item:
            target_player.inventory.add_item(quest.reward_item)
            msg_parts.append(f"{quest.reward_item.name}")

        reward_str = " | ".join(msg_parts)
        if self.event_bus:
            self.event_bus.emit("quest_reward_claimed", quest_id=quest_id, summary=reward_str)

        return f"Quête accomplie : {quest.title} ! Récompenses : {reward_str}"

    def _notify_event(self, event_type: str, entity_id: str, count: int = 1):
        for quest in self.quests.values():
            if quest.is_completed:
                continue

            updated = False
            for obj in quest.objectives:
                if obj.notify(event_type, entity_id, count):
                    updated = True
                    if self.event_bus:
                        self.event_bus.emit("quest_objective_completed", quest_id=quest.id, objective_id=obj.id)

            if updated and quest.check_completion():
                if self.event_bus:
                    self.event_bus.emit("quest_completed", quest_id=quest.id)
                if self.auto_claim_rewards and self.player_ref:
                    self.claim_reward(quest.id, self.player_ref)

    def _on_entity_killed(self, entity_type: str = "", entity_id: str = "", **kwargs):
        self._notify_event("kill", entity_type)
        if entity_id:
            self._notify_event("kill", entity_id)

    def _on_npc_talked(self, npc_name: str = "", **kwargs):
        self._notify_event("talk", npc_name)

    def _on_item_collected(self, item_id: str = "", **kwargs):
        self._notify_event("collect", item_id)

    def _on_chest_opened(self, chest_id: str = "", **kwargs):
        self._notify_event("chest", chest_id)

    def _on_area_entered(self, map_id: str = "", **kwargs):
        self._notify_event("visit", map_id)
