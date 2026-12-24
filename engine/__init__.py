"""
Open RPG Engine - Moteur 2D Pixel Art modulaire, performant et prêt à l'emploi.
"""

from .core import GameEngine
from .scenes import Scene, SceneManager
from .input import InputManager
from .events import EventBus
from .camera import Camera
from .save import SaveSystem

from .graphics.pixel_assets import AssetManager
from .graphics.pixel_font import PixelFont
from .graphics.animation import Animation, AnimationController
from .graphics.lighting import LightingSystem, LightSource

from .world.tilemap import Tilemap, TileLayer, TILE_SIZE
from .world.weather import WeatherSystem
from .world.transitions import TransitionTrigger, ChestObject, PickupItem
from .world.world_manager import WorldManager

from .entities.entity import Entity
from .entities.character import Character
from .entities.player import Player
from .entities.npc import NPC
from .entities.ai import Enemy, BossEnemy

from .rpg.stats import Stats
from .rpg.inventory import Item, ItemCategory, ItemStack, Inventory
from .rpg.equipment import Equipment
from .rpg.combat import MeleeSlash, Projectile, DamageText
from .rpg.dialogue import DialogueChoice, DialogueNode, DialogueTree
from .rpg.quests import Quest, QuestObjective, QuestManager
from .rpg.cutscenes import CutscenePlayer, CutsceneAction, WaitAction, MoveEntityAction, FunctionAction

from .ui.hud import PixelHUD
from .ui.dialogue_ui import PixelDialogueBox
from .ui.inventory_ui import PixelInventoryMenu
from .ui.quest_ui import PixelQuestLogUI

from .audio.sound import SoundManager

__all__ = [
    "GameEngine",
    "Scene",
    "SceneManager",
    "InputManager",
    "EventBus",
    "Camera",
    "SaveSystem",
    "AssetManager",
    "PixelFont",
    "Animation",
    "AnimationController",
    "LightingSystem",
    "LightSource",
    "Tilemap",
    "TileLayer",
    "TILE_SIZE",
    "WeatherSystem",
    "TransitionTrigger",
    "ChestObject",
    "PickupItem",
    "WorldManager",
    "Entity",
    "Character",
    "Player",
    "NPC",
    "Enemy",
    "BossEnemy",
    "Stats",
    "Item",
    "ItemCategory",
    "ItemStack",
    "Inventory",
    "Equipment",
    "MeleeSlash",
    "Projectile",
    "DamageText",
    "DialogueChoice",
    "DialogueNode",
    "DialogueTree",
    "Quest",
    "QuestObjective",
    "QuestManager",
    "CutscenePlayer",
    "CutsceneAction",
    "WaitAction",
    "MoveEntityAction",
    "FunctionAction",
    "PixelHUD",
    "PixelDialogueBox",
    "PixelInventoryMenu",
    "PixelQuestLogUI",
    "SoundManager"
]
