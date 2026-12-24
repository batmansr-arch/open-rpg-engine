# Complete Developer Manual: Open RPG Engine (2D Pixel Art)

Welcome to the official **Open RPG Engine** documentation. This guide covers the engine's modular architecture, its strict asset-agnostic design (an engine completely free of predefined assets), as well as the complete integration pipeline for all types of resources (character spritesheets, tilesets, maps, sound effects (SFX), music).

---

## 📑 Table of Contents

1. [Philosophy: A 100% Asset-Free Engine](#1-philosophy-a-100-asset-free-engine)
2. [Asset Integration Pipeline (Images, Spritesheets & Animations)](#2-asset-integration-pipeline-images-spritesheets--animations)
   - [Loading Images and Splitting Spritesheets](#loading-images-and-splitting-spritesheets)
   - [Character & Entity Animation System](#character--entity-animation-system)
   - [Fallback Mechanism (Secure Checkerboard Placeholder)](#fallback-mechanism-secure-checkerboard-placeholder)
3. [Universal Map Creation Pipeline (Tilemap)](#3-universal-map-creation-pipeline-tilemap)
   - [Method 1: ASCII Grid Maps (Ideal for Prototyping)](#method-1-ascii-grid-maps-ideal-for-prototyping)
   - [Method 2: 2D Matrices](#method-2-2d-matrices)
   - [Method 3: JSON Import / Export (Editor Compatible)](#method-3-json-import--export-editor-compatible)
   - [Animated Tiles (Water, Lava, Torches)](#animated-tiles-water-lava-torches)
4. [Audio Pipeline: Sound Effects (SFX) and Music](#4-audio-pipeline-sound-effects-sfx-and-music)
   - [Loading External Audio Files (.wav, .ogg, .mp3)](#loading-external-audio-files-wav-ogg-mp3)
   - [Procedural 8-bit Synthesizer (No External Files)](#procedural-8-bit-synthesizer-no-external-files)
5. [Tutorial: Creating a New RPG with the Engine](#5-tutorial-creating-a-new-rpg-with-the-engine)
6. [Comprehensive API Reference by Module](#6-comprehensive-api-reference-by-module)
7. [Open Source & Deployment Guidelines](#7-open-source--deployment-guidelines)

---

## 1. Philosophy: A 100% Asset-Free Engine

In accordance with the initial vision defined in `idee.txt`:

> *"The engine must be completely empty from the start: no universe, no story, no predefined characters or content."*

- The `engine/` directory contains **no sprites, no sounds, and no hardcoded hero or environment names**.
- All resources (graphics, animations, sounds, quests, monsters) are injected by the game itself (`game/`).
- The engine only provides abstractions, memory management, physical collision calculations, pixel art rendering, the EventBus, the camera, and game systems.

---

## 2. Asset Integration Pipeline (Images, Spritesheets & Animations)

The `engine.graphics.pixel_assets.AssetManager` module serves as a universal registry for all 2D textures used by the game.

### Loading Images and Splitting Spritesheets

#### 1. Loading an Individual Image

```python
from engine.graphics.pixel_assets import AssetManager

# Loads 'assets/tiles/grass.png' with a transparent alpha channel
AssetManager.load_image(key="tile_grass", filepath="assets/tiles/grass.png")

# Loads an image using a transparency color (ColorKey)
AssetManager.load_image(key="mon_sprite", filepath="assets/hero.bmp", colorkey=(255, 0, 255))
```

#### 2. Automatically Splitting a Sprite Sheet (Spritesheet)

If you have an image containing multiple aligned frames (e.g., 4 columns x 4 rows of 16x16 pixels):

```python
# Automatically splits and registers: "hero_walk_0", "hero_walk_1", "hero_walk_2", etc.
keys = AssetManager.load_spritesheet(
    filepath="assets/characters/hero_walk.png",
    frame_width=16,
    frame_height=16,
    key_prefix="hero_walk"
)
```

#### 3. Registering Surfaces Created by Code (e.g., Procedurally Generated)

```python
import pygame

surface = pygame.Surface((16, 16), pygame.SRCALPHA)
pygame.draw.circle(surface, (255, 80, 20), (8, 8), 6)
AssetManager.register_surface("mon_projectile", surface)
```

---

### Character & Entity Animation System

The `AnimationController` (located in `engine.graphics.animation`) allows any entity (player, monsters, NPCs) to be animated with any number of directions and states.

```python
from engine.graphics.animation import AnimationController, Animation

# 1. Create the controller
animator = AnimationController()

# 2. Add animations using asset keys
animator.add_animation("idle_down", Animation(frames=["hero_down_0"], frame_duration=1.0))
animator.add_animation("walk_down", Animation(frames=["hero_down_0", "hero_down_1"], frame_duration=0.18))
animator.add_animation("walk_up",   Animation(frames=["hero_up_0", "hero_up_1"], frame_duration=0.18))
animator.add_animation("attack",    Animation(frames=["hero_atk_0", "hero_atk_1", "hero_atk_2"], frame_duration=0.10, loop=False))

# 3. Or directly split a spritesheet row in memory
animator.add_animation("spell_cast", Animation.from_spritesheet(sheet_surf, row=2, num_frames=4, frame_width=16, frame_height=16))

# 4. Assign the animator to the player or a monster
from engine.entities.player import Player
player = Player(x=100, y=100, animator=animator)
```

---

### Fallback Mechanism (Secure Checkerboard Placeholder)

If the game attempts to display a texture that has not yet been created or is missing, **the engine never crashes**: it returns a standard magenta and black checkerboard (`AssetManager.get_placeholder`). This allows developers to test their gameplay even before the final graphics have been completed.

---

## 3. Universal Map Creation Pipeline (Tilemap)

Open RPG Engine allows you to create maps of any size using 3 extremely simple methods:

### Method 1: ASCII Grid Maps (Ideal for Prototyping)

This method allows you to design levels directly in the source code using text characters:

```python
from engine.world.tilemap import Tilemap

layers = {
    "ground": [
        "................",
        "................",
        "................"
    ],
    "solid": [
        "################",
        "#..............#",
        "################"
    ],
    "detail": [
        "  F           F ",
        "                ",
        "                "
    ]
}

# The legend associates each character with a registered texture
legend = {
    ".": "tile_grass",
    "#": "tile_wall_stone",
    "F": "tile_flowers"
}

# Automatically generates the map, layers, and collision mesh
map_village = Tilemap.from_ascii("village", layers, legend, tile_size=16)
```

In the `solid` layer, spaces `' '` and periods `'.'` are automatically treated as empty, traversable space.

---

### Method 2: 2D Matrices

```python
ground_matrix = [
    ["grass", "grass", "dirt"],
    ["grass", "dirt",  "dirt"]
]
solid_matrix = [
    ["wall", "wall", ""],
    ["",     "",     ""]
]

map_foret = Tilemap.from_matrices(
    map_id="foret",
    ground=ground_matrix,
    solid=solid_matrix,
    tile_size=16
)
```

---

### Method 3: JSON Import / Export (Editor Compatible)

You can save and load your maps using JSON files:

```python
# Save
map_village.to_json("data/maps/village.json")

# Load
map_chargee = Tilemap.from_json("data/maps/village.json")
```

---

### Animated Tiles (Water, Lava, Torches)

To animate water, lava, or torches on your maps, simply register the alternating frames:

```python
# Automatically cycles all 'water' tiles between 'water_1' and 'water_2'
map_village.register_animated_tile(
    base_key="eau",
    frame_keys=["eau_1", "eau_2", "eau_3"],
    frame_duration=0.30
)
```

---

## 4. Audio Pipeline: Sound Effects (SFX) and Music

The `SoundManager` (`engine.audio.sound`) handles audio without requiring any predefined sounds.

### Loading External Audio Files (.wav, .ogg, .mp3)

```python
# 1. Sound effects (SFX)
engine.audio.load_sound("epee_coup", "assets/audio/sword.wav")
engine.audio.load_sound("victoire",  "assets/audio/win.ogg")

# Playback in the game
engine.audio.play("epee_coup", volume=0.8)

# 2. Streaming background music
engine.audio.play_music("assets/audio/theme_village.mp3", loop=True, volume=0.6)

# Music controls
engine.audio.pause_music()
engine.audio.resume_music()
engine.audio.stop_music()
```

### Procedural 8-bit Synthesizer (No External Files)

If you are developing a retro game or participating in a Game Jam without audio files, you can generate your own 8-bit sound effects through code:

```python
# Sine wave synthesis (laser, magic spell, beep)
engine.audio.register_synth_sound(
    key="sort_feu",
    duration=0.20,
    start_freq=500,
    end_freq=150,
    wave_type="sine"
)

# White noise (hit, impact, explosion)
engine.audio.register_noise_sound(
    key="explosion",
    duration=0.15
)

engine.audio.play("sort_feu")
```

---

## 5. Tutorial: Creating a New RPG with the Engine

Here is the minimal structure required to create your own independent game:

### `mon_jeu/main.py`

```python
from engine.core import GameEngine
from engine.scenes import Scene
from engine.world.tilemap import Tilemap
from engine.entities.player import Player
from engine.camera import Camera

class MaSceneDeJeu(Scene):
    def on_enter(self, **kwargs):
        # 1. Load my assets
        self.engine.assets.load_image("sol", "assets/sol.png")
        self.engine.assets.load_image("mur", "assets/mur.png")
        self.engine.assets.load_image("heros", "assets/heros.png")

        # 2. Create my map
        self.map = Tilemap.from_ascii(
            map_id="zone1",
            layers={
                "ground": ["....", "...."],
                "solid":  ["####", "#..#"]
            },
            legend={".": "sol", "#": "mur"}
        )

        # 3. Create my character and camera
        self.player = Player(x=32, y=32)
        self.camera = Camera(self.engine.virtual_width, self.engine.virtual_height)
        self.camera.set_bounds(self.map.pixel_width, self.map.pixel_height)

    def update(self, dt):
        # Movement with physical collisions
        self.player.velocity = self.engine.input.get_movement_vector()
        self.player.move_with_collision(dt, self.map.solid_rects)
        self.camera.follow(self.player.rect)
        self.camera.update(dt)

    def render(self, surface):
        self.map.render_ground(surface, self.camera)
        self.player.render(surface, self.camera)

def main():
    engine = GameEngine(virtual_width=384, virtual_height=216, scale=3, title="Mon Nouveau RPG")
    engine.scenes.change_scene(MaSceneDeJeu(engine))
    engine.run()

if __name__ == "__main__":
    main()
```

---

## 6. Comprehensive API Reference by Module

| Module | Purpose | Key Classes |
|---|---|---|
| `engine.core` | Game loop, virtual pixel canvas, and initialization | `GameEngine` |
| `engine.scenes` | Screen and state management | `Scene`, `SceneManager` |
| `engine.input` | Configurable inputs (WASD, arrow keys, virtual mouse) | `InputManager` |
| `engine.events` | Decoupled Publish/Subscribe system | `EventBus` |
| `engine.camera` | Lerp following, map boundaries, screen shake | `Camera` |
| `engine.graphics.pixel_assets` | Universal asset registry & spritesheet splitting | `AssetManager` |
| `engine.graphics.animation` | Timed sequences & state controller | `Animation`, `AnimationController` |
| `engine.graphics.lighting` | 2D lighting, light halos, and Day/Night cycle | `LightingSystem`, `LightSource` |
| `engine.graphics.pixel_font` | Crisp text rendering with retro shading | `PixelFont` |
| `engine.world.tilemap` | Multi-layer maps (ground, details, walls, roofs) | `Tilemap`, `TileLayer` |
| `engine.world.weather` | Particle-based weather (leaves, embers, rain, snow) | `WeatherSystem` |
| `engine.world.transitions` | Teleporters, key-locked doors, and chests | `TransitionTrigger`, `ChestObject` |
| `engine.entities.character` | Foot-based hitboxes, independent wall sliding | `Character` |
| `engine.entities.player` | Player controller, weapons, magic, and inventory | `Player` |
| `engine.entities.npc` | Interactive NPCs with [E] dialogues | `NPC` |
| `engine.entities.ai` | Autonomous AI and multi-phase enraged Bosses | `Enemy`, `BossEnemy` |
| `engine.rpg.stats` | HP, Mana, Attack, Defense, XP progression | `Stats` |
| `engine.rpg.inventory` | Backpack, consumables, and equipment | `Item`, `Inventory`, `Equipment` |
| `engine.rpg.combat` | Directional sword attacks, fireballs, damage popups | `MeleeSlash`, `Projectile`, `DamageText` |
| `engine.rpg.dialogue` | Branching narrative trees with choices and conditions | `DialogueTree`, `DialogueNode`, `DialogueChoice` |
| `engine.rpg.quests` | EventBus-driven automated objectives | `Quest`, `QuestObjective`, `QuestManager` |
| `engine.audio.sound` | WAV/OGG sounds, music, and 8-bit synthesizer | `SoundManager` |
| `engine.save` | Persistence and quick JSON saves | `SaveSystem` |

---

## 7. Open Source & Deployment Guidelines

1. **Running Automated Tests in Headless Mode (Without a Display)**:

   ```powershell
   python tests/test_engine.py
   ```

2. **Compiling a Standalone Executable Binary (`.exe`)**:

   ```powershell
   pip install pyinstaller
   pyinstaller --noconsole --onefile --name "MonRPG" main.py
   ```
