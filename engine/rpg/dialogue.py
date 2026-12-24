import json
import os
import logging
from typing import Callable, Any, Optional, Union, Dict, List

logger = logging.getLogger("OpenRPG.Dialogue")

class DialogueChoice:
    """Option de réponse sélectionnable par le joueur."""
    def __init__(
        self,
        text: str,
        target_node_id: Optional[str] = None,
        action_name: Optional[str] = None,
        condition: Optional[Union[Callable[[Any], bool], str]] = None
    ):
        self.text = text
        self.target_node_id = target_node_id
        self.action_name = action_name
        self.condition = condition

    def is_available(self, game_context) -> bool:
        if not self.condition:
            return True

        if callable(self.condition):
            return self.condition(game_context)

        # Conditions sous forme de chaîne simple (ex: 'has_item:key', 'min_gold:50')
        if isinstance(self.condition, str):
            cond_str = self.condition.strip()
            if cond_str.startswith("has_item:"):
                item_id = cond_str.split(":", 1)[1]
                player = getattr(game_context, "player", game_context)
                return bool(player and hasattr(player, "inventory") and player.inventory.has_item(item_id))

            elif cond_str.startswith("min_gold:"):
                val = int(cond_str.split(":", 1)[1])
                player = getattr(game_context, "player", game_context)
                return bool(player and hasattr(player, "gold") and player.gold >= val)

        return True

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "target": self.target_node_id,
            "action": self.action_name,
            "condition": self.condition if isinstance(self.condition, str) else None
        }


class DialogueNode:
    """Nœud de dialogue contenant la réplique du personnage et ses choix."""
    def __init__(
        self,
        node_id: str,
        speaker: str,
        text: str,
        choices: Optional[List[DialogueChoice]] = None,
        on_enter_action: Optional[str] = None
    ):
        self.id = node_id
        self.speaker = speaker
        self.text = text
        self.choices = choices or []
        self.on_enter_action = on_enter_action

    def to_dict(self) -> dict:
        return {
            "speaker": self.speaker,
            "text": self.text,
            "on_enter_action": self.on_enter_action,
            "choices": [c.to_dict() for c in self.choices]
        }


class DialogueTree:
    """
    Arbre de dialogue narratif à embranchements avec conditions, actions et configuration JSON :
    - Chargement direct depuis un fichier ou dictionnaire JSON.
    - Navigation au clavier / manette.
    - Évaluation automatique des conditions de visibilité.
    """
    def __init__(self, root_id: str, nodes: Dict[str, DialogueNode]):
        self.root_id = root_id
        self.nodes = nodes
        self.current_node: Optional[DialogueNode] = nodes.get(root_id)
        self.selected_index = 0

    def reset(self):
        self.current_node = self.nodes.get(self.root_id)
        self.selected_index = 0

    def get_valid_choices(self, game_context) -> List[DialogueChoice]:
        if not self.current_node or not self.current_node.choices:
            return []
        return [c for c in self.current_node.choices if c.is_available(game_context)]

    def select_next(self, total: int):
        if total > 0:
            self.selected_index = (self.selected_index + 1) % total

    def select_prev(self, total: int):
        if total > 0:
            self.selected_index = (self.selected_index - 1) % total

    def choose(self, game_context) -> tuple[bool, Optional[str]]:
        """
        Valide le choix sélectionné.
        Renvoie : (doit_fermer_la_boite, nom_action_a_declencher)
        """
        valid_choices = self.get_valid_choices(game_context)
        if not valid_choices:
            return True, None

        self.selected_index = max(0, min(self.selected_index, len(valid_choices) - 1))
        choice = valid_choices[self.selected_index]
        action = choice.action_name
        target = choice.target_node_id

        if not target or target not in self.nodes:
            return True, action

        self.current_node = self.nodes[target]
        self.selected_index = 0
        return False, action

    def to_dict(self) -> dict:
        return {
            "root": self.root_id,
            "nodes": {nid: node.to_dict() for nid, node in self.nodes.items()}
        }

    @classmethod
    def from_dict(cls, data: dict) -> "DialogueTree":
        root = data.get("root", "start")
        nodes_data = data.get("nodes", {})
        nodes = {}

        for nid, n_info in nodes_data.items():
            speaker = n_info.get("speaker", "Inconnu")
            text = n_info.get("text", "")
            on_enter = n_info.get("on_enter_action")
            raw_choices = n_info.get("choices", [])

            choices = []
            for c in raw_choices:
                choices.append(DialogueChoice(
                    text=c.get("text", "..."),
                    target_node_id=c.get("target") or c.get("target_node_id"),
                    action_name=c.get("action") or c.get("action_name"),
                    condition=c.get("condition")
                ))

            nodes[nid] = DialogueNode(
                node_id=nid,
                speaker=speaker,
                text=text,
                choices=choices,
                on_enter_action=on_enter
            )

        return cls(root_id=root, nodes=nodes)

    @classmethod
    def from_json(cls, filepath_or_dict: Union[str, dict]) -> "DialogueTree":
        """Charge un arbre de dialogue depuis un fichier ou un dictionnaire JSON."""
        if isinstance(filepath_or_dict, str):
            if not os.path.exists(filepath_or_dict):
                logger.warning("Fichier de dialogue introuvable: %s", filepath_or_dict)
                # Nœud fallback par défaut
                fallback_node = DialogueNode("start", "Inconnu", "...", [])
                return cls("start", {"start": fallback_node})

            with open(filepath_or_dict, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = filepath_or_dict

        return cls.from_dict(data)
