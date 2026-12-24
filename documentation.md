# Official Developer Documentation - Open RPG Engine

Complete and practical guide to developing a 2D Pixel Art role-playing game (RPG) in Python using **Open RPG Engine**.

This documentation exclusively covers the tools, classes, and methods available to developers for building a game, without unnecessary internal implementation details.

---

## 📑 Table of Contents

1. [Getting Started & Game Architecture](#1-getting-started--game-architecture)
2. [Core Engine (`GameEngine`)](#2-core-engine-gameengine)
3. [Scene Management (`Scene` & `SceneManager`)](#3-scene-management-scene--scenemanager)
4. [Controls & Input (`InputManager`)](#4-controls--input-inputmanager)
5. [Decoupled Event System (`EventBus`)](#5-decoupled-event-system-eventbus)
6. [Graphics, Sprites & Animations](#6-graphics-sprites--animations)
7. [2D Camera (`Camera`)](#7-2d-camera-camera)
8. [World Maps & Environments (`Tilemap` & `WorldManager`)](#8-world-maps--environments-tilemap--worldmanager)
9. [World Objects & Triggers (`Transitions`, `Chests`, `Pickups`)](#9-world-objects--triggers-transitions-chests-pickups)
10. [Characters & Entities (`Character`, `Player`, `NPC`, `Enemy`, `BossEnemy`)](#10-characters--entities-character-player-npc-enemy-bossenemy)
11. [RPG System: Stats, Inventory & Equipment](#11-rpg-system-stats-inventory--equipment)
12. [Combat System (Melee, Spells & Damage)](#12-combat-system-melee-spells--damage)
13. [JSON Dialogue System (`DialogueTree`)](#13-json-dialogue-system-dialoguetree)
14. [JSON Quest System (`QuestManager`)](#14-json-quest-system-questmanager)
15. [Ready-to-Use User Interfaces (HUD, Menus, Quest Log)](#15-ready-to-use-user-interfaces-hud-menus-quest-log)
16. [Audio System (`SoundManager`)](#16-audio-system-soundmanager)
17. [Saving & Persistence (`SaveSystem`)](#17-saving--persistence-savesystem)
18. [Atmosphere: Lighting & Weather](#18-atmosphere-lighting--weather)

---

## 1. Getting Started & Game Architecture

All engine modules can be imported directly from the root `engine` package:

```python
from engine import (
    GameEngine, Scene, Camera, Player, NPC, Enemy,
    Tilemap, QuestManager, DialogueTree, SaveSystem, SoundManager
)
```

A typical project is organized as follows:

- **Entry Point** (`main.py`): initializes `GameEngine` and starts the first scene.
- **Scenes / Logic Directory** (`game/`): contains your game scenes, menus, and dungeons.
- **Assets Directory** (`assets/`): contains images, spritesheets, music, JSON quests, and dialogue files.

---

## 2. Core Engine (`GameEngine`)

### Purpose

`GameEngine` initializes the display window, manages the main game loop and frame rate (FPS), and provides a low-resolution virtual canvas that is scaled in real time using an ultra-sharp *nearest-neighbor* filter for authentic Pixel Art rendering.

### Constructor Parameters

- `virtual_width` *(int, default: 384)*: internal pixel resolution width.
- `virtual_height` *(int, default: 216)*: internal pixel resolution height.
- `scale` *(int, default: 3)*: window scaling factor (e.g., 384x216 x3 = 1152x648).
- `fps` *(int, default: 60)*: maximum frame rate.
- `title` *(str, default: "Open RPG Pixel Engine")*: window title.

### Useful Properties & Methods

- `engine.scenes`: scene manager (`SceneManager`).
- `engine.input`: input manager (`InputManager`).
- `engine.events`: event bus (`EventBus`).
- `engine.audio`: audio manager (`SoundManager`).
- `engine.assets`: texture manager (`AssetManager`).
- `engine.canvas`: virtual `pygame.Surface` on which scenes are rendered.
- `engine.run()`: starts the game loop.
- `engine.set_title(title)`: changes the window title.

```python
engine = GameEngine(virtual_width=384, virtual_height=216, scale=3, title="Mon Jeu")
engine.run()
```

---

## 3. Scene Management (`Scene` & `SceneManager`)

### Purpose

Allows you to structure your game into distinct states (title screen, village gameplay scene, dungeon, ending screen).

### Base Class `Scene`

To create a scene, inherit from `Scene` and implement the methods you need:

- `on_enter(**kwargs)`: called when the scene becomes active.
- `on_exit()`: called when the scene is exited.
- `handle_event(event)`: receives raw Pygame events (`pygame.KEYDOWN`, mouse clicks, etc.).
- `update(dt)`: updates the game logic every frame (`dt` = elapsed time in seconds).
- `render(surface)`: draws elements onto the virtual canvas.

### Scene Switching

To switch from one scene to another:

```python
engine.scenes.change_scene(ma_nouvelle_scene, param1=valeur)
```

---

## 4. Controls & Input (`InputManager`)

Accessible through `engine.input`, this system abstracts physical keys into in-game actions.

### Default Configured Actions

- `move_up`: Z, Up Arrow
- `move_down`: S, Down Arrow
- `move_left`: Q, Left Arrow
- `move_right`: D, Right Arrow
- `attack`: Space, Left Mouse Button
- `cast`: F, Right Mouse Button
- `interact`: E, Enter
- `inventory`: I, Tab
- `pause`: Escape

### Useful Methods

- `get_movement_vector() -> pygame.Vector2`: returns a normalized `(x, y)` vector based on the directional keys currently pressed (ideal for movement).
- `is_action_pressed(action_name: str) -> bool`: checks whether an action is currently being held down.
- `is_action_just_pressed(action_name: str) -> bool`: checks whether an action was pressed during the current frame.
- `mouse_pos_virtual -> tuple[int, int]`: current mouse cursor coordinates mapped to the pixel grid of the virtual canvas.
- `bind_key(action_name: str, key_code: int)`: reconfigures or adds a key binding for an action.

---

## 5. Decoupled Event System (`EventBus`)

Accessible through `engine.events`, the EventBus allows different subsystems to communicate without being tightly coupled (e.g., when a monster dies, the quest system is automatically notified).

### Useful Methods

- `on(event_name: str, callback: Callable)`: subscribes to an event.
- `off(event_name: str, callback: Callable)`: unsubscribes from an event.
- `emit(event_name: str, **kwargs)`: triggers an event and passes data along with it.

```python
# Listen for an event
engine.events.on("entity_killed", mon_callback)

# Emit an event
engine.events.emit("entity_killed", entity_type="slime", gold_earned=10)
```

---

## 6. Graphics, Sprites & Animations

### 6.1 `AssetManager`

Central texture registry designed to prevent crashes: if a requested image does not exist, a magenta/black safety checkerboard is automatically displayed.

- `AssetManager.load_directory(path: str)`: automatically loads all images and spritesheets from a directory.
- `AssetManager.load_image(key: str, filepath: str)`: loads an individual image under a specified key.
- `AssetManager.load_spritesheet(filepath, frame_width, frame_height, key_prefix)`: splits a spritesheet into frames registered under `{key_prefix}_{index}`.
- `AssetManager.register_surface(key: str, surface: pygame.Surface)`: registers a surface created programmatically in memory.
- `AssetManager.get(key: str, default_size=(16, 16))`: retrieves a surface using its key.
- `AssetManager.purge_unused()`: frees unused textures from memory.

#### Automatic Naming Convention

Naming a file `name_WxH.png` (e.g., `hero_16x16.png`) allows the engine to split it automatically without requiring any additional code.

### 6.2 `AnimationController`

Manages an entity's animation states (`idle`, `walk`, etc.) and automatically adapts to its direction.

- `AnimationController.auto(sprite_name: str, profile="4dir")`: automatically configures all animations based on a sprite name.
- Available profiles:
  - `"4dir"` *(default)*: 4-direction top-down view (`down`, `up`, `left`, `right`). If the left-facing direction is not provided, it is automatically generated by horizontally flipping the right-facing animation.
  - `"8dir"`: 8-direction movement, with automatic fallback to the 4 cardinal directions when diagonal animations are missing.
  - `"sideview"`: side-view profile with automatic horizontal flipping.

---

## 7. 2D Camera (`Camera`)

### Purpose

Allows you to center the view on the player using smooth tracking (lerp), restrict camera movement to the map boundaries, and produce impact effects (*screen shake*).

### Useful Methods

- `Camera(viewport_width: int, viewport_height: int)`: constructor.
- `set_bounds(width: int, height: int)`: defines the total map size in pixels to prevent the camera from moving outside the environment.
- `follow(target_rect: pygame.Rect, instant: bool = False)`: smoothly follows the target rectangle (or instantly when teleporting).
- `add_shake(magnitude: float, duration: float)`: triggers a screen shake (e.g., when an attack hits).
- `apply(rect: pygame.Rect) -> pygame.Rect`: converts a world rectangle into screen display coordinates.
- `screen_to_world(pos: tuple[int, int]) -> tuple[int, int]`: converts screen coordinates (e.g., mouse position) into world coordinates.

```python
camera = Camera(384, 216)
camera.set_bounds(tilemap.pixel_width, tilemap.pixel_height)
camera.follow(player.rect)
camera.update(dt)
```

---

## 8. World Maps & Environments (`Tilemap` & `WorldManager`)

### 8.1 `Tilemap`

Supports multi-layer maps:

- `ground`: base ground layer (grass, tiles, dirt).
- `detail`: ground decorations (flowers, paths, carpets).
- `solid`: impassable obstacles that generate collisions.
- `fringe`: roofs and canopies rendered **above** characters to create depth.

#### Creating Maps

1. **Using Tiled Map Editor (Recommended)**:

   ```python
   tilemap = Tilemap.from_tiled_json("maps/village.json")
   ```

   Reads files exported from Tiled (`.json` or `.tmj`), splits tilesets, configures animated tiles, and automatically extracts objects (spawn points, doors, chests).

2. **Using ASCII Grids (Ideal for Rapid Prototyping)**:

   ```python
   tilemap = Tilemap.from_ascii(
       map_id="demo",
       layers={
           "ground": ["....", "...."],
           "solid":  ["####", "#..#"]
       },
       legend={".": "tile_grass", "#": "tile_wall"}
   )
   ```

#### Useful Methods

- `get_nearby_solid_rects(query_rect) -> list[pygame.Rect]`: returns only solid obstacles located immediately around an entity (fast O(1) spatial query).
- `get_spawn_point() -> tuple[int, int]`: returns the position of the spawn point defined in the map.
- `render_ground(surface, camera)`: renders the ground and solid layers with camera visibility culling.
- `render_fringe(surface, camera)`: renders the upper layer (roofs/trees) above entities.

### 8.2 `WorldManager`

Simplifies the management of multiple maps and their transitions:

- `register_map(map_id, tilemap_or_path, weather="none", npcs=[], chests=[])`: registers an area.
- `change_map(map_id, player, spawn_pos=None)`: teleports the player, changes the active map, recalibrates the camera, and applies the associated weather.

---

## 9. World Objects & Triggers (`Transitions`, `Chests`, `Pickups`)

### `TransitionTrigger`

A transition zone between different maps:

```python
door = TransitionTrigger(
    rect=pygame.Rect(160, 0, 32, 16),
    target_map_id="foret",
    target_spawn=(20, 100),
    required_item_id="cle_foret",      # Optional
    lock_message="La grille est fermée à clé."
)
```

### `ChestObject`

An interactive treasure chest:

```python
chest = ChestObject(
    chest_id="coffre_1",
    x=80, y=90,
    item=ma_potion,
    gold=50
)

# Opening the chest through interaction
opened, message = chest.open(player)
```

### `PickupItem`

A floating ground item that can be collected on contact:

```python
pickup = PickupItem(item=ma_potion, x=120, y=80, quantity=1, auto_pickup=True)
pickup.check_pickup(player)  # Automatically collects the item if a collision occurs
```

---

## 10. Characters & Entities (`Character`, `Player`, `NPC`, `Enemy`, `BossEnemy`)

All moving entities inherit from `Character` and feature automatic depth sorting (Y-axis): entities positioned lower on the screen are naturally rendered in front of those positioned higher up.

### 10.1 `Character` (Base Class)

- **Sprite-independent hitbox**: configurable through `hitbox_size=(w, h)` and `hitbox_offset=(ox, oy)`. Allows you to use a large sprite with a smaller collision box positioned around the feet.
- **Movement with wall sliding**:

  ```python
  char.move_with_collision(dt, tilemap)
  ```

  Allows the character to naturally slide along walls without getting stuck.

### 10.2 `Player` (The Player)

Create a player in a single line:

```python
player = Player(x=80, y=110, sprite="hero", speed=95.0)
```

Ready-to-use features:

- `player.melee_attack() -> MeleeSlash`: performs a sword attack in the direction the player is facing.
- `player.cast_spell() -> Projectile`: launches a magical projectile while consuming Mana.
- `player.inventory`: the player's inventory.
- `player.equipment`: equipped items (weapon, wand, armor).
- `player.stats`: health points, mana, attack, defense, level, XP.
- `player.interaction_rect`: interaction rectangle positioned in front of the character.

### 10.3 `NPC` (Non-Player Character)

```python
npc = NPC(
    x=100, y=80,
    name="Sage Eldrin",
    sprite="npc_elder",
    dialogue="dialogues/eldrin.json",   # JSON path or DialogueTree object
    can_wander=True                     # Random wandering
)
```

### 10.4 `Enemy` & `BossEnemy` (Enemies & Bosses)

```python
# Standard enemy with player detection and pursuit
enemy = Enemy("slime_1", x=150, y=80, enemy_type="slime", hp=35, attack=10, xp_reward=25)

# Multi-phase arena boss with an enraged phase below 50% HP
boss = BossEnemy("boss_1", x=200, y=100, name="Gardien", hp=200, attack=20)
```

- `enemy.update_ai(dt, player.rect, tilemap)`: handles enemy detection, pathfinding, and physical collisions.
- `enemy.take_hit(damage, knockback_dir)`: applies damage with physical knockback.

---

## 11. RPG System: Stats, Inventory & Equipment

### 11.1 Statistics (`Stats`)

Manages an entity's evolving attributes:

- `stats.hp`, `stats.max_hp`
- `stats.mp`, `stats.max_mp` (with configurable automatic regeneration)
- `stats.attack`, `stats.defense` (including equipment bonuses)
- `stats.level`, `stats.xp`
- `stats.heal(amount)` / `stats.restore_mp(amount)`
- `stats.take_damage(raw_damage)`
- `stats.add_xp(amount)`: handles progression and automatic level-ups.

### 11.2 Items (`Item` & `ItemCategory`)

Available categories: `CONSUMABLE`, `WEAPON`, `ARMOR`, `WAND`, `KEY`.

```python
from engine import Item, ItemCategory

potion = Item(
    item_id="potion_heal",
    name="Potion de Soin",
    description="Restaure 40 PV.",
    category=ItemCategory.CONSUMABLE,
    value=40
)
```

### 11.3 Inventory & Equipment (`Inventory` & `Equipment`)

```python
# Add or check items
player.inventory.add_item(potion, quantity=2)
player.inventory.has_item("potion_heal")

# Equip a weapon or armor
player.equipment.equip(epee, player.stats)
```

---

## 12. Combat System (Melee, Spells & Damage)

Ready-to-use visual effect and damage components:

- `MeleeSlash(origin, aim_dir, damage, reach)`: directional sweeping sword attack.
- `Projectile(x, y, direction, speed, damage, sprite_key)`: magical projectile or ballistic arrow that stops when hitting solid obstacles.
- `DamageText(x, y, damage, color)`: floating Pixel Art damage number with gradual disappearance.

---

## 13. JSON Dialogue System (`DialogueTree`)

### Dialogue JSON Format

Create a `.json` file containing your dialogue lines, choices, conditions, and actions:

```json
{
  "root": "start",
  "nodes": {
    "start": {
      "speaker": "Sage Eldrin",
      "text": "Bienvenue voyageur. Veux-tu une arme pour explorer les bois ?",
      "choices": [
        {"text": "Oui s'il vous plaît !", "target": "gift", "condition": null},
        {"text": "Non merci, je me débrouille.", "target": null}
      ]
    },
    "gift": {
      "speaker": "Sage Eldrin",
      "text": "Prends cette épée !",
      "choices": [
        {"text": "Merci !", "target": null, "action": "give_sword"}
      ]
    }
  }
}
```

### Using It in Code

```python
# Direct loading
tree = DialogueTree.from_json("dialogues/eldrin.json")

# Start the dialogue in the dialogue interface
dialogue_box.start_dialogue(tree)
```

Supported conditions in text format:

- `"min_gold:20"`: available if the player has at least 20 gold coins.
- `"has_item:item_name"`: available if the player owns the specified item.

---

## 14. JSON Quest System (`QuestManager`)

### Quest JSON Format

```json
[
  {
    "id": "quest_foret",
    "title": "Chasse aux Gobelins",
    "description": "Éliminer 3 gobelins menaçant le village.",
    "reward_xp": 150,
    "reward_gold": 50,
    "reward_item": "potion_heal",
    "objectives": [
      {
        "id": "obj_kill",
        "description": "Vaincre des gobelins",
        "type": "kill",
        "target": "goblin",
        "count": 3
      }
    ]
  }
]
```

### Supported Objective Types

- `"kill"`: defeat an entity (e.g., `target: "goblin"` or `target: "*"` for any monster).
- `"talk"`: talk to an NPC (`target: "Sage Eldrin"`).
- `"collect"`: collect an item (`target: "potion_heal"`).
- `"chest"`: open a chest (`target: "coffre_crypte"`).
- `"visit"`: explore a map (`target: "crypte"`).

### Using It in Code

```python
quest_mgr = QuestManager(event_bus=engine.events, auto_claim_rewards=True)
quest_mgr.bind_player(player)

# Load the file
quest_mgr.load_from_json("quests.json", items_lookup=mes_items)
```

Thanks to its connection with the `EventBus`, defeating an enemy or talking to an NPC automatically updates the quest and distributes its rewards.

---

## 15. Ready-to-Use User Interfaces (HUD, Menus, Quest Log)

All interfaces are rendered entirely in Pixel Art and do not require any mandatory external graphical assets.

### 15.1 `PixelHUD` (Heads-Up Display)

Displays HP/MP bars, level, active quest, Boss health bar, and temporary notifications (toasts).

```python
hud = PixelHUD(virtual_width, virtual_height)
hud.show_toast("Objet obtenu : Épée de Fer !", duration=3.0)
hud.render(surface, player, active_quest=quest_mgr.get_active_quest(), active_boss=mon_boss)
```

### 15.2 `PixelDialogueBox` (Dialogue Box)

Decorative dialogue box featuring speaker name display and response choice selection.

```python
dialogue_box = PixelDialogueBox(virtual_width, virtual_height)
dialogue_box.start_dialogue(tree)
dialogue_box.render(surface, game_context)
```

### 15.3 `PixelInventoryMenu` (Inventory Menu)

Complete inventory menu displaying carried items, statistics, gold, and equipment (can be opened using `toggle()`).

```python
inv_menu = PixelInventoryMenu(virtual_width, virtual_height)
inv_menu.toggle()
inv_menu.render(surface, player)
```

### 15.4 `PixelQuestLogUI` (Quest Log)

Dedicated menu displaying the list of ongoing and completed quests, including checked objectives and rewards.

```python
quest_log = PixelQuestLogUI(virtual_width, virtual_height)
quest_log.toggle()
quest_log.render(surface, quest_mgr)
```

---

## 16. Audio System (`SoundManager`)

Accessible through `engine.audio`.

### Independent Volume Controls

```python
# Volumes range from 0.0 to 1.0
engine.audio.set_volumes(master=1.0, sfx=0.8, music=0.6)
```

### Sound Effects (SFX)

- `load_sound(key: str, filepath: str)`: loads a `.wav` or `.ogg` file.
- `load_directory(dir_path: str)`: automatically loads all sound effects from a directory.
- `play_sfx(sound_name: str, volume: float = 1.0)`: plays a sound effect.

### Background Music (Streaming)

- `play_music(filepath: str, loop: bool = True, volume: float = 1.0)`: starts streaming background music (mp3, ogg).
- `stop_music()`, `pause_music()`, `resume_music()`

### Procedural Retro 8-bit Synthesizer (No Audio Files)

Allows you to add retro sound effects through code without requiring audio files:

```python
# Create a retro impact sound
engine.audio.register_synth_sound("hit", duration=0.10, start_freq=200, end_freq=50, wave_type="square")
engine.audio.play_sfx("hit")
```

---

## 17. Saving & Persistence (`SaveSystem`)

`SaveSystem` implements atomic writing (using a temporary file followed by replacement) to prevent data corruption in case of interruption.

### Basic Saving

```python
# Save
SaveSystem.save_game("savegame.json", donnees_dict)

# Load
donnees = SaveSystem.load_game("savegame.json")

# Check existence
if SaveSystem.has_save("savegame.json"):
    pass
```

### Save Slots

```python
SaveSystem.save_slot(slot_number=1, game_state=donnees_dict)
donnees = SaveSystem.load_slot(slot_number=1)
```

---

## 18. Atmosphere: Lighting & Weather

### 18.1 Dynamic 2D Lighting (`LightingSystem` & `LightSource`)

Handles a gradual day/night cycle and light halos (dungeon torches, player's lantern).

```python
lighting = LightingSystem(virtual_width, virtual_height)

# Add a flickering torch
lighting.add_light(LightSource(x=100, y=80, radius=50, color=(255, 140, 40)))
lighting.render(surface, camera, player_screen_pos=(x, y))
```

### 18.2 Particle Weather (`WeatherSystem`)

Handles lightweight visual atmospheric effects:

- Supported types: `"none"`, `"leaves"` (autumn leaves), `"embers"` (dungeon embers), `"rain"` (rain), `"snow"` (snow).

```python
weather = WeatherSystem(virtual_width, virtual_height)
weather.set_weather("leaves")
weather.update(dt)
weather.render(surface)
```

---

## 💡 Complete Example: "My First RPG" in 50 Lines

Here is a complete script demonstrating how to combine all these systems to create a functional game:

```python
from engine import (
    GameEngine, Scene, Camera, Player, NPC, Enemy,
    Tilemap, QuestManager, Quest, DialogueTree,
    PixelHUD, PixelDialogueBox, PixelQuestLogUI
)
import pygame

class GamePlayScene(Scene):
    def __init__(self, engine):
        super().__init__(engine)
        self.camera = Camera(engine.virtual_width, engine.virtual_height)
        self.hud = PixelHUD(engine.virtual_width, engine.virtual_height)
        self.dialogue_box = PixelDialogueBox(engine.virtual_width, engine.virtual_height)
        self.quest_log = PixelQuestLogUI(engine.virtual_width, engine.virtual_height)

        # 1. Tile-based map
        self.tilemap = Tilemap.from_ascii(
            map_id="demo",
            layers={
                "ground": ["...................."] * 10,
                "solid":  ["####################"] + ["#..................#"] * 8 + ["####################"]
            },
            legend={".": "tile_grass", "#": "tile_wall"}
        )
        self.camera.set_bounds(self.tilemap.pixel_width, self.tilemap.pixel_height)

        # 2. Player created in one line
        self.player = Player(x=40, y=40, sprite="hero")

        # 3. NPC with dialogue
        dialogue = DialogueTree.from_dict({
            "root": "start",
            "nodes": {
                "start": {
                    "speaker": "Guide",
                    "text": "Bienvenue ! Chasse le slime dans l'enclos.",
                    "choices": [{"text": "C'est parti !", "target": None}]
                }
            }
        })
        self.npc = NPC(x=80, y=40, name="Guide", dialogue_tree=dialogue)

        # 4. Enemy
        self.enemy = Enemy("slime_1", x=160, y=60, enemy_type="slime")

        # 5. Quest connected to events
        self.quest_mgr = QuestManager(event_bus=engine.events, auto_claim_rewards=True)
        self.quest_mgr.bind_player(self.player)
        self.quest_mgr.add_quest(Quest.from_dict({
            "id": "q1",
            "title": "Chasse au slime",
            "description": "Vaincre 1 slime",
            "reward_xp": 100,
            "reward_gold": 50,
            "objectives": [{"id": "o1", "description": "Tuer 1 slime", "type": "kill", "target": "slime", "count": 1}]
        }))

    def handle_event(self, event):
        if self.dialogue_box.is_active:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_e, pygame.K_RETURN, pygame.K_SPACE):
                should_close, _ = self.dialogue_box.tree.choose(self)
                if should_close:
                    self.dialogue_box.close()
            return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_j, pygame.K_l):
                self.quest_log.toggle()
            elif event.key in (pygame.K_e, pygame.K_RETURN):
                if self.player.interaction_rect.colliderect(self.npc.rect):
                    self.dialogue_box.start_dialogue(self.npc.dialogue_tree)

    def update(self, dt):
        if self.dialogue_box.is_active or self.quest_log.is_open:
            return

        # Movement and O(1) collisions
        self.player.velocity = self.engine.input.get_movement_vector()
        self.player.move_with_collision(dt, self.tilemap)
        self.player.update(dt)

        if self.enemy.stats.hp > 0:
            self.enemy.update_ai(dt, self.player.rect, self.tilemap)

        self.camera.follow(self.player.rect)
        self.camera.update(dt)

    def render(self, surface):
        self.tilemap.render_ground(surface, self.camera)
        self.npc.render(surface, self.camera, show_prompt=self.player.interaction_rect.colliderect(self.npc.rect))
        if self.enemy.stats.hp > 0:
            self.enemy.render(surface, self.camera)
        self.player.render(surface, self.camera)
        self.tilemap.render_fringe(surface, self.camera)

        self.hud.render(surface, self.player, active_quest=self.quest_mgr.get_active_quest())
        self.dialogue_box.render(surface, self)
        self.quest_log.render(surface, self.quest_mgr)

def main():
    engine = GameEngine(virtual_width=320, virtual_height=180, scale=3, title="Mon Premier RPG")
    engine.scenes.change_scene(GamePlayScene(engine))
    engine.run()

if __name__ == "__main__":
    main()
```
