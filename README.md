# Manuel Complet du Développeur : Open RPG Engine (2D Pixel Art)

Bienvenue dans la documentation officielle d'**Open RPG Engine**. Ce guide détaille l'architecture modulaire du moteur, son agnosticisme strict (moteur vierge de tout asset prédéfini), ainsi que le pipeline complet d'intégration pour tout type de ressources (spritesheets de personnages, tilesets, cartes, bruitages SFX, musiques).

---

## 📑 Sommaire
1. [Philosophie : Un Moteur 100% Vierge d'Assets](#1-philosophie--un-moteur-100-vierge-dassets)
2. [Pipeline d'Intégration des Assets (Images, Spritesheets & Animations)](#2-pipeline-dintégration-des-assets-images-spritesheets--animations)
   - [Chargement d'images et découpage de Spritesheets](#chargement-dimages-et-découpage-de-spritesheets)
   - [Système d'Animation Personnage & Entités](#système-danimation-personnage--entités)
   - [Mécanisme de Fallback (Placeholder Damier Sécurisé)](#mécanisme-de-fallback-placeholder-damier-sécurisé)
3. [Pipeline de Création de Cartes Universelles (Tilemap)](#3-pipeline-de-création-de-cartes-universelles-tilemap)
   - [Méthode 1 : Cartes par Grilles ASCII (Idéal pour prototyper)](#méthode-1--cartes-par-grilles-ascii-idéal-pour-prototyper)
   - [Méthode 2 : Matrices 2D](#méthode-2--matrices-2d)
   - [Méthode 3 : Import / Export JSON (Compatible éditeurs)](#méthode-3--import--export-json-compatible-éditeurs)
   - [Tuiles Animées (Eau, Lave, Flambeaux)](#tuiles-animées-eau-lave-flambeaux)
4. [Pipeline Audio : Bruitages (SFX) et Musiques](#4-pipeline-audio--bruitages-sfx-et-musiques)
   - [Chargement de fichiers audio externes (.wav, .ogg, .mp3)](#chargement-de-fichiers-audio-externes-wav-ogg-mp3)
   - [Synthétiseur Procédural 8-bit (Sans fichier externe)](#synthétiseur-procédural-8-bit-sans-fichier-externe)
5. [Tutoriel : Créer un Nouveau RPG avec le Moteur](#5-tutoriel--créer-un-nouveau-rpg-avec-le-moteur)
6. [Référence Exhaustive des API par Module](#6-référence-exhaustive-des-api-par-module)
7. [Directives Open Source & Déploiement](#7-directives-open-source--déploiement)

---

## 1. Philosophie : Un Moteur 100% Vierge d'Assets

Conformément à la vision initiale définie dans `idee.txt` :
> *« Le moteur doit être entièrement vierge au départ : aucun univers, aucune histoire, aucun personnage ou contenu prédéfini. »*

- Le dossier `engine/` ne contient **aucun sprite, aucun son et aucun nom de héros ou de décor en dur**.
- Toutes les ressources (graphismes, animations, sons, quêtes, monstres) sont injectées par le jeu (`game/`).
- Le moteur fournit uniquement les abstractions, la gestion mémoire, les calculs physiques de collision, le rendu pixel art, l'EventBus, la caméra et les systèmes de jeu.

---

## 2. Pipeline d'Intégration des Assets (Images, Spritesheets & Animations)

Le module `engine.graphics.pixel_assets.AssetManager` sert de registre universel pour toutes les textures 2D du jeu.

### Chargement d'images et découpage de Spritesheets

#### 1. Charger une image individuelle
```python
from engine.graphics.pixel_assets import AssetManager

# Charge 'assets/tiles/grass.png' avec canal alpha transparent
AssetManager.load_image(key="tile_grass", filepath="assets/tiles/grass.png")

# Charge une image avec couleur de transparence (ColorKey)
AssetManager.load_image(key="mon_sprite", filepath="assets/hero.bmp", colorkey=(255, 0, 255))
```

#### 2. Découper automatiquement une planche de sprites (Spritesheet)
Si vous avez une image contenant plusieurs frames alignées (ex: 4 colonnes x 4 lignes de 16x16 pixels) :
```python
# Découpe et enregistre automatiquement : "hero_walk_0", "hero_walk_1", "hero_walk_2", etc.
keys = AssetManager.load_spritesheet(
    filepath="assets/characters/hero_walk.png",
    frame_width=16,
    frame_height=16,
    key_prefix="hero_walk"
)
```

#### 3. Enregistrer des surfaces créées par le code (ex: générées procéduralement)
```python
import pygame

surface = pygame.Surface((16, 16), pygame.SRCALPHA)
pygame.draw.circle(surface, (255, 80, 20), (8, 8), 6)
AssetManager.register_surface("mon_projectile", surface)
```

---

### Système d'Animation Personnage & Entités

Le contrôleur `AnimationController` (dans `engine.graphics.animation`) permet d'animer n'importe quelle entité (joueur, monstres, PNJ) avec un nombre quelconque de directions et d'états.

```python
from engine.graphics.animation import AnimationController, Animation

# 1. Créer le contrôleur
animator = AnimationController()

# 2. Ajouter les animations par clés d'assets
animator.add_animation("idle_down", Animation(frames=["hero_down_0"], frame_duration=1.0))
animator.add_animation("walk_down", Animation(frames=["hero_down_0", "hero_down_1"], frame_duration=0.18))
animator.add_animation("walk_up",   Animation(frames=["hero_up_0", "hero_up_1"], frame_duration=0.18))
animator.add_animation("attack",    Animation(frames=["hero_atk_0", "hero_atk_1", "hero_atk_2"], frame_duration=0.10, loop=False))

# 3. Ou découper directement une ligne de spritesheet en mémoire
animator.add_animation("spell_cast", Animation.from_spritesheet(sheet_surf, row=2, num_frames=4, frame_width=16, frame_height=16))

# 4. Assigner l'animateur au joueur ou à un monstre
from engine.entities.player import Player
player = Player(x=100, y=100, animator=animator)
```

---

### Mécanisme de Fallback (Placeholder Damier Sécurisé)

Si le jeu tente d'afficher une texture non encore dessinée ou manquante, **le moteur ne crashe jamais** : il renvoie un damier standard magenta et noir (`AssetManager.get_placeholder`). Cela permet aux développeurs de tester leur gameplay avant même d'avoir finalisé les graphismes finaux.

---

## 3. Pipeline de Création de Cartes Universelles (Tilemap)

L'Open RPG Engine permet de concevoir des cartes de toutes tailles de 3 manières ultra-simples :

### Méthode 1 : Cartes par Grilles ASCII (Idéal pour prototyper)

Permet de dessiner des niveaux directement dans le code source avec des caractères textuels :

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

# La légende associe chaque caractère à une texture enregistrée
legend = {
    ".": "tile_grass",
    "#": "tile_wall_stone",
    "F": "tile_flowers"
}

# Génère la carte, les couches et le maillage de collision automatiquement
map_village = Tilemap.from_ascii("village", layers, legend, tile_size=16)
```

Dans la couche `solid`, les espaces `' '` et points `'.'` sont automatiquement considérés comme du vide franchissable.

---

### Méthode 2 : Matrices 2D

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

### Méthode 3 : Import / Export JSON (Compatible éditeurs)

Vous pouvez sauvegarder et charger vos cartes sous forme de fichiers JSON :

```python
# Sauvegarder
map_village.to_json("data/maps/village.json")

# Charger
map_chargee = Tilemap.from_json("data/maps/village.json")
```

---

### Tuiles Animées (Eau, Lave, Flambeaux)

Pour animer l'eau, la lave ou des flambeaux sur vos cartes, enregistrez simplement l'alternance de frames :

```python
# Fait osciller automatiquement toutes les tuiles 'eau' entre 'eau_1' et 'eau_2'
map_village.register_animated_tile(
    base_key="eau",
    frame_keys=["eau_1", "eau_2", "eau_3"],
    frame_duration=0.30
)
```

---

## 4. Pipeline Audio : Bruitages (SFX) et Musiques

Le `SoundManager` (`engine.audio.sound`) gère l'audio sans imposer aucun son au départ.

### Chargement de fichiers audio externes (.wav, .ogg, .mp3)

```python
# 1. Bruitages ponctuels (SFX)
engine.audio.load_sound("epee_coup", "assets/audio/sword.wav")
engine.audio.load_sound("victoire",  "assets/audio/win.ogg")

# Lecture dans le jeu
engine.audio.play("epee_coup", volume=0.8)

# 2. Musique d'ambiance en streaming
engine.audio.play_music("assets/audio/theme_village.mp3", loop=True, volume=0.6)

# Contrôle de la musique
engine.audio.pause_music()
engine.audio.resume_music()
engine.audio.stop_music()
```

### Synthétiseur Procédural 8-bit (Sans fichier externe)

Si vous développez un jeu rétro ou participez à une Game Jam sans fichiers sons, vous pouvez générer vos propres bruitages 8-bit par code :

```python
# Synthèse sinusoïdale (laser, sort magique, bip)
engine.audio.register_synth_sound(
    key="sort_feu",
    duration=0.20,
    start_freq=500,
    end_freq=150,
    wave_type="sine"
)

# Bruit blanc (coup, impact, explosion)
engine.audio.register_noise_sound(
    key="explosion",
    duration=0.15
)

engine.audio.play("sort_feu")
```

---

## 5. Tutoriel : Créer un Nouveau RPG avec le Moteur

Voici la structure minimale pour créer votre propre jeu indépendant :

### `mon_jeu/main.py`
```python
from engine.core import GameEngine
from engine.scenes import Scene
from engine.world.tilemap import Tilemap
from engine.entities.player import Player
from engine.camera import Camera

class MaSceneDeJeu(Scene):
    def on_enter(self, **kwargs):
        # 1. Charger mes assets
        self.engine.assets.load_image("sol", "assets/sol.png")
        self.engine.assets.load_image("mur", "assets/mur.png")
        self.engine.assets.load_image("heros", "assets/heros.png")

        # 2. Créer ma carte
        self.map = Tilemap.from_ascii(
            map_id="zone1",
            layers={
                "ground": ["....", "...."],
                "solid":  ["####", "#..#"]
            },
            legend={".": "sol", "#": "mur"}
        )

        # 3. Créer mon personnage et caméra
        self.player = Player(x=32, y=32)
        self.camera = Camera(self.engine.virtual_width, self.engine.virtual_height)
        self.camera.set_bounds(self.map.pixel_width, self.map.pixel_height)

    def update(self, dt):
        # Déplacements avec collisions physiques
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

## 6. Référence Exhaustive des API par Module

| Module | Rôle | Classes Clés |
|---|---|---|
| `engine.core` | Boucle de jeu, canvas pixel virtuel et initialisation | `GameEngine` |
| `engine.scenes` | Gestionnaire d'écrans et d'états | `Scene`, `SceneManager` |
| `engine.input` | Entrées configurables (ZQSD, flèches, souris virtuelle) | `InputManager` |
| `engine.events` | Système Publish/Subscribe découplé | `EventBus` |
| `engine.camera` | Suivi lerp, limites de map, secousses d'écran | `Camera` |
| `engine.graphics.pixel_assets` | Registre universel d'assets & découpe de spritesheets | `AssetManager` |
| `engine.graphics.animation` | Séquences temporelles & contrôleur d'états | `Animation`, `AnimationController` |
| `engine.graphics.lighting` | Éclairage 2D, halos lumineux et cycle Jour/Nuit | `LightingSystem`, `LightSource` |
| `engine.graphics.pixel_font` | Rendu de texte net avec ombrage rétro | `PixelFont` |
| `engine.world.tilemap` | Cartes multi-couches (sol, détails, murs, toits) | `Tilemap`, `TileLayer` |
| `engine.world.weather` | Météo particulaire (feuilles, braises, pluie, neige) | `WeatherSystem` |
| `engine.world.transitions` | Téléporteurs, portes à clés et coffres | `TransitionTrigger`, `ChestObject` |
| `engine.entities.character` | Hitbox aux pieds, glissement mural indépendant | `Character` |
| `engine.entities.player` | Contrôleur joueur, armes, magie et inventaire | `Player` |
| `engine.entities.npc` | PNJ interactifs avec dialogues [E] | `NPC` |
| `engine.entities.ai` | IA autonome et Boss multi-phases enragé | `Enemy`, `BossEnemy` |
| `engine.rpg.stats` | PV, Mana, Attaque, Défense, Progression d'XP | `Stats` |
| `engine.rpg.inventory` | Sac à dos, consommables et équipement | `Item`, `Inventory`, `Equipment` |
| `engine.rpg.combat` | Épée orientée, boules de feu, popups de dégâts | `MeleeSlash`, `Projectile`, `DamageText` |
| `engine.rpg.dialogue` | Arbres narratifs à choix et conditions | `DialogueTree`, `DialogueNode`, `DialogueChoice` |
| `engine.rpg.quests` | Objectifs automatisés par EventBus | `Quest`, `QuestObjective`, `QuestManager` |
| `engine.audio.sound` | Sons WAV/OGG, musiques et synthétiseur 8-bit | `SoundManager` |
| `engine.save` | Persistance et sauvegardes rapides JSON | `SaveSystem` |

---

## 7. Directives Open Source & Déploiement

1. **Exécution des tests automatisés en mode *Headless* (Sans écran)** :
   ```powershell
   python tests/test_engine.py
   ```
2. **Compilation en binaire exécutable autonome (`.exe`)** :
   ```powershell
   pip install pyinstaller
   pyinstaller --noconsole --onefile --name "MonRPG" main.py
   ```
