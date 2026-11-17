# Documentation Officielle Développeur - Open RPG Engine

Guide complet et pratique pour concevoir un jeu de rôle (RPG) 2D Pixel Art en Python avec **Open RPG Engine**.

Cette documentation présente exclusivement les outils, classes et méthodes accessibles aux développeurs pour créer un jeu, sans détails internes superflus.

---

## 📑 Sommaire

1. [Démarrage & Architecture d'un Jeu](#1-démarrage--architecture-dun-jeu)
2. [Moteur Central (`GameEngine`)](#2-moteur-central-gameengine)
3. [Gestion des Scènes (`Scene` & `SceneManager`)](#3-gestion-des-scènes-scene--scenemanager)
4. [Contrôles & Entrées (`InputManager`)](#4-contrôles--entrées-inputmanager)
5. [Système d'Événements Découplé (`EventBus`)](#5-système-dévénements-découplé-eventbus)
6. [Graphismes, Sprites & Animations](#6-graphismes-sprites--animations)
7. [Caméra 2D (`Camera`)](#7-caméra-2d-camera)
8. [Cartes du Monde & Décors (`Tilemap` & `WorldManager`)](#8-cartes-du-monde--décors-tilemap--worldmanager)
9. [Objets du Monde & Déclencheurs (`Transitions`, `Coffres`, `Pickups`)](#9-objets-du-monde--déclencheurs-transitions-coffres-pickups)
10. [Personnages & Entités (`Character`, `Player`, `NPC`, `Enemy`, `BossEnemy`)](#10-personnages--entités-character-player-npc-enemy-bossenemy)
11. [Système RPG : Statistiques, Inventaire & Équipement](#11-système-rpg--statistiques-inventaire--équipement)
12. [Système de Combat (Mêlée, Sorts & Dégâts)](#12-système-de-combat-mêlée-sorts--dégâts)
13. [Système de Dialogues JSON (`DialogueTree`)](#13-système-de-dialogues-json-dialoguetree)
14. [Système de Quêtes JSON (`QuestManager`)](#14-système-de-quêtes-json-questmanager)
15. [Interfaces Utilisateur Prêtes à l'Emploi (HUD, Menus, Journal)](#15-interfaces-utilisateur-prêtes-à-lemploi-hud-menus-journal)
16. [Système Audio (`SoundManager`)](#16-système-audio-soundmanager)
17. [Sauvegardes & Persistance (`SaveSystem`)](#17-sauvegardes--persistance-savesystem)
18. [Ambiance : Éclairage & Météo](#18-ambiance--éclairage--météo)

---

## 1. Démarrage & Architecture d'un Jeu

Tous les modules du moteur s'importent directement depuis le paquet racine `engine` :

```python
from engine import (
    GameEngine, Scene, Camera, Player, NPC, Enemy,
    Tilemap, QuestManager, DialogueTree, SaveSystem, SoundManager
)
```

Un projet typique s'organise ainsi :
- **Fichier de lancement** (`main.py`) : initialise `GameEngine` et démarre la première scène.
- **Dossier de scènes / logique** (`game/`) : vos scènes de jeu, menus, donjons.
- **Dossier de ressources** (`assets/`) : images, spritesheets, musiques, quêtes et dialogues JSON.

---

## 2. Moteur Central (`GameEngine`)

### Utilité
`GameEngine` initialise la fenêtre d'affichage, gère la boucle de jeu principale, la fréquence d'images (FPS) et propose un canvas virtuel basse résolution étiré en temps réel avec un filtre *nearest-neighbor* ultra net pour un authentique rendu Pixel Art.

### Paramètres du constructeur
- `virtual_width` *(int, défaut: 384)* : largeur de la résolution pixel interne.
- `virtual_height` *(int, défaut: 216)* : hauteur de la résolution pixel interne.
- `scale` *(int, défaut: 3)* : facteur d'agrandissement de la fenêtre (ex: 384x216 x3 = 1152x648).
- `fps` *(int, défaut: 60)* : fréquence maximale d'images par seconde.
- `title` *(str, défaut: "Open RPG Pixel Engine")* : titre de la fenêtre.

### Propriétés et méthodes utiles
- `engine.scenes` : gestionnaire de scènes (`SceneManager`).
- `engine.input` : gestionnaire d'entrées (`InputManager`).
- `engine.events` : bus d'événements (`EventBus`).
- `engine.audio` : gestionnaire sonore (`SoundManager`).
- `engine.assets` : gestionnaire de textures (`AssetManager`).
- `engine.canvas` : surface `pygame.Surface` virtuelle sur laquelle les scènes effectuent leur rendu.
- `engine.run()` : lance la boucle de jeu.
- `engine.set_title(title)` : change le titre de la fenêtre.

```python
engine = GameEngine(virtual_width=384, virtual_height=216, scale=3, title="Mon Jeu")
engine.run()
```

---

## 3. Gestion des Scènes (`Scene` & `SceneManager`)

### Utilité
Permet de structurer le jeu en états distincts (écran titre, scène de jeu dans le village, donjon, écran de fin).

### Classe de base `Scene`
Pour créer une scène, héritez de `Scene` et implémentez les méthodes souhaitées :
- `on_enter(**kwargs)` : appelée lors de l'activation de la scène.
- `on_exit()` : appelée lorsque la scène est quittée.
- `handle_event(event)` : reçoit les événements Pygame bruts (`pygame.KEYDOWN`, clics, etc.).
- `update(dt)` : mise à jour logique à chaque frame (`dt` = temps écoulé en secondes).
- `render(surface)` : dessin des éléments sur le canvas virtuel.

### Changement de scène
Pour basculer d'une scène à l'autre :
```python
engine.scenes.change_scene(ma_nouvelle_scene, param1=valeur)
```

---

## 4. Contrôles & Entrées (`InputManager`)

Accessible via `engine.input`, ce système abstrait les touches physiques en actions de jeu.

### Actions configurées par défaut
- `move_up` : Z, Flèche Haut
- `move_down` : S, Flèche Bas
- `move_left` : Q, Flèche Gauche
- `move_right` : D, Flèche Droite
- `attack` : Espace, Clic Gauche souris
- `cast` : F, Clic Droit souris
- `interact` : E, Entrée
- `inventory` : I, Tab
- `pause` : Échap

### Méthodes utiles
- `get_movement_vector() -> pygame.Vector2` : renvoie un vecteur normalisé $(x, y)$ selon les touches directionnelles pressées (idéal pour le déplacement).
- `is_action_pressed(action_name: str) -> bool` : vérifie si l'action est maintenue enfoncée.
- `is_action_just_pressed(action_name: str) -> bool` : vérifie si l'action vient d'être pressée durant cette frame précise.
- `mouse_pos_virtual -> tuple[int, int]` : coordonnées actuelles du curseur de la souris ramenées sur la grille pixel du canvas virtuel.
- `bind_key(action_name: str, key_code: int)` : reconfigure ou ajoute une touche pour une action.

---

## 5. Système d'Événements Découplé (`EventBus`)

Accessible via `engine.events`, l'EventBus permet aux différents sous-systèmes de communiquer sans être couplés (ex: la mort d'un monstre notifie automatiquement le système de quêtes).

### Méthodes utiles
- `on(event_name: str, callback: Callable)` : s'abonne à un événement.
- `off(event_name: str, callback: Callable)` : se désabonne d'un événement.
- `emit(event_name: str, **kwargs)` : déclenche un événement en transmettant des données.

```python
# Écouter un événement
engine.events.on("entity_killed", mon_callback)

# Émettre un événement
engine.events.emit("entity_killed", entity_type="slime", gold_earned=10)
```

---

## 6. Graphismes, Sprites & Animations

### 6.1 `AssetManager`
Registre central de textures garantissant l'absence de crashs : si une image demandée n'existe pas, un damier de sécurité magenta/noir est automatiquement affiché.

- `AssetManager.load_directory(path: str)` : charge automatiquement toutes les images et planches de sprites d'un dossier.
- `AssetManager.load_image(key: str, filepath: str)` : charge une image individuelle sous un nom de clé.
- `AssetManager.load_spritesheet(filepath, frame_width, frame_height, key_prefix)` : découpe une planche de sprites en frames enregistrées sous `{key_prefix}_{index}`.
- `AssetManager.register_surface(key: str, surface: pygame.Surface)` : enregistre en mémoire une surface créée par code.
- `AssetManager.get(key: str, default_size=(16, 16))` : récupère une surface par sa clé.
- `AssetManager.purge_unused()` : libère les textures inutilisées en mémoire.

#### Convention de nommage automatique
Nommer un fichier `nom_WxH.png` (ex: `hero_16x16.png`) permet au moteur de le découper automatiquement sans aucune ligne de code.

### 6.2 `AnimationController`
Gère les états d'animation d'une entité (`idle`, `walk`, etc.) et s'adapte automatiquement à la direction.

- `AnimationController.auto(sprite_name: str, profile="4dir")` : configure automatiquement toutes les animations à partir d'un nom de sprite.
- Profils disponibles :
  - `"4dir"` *(défaut)* : Top-down 4 directions (`down`, `up`, `left`, `right`). Si la direction gauche n'est pas dessinée, elle est automatiquement générée par retournement horizontal de la droite.
  - `"8dir"` : 8 directions avec repli automatique sur les 4 directions cardinales si les diagonales manquent.
  - `"sideview"` : Vue de profil avec retournement horizontal automatique.

---

## 7. Caméra 2D (`Camera`)

### Utilité
Permet de centrer la vue sur le joueur avec un suivi adouci (lerp), de restreindre les déplacements aux limites de la carte et de produire des secousses d'impact (*screen shake*).

### Méthodes utiles
- `Camera(viewport_width: int, viewport_height: int)` : constructeur.
- `set_bounds(width: int, height: int)` : définit la taille totale de la carte en pixels pour empêcher la caméra de sortir du décor.
- `follow(target_rect: pygame.Rect, instant: bool = False)` : suit en douceur le rectangle cible (ou instantanément lors des téléportations).
- `add_shake(magnitude: float, duration: float)` : déclenche une secousse d'écran (ex: impact de coup).
- `apply(rect: pygame.Rect) -> pygame.Rect` : convertit un rectangle du monde en coordonnées d'affichage à l'écran.
- `screen_to_world(pos: tuple[int, int]) -> tuple[int, int]` : convertit une coordonnée écran (ex: position souris) en coordonnée monde.

```python
camera = Camera(384, 216)
camera.set_bounds(tilemap.pixel_width, tilemap.pixel_height)
camera.follow(player.rect)
camera.update(dt)
```

---

## 8. Cartes du Monde & Décors (`Tilemap` & `WorldManager`)

### 8.1 `Tilemap`
Prend en charge les cartes multi-couches :
- `ground` : sol de base (herbe, dalles, terre).
- `detail` : décorations au sol (fleurs, chemins, tapis).
- `solid` : obstacles infranchissables générant les collisions.
- `fringe` : toits et canopées dessinés **au-dessus** des personnages pour l'effet de profondeur.

#### Création de cartes
1. **Via Tiled Map Editor (Recommandé)** :
   ```python
   tilemap = Tilemap.from_tiled_json("maps/village.json")
   ```
   Lit les fichiers exportés depuis Tiled (`.json` ou `.tmj`), découpe les tilesets, configure les tuiles animées et extrait automatiquement les objets (points de spawn, portes, coffres).
2. **Via grille ASCII (Idéal pour prototyper rapidement)** :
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

#### Méthodes utiles
- `get_nearby_solid_rects(query_rect) -> list[pygame.Rect]` : renvoie uniquement les obstacles solides situés à proximité immédiate de l'entité (requête spatiale rapide O(1)).
- `get_spawn_point() -> tuple[int, int]` : renvoie la position du point de spawn défini dans la carte.
- `render_ground(surface, camera)` : dessine les couches de sol et solides avec culling de visibilité caméra.
- `render_fringe(surface, camera)` : dessine la couche haute (toits/arbres) au-dessus des entités.

### 8.2 `WorldManager`
Facilite la gestion de plusieurs cartes et leurs transitions :
- `register_map(map_id, tilemap_or_path, weather="none", npcs=[], chests=[])` : enregistre une zone.
- `change_map(map_id, player, spawn_pos=None)` : téléporte le joueur, change la carte active, recalibre la caméra et applique la météo associée.

---

## 9. Objets du Monde & Déclencheurs (`Transitions`, `Coffres`, `Pickups`)

### `TransitionTrigger`
Zone de passage entre différentes cartes :
```python
door = TransitionTrigger(
    rect=pygame.Rect(160, 0, 32, 16),
    target_map_id="foret",
    target_spawn=(20, 100),
    required_item_id="cle_foret",      # Optionnel
    lock_message="La grille est fermée à clé."
)
```

### `ChestObject`
Coffre au trésor interactif :
```python
chest = ChestObject(
    chest_id="coffre_1",
    x=80, y=90,
    item=ma_potion,
    gold=50
)
# Ouverture lors de l'interaction
opened, message = chest.open(player)
```

### `PickupItem`
Objet flottant au sol pouvant être ramassé au contact :
```python
pickup = PickupItem(item=ma_potion, x=120, y=80, quantity=1, auto_pickup=True)
pickup.check_pickup(player)  # Ramasse automatiquement l'objet si collision
```

---

## 10. Personnages & Entités (`Character`, `Player`, `NPC`, `Enemy`, `BossEnemy`)

Toutes les entités mobiles héritent de `Character` et disposent d'un tri de profondeur automatique (axe Y) : les entités situées plus bas à l'écran sont naturellement dessinées devant les autres.

### 10.1 `Character` (Classe de base)
- **Hitbox indépendante du sprite** : paramétrable via `hitbox_size=(w, h)` et `hitbox_offset=(ox, oy)`. Permet d'avoir un grand sprite avec une boîte de collision réduite aux pieds.
- **Déplacement avec glissement** :
  ```python
  char.move_with_collision(dt, tilemap)
  ```
  Fait glisser naturellement le personnage contre les murs sans blocage.

### 10.2 `Player` (Le Joueur)
Création en une seule ligne :
```python
player = Player(x=80, y=110, sprite="hero", speed=95.0)
```
Fonctionnalités prêtes à l'emploi :
- `player.melee_attack() -> MeleeSlash` : déclenche une attaque à l'épée dans la direction de visée.
- `player.cast_spell() -> Projectile` : lance un projectile magique en consommant du Mana.
- `player.inventory` : inventaire du joueur.
- `player.equipment` : pièces d'équipement (arme, baguette, armure).
- `player.stats` : points de vie, mana, attaque, défense, niveau, XP.
- `player.interaction_rect` : rectangle d'interaction situé devant le personnage.

### 10.3 `NPC` (Personnage Non Joueur)
```python
npc = NPC(
    x=100, y=80,
    name="Sage Eldrin",
    sprite="npc_elder",
    dialogue="dialogues/eldrin.json",   # Chemin JSON ou objet DialogueTree
    can_wander=True                     # Errance aléatoire
)
```

### 10.4 `Enemy` & `BossEnemy` (Ennemis & Boss)
```python
# Ennemi classique avec détection et poursuite du joueur
enemy = Enemy("slime_1", x=150, y=80, enemy_type="slime", hp=35, attack=10, xp_reward=25)

# Boss d'arène multi-phases avec phase enragée sous 50% de PV
boss = BossEnemy("boss_1", x=200, y=100, name="Gardien", hp=200, attack=20)
```
- `enemy.update_ai(dt, player.rect, tilemap)` : gère la détection, la trajectoire et les collisions physiques de l'ennemi.
- `enemy.take_hit(damage, knockback_dir)` : inflige des dégâts avec recul physique.

---

## 11. Système RPG : Statistiques, Inventaire & Équipement

### 11.1 Statistiques (`Stats`)
Gère les caractéristiques évolutives d'une entité :
- `stats.hp`, `stats.max_hp`
- `stats.mp`, `stats.max_mp` (avec régénération automatique paramétrable)
- `stats.attack`, `stats.defense` (incluant les bonus d'équipement)
- `stats.level`, `stats.xp`
- `stats.heal(amount)` / `stats.restore_mp(amount)`
- `stats.take_damage(raw_damage)`
- `stats.add_xp(amount)` : gère la progression et le passage automatique de niveaux.

### 11.2 Objets (`Item` & `ItemCategory`)
Catégories disponibles : `CONSUMABLE`, `WEAPON`, `ARMOR`, `WAND`, `KEY`.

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

### 11.3 Inventaire & Équipement (`Inventory` & `Equipment`)
```python
# Ajouter ou vérifier des objets
player.inventory.add_item(potion, quantity=2)
player.inventory.has_item("potion_heal")

# Équiper une arme ou armure
player.equipment.equip(epee, player.stats)
```

---

## 12. Système de Combat (Mêlée, Sorts & Dégâts)

Composants d'effets visuels et de dégâts prêts à l'emploi :
- `MeleeSlash(origin, aim_dir, damage, reach)` : arc de cercle tranchant orienté selon la visée.
- `Projectile(x, y, direction, speed, damage, sprite_key)` : projectile magique ou flèche balistique arrêté par les obstacles solides.
- `DamageText(x, y, damage, color)` : chiffre de dégâts flottant en pixel art avec disparition progressive.

---

## 13. Système de Dialogues JSON (`DialogueTree`)

### Format JSON d'un dialogue
Créez un fichier `.json` structuré avec vos répliques, choix, conditions et actions :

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

### Utilisation dans le code
```python
# Chargement direct
tree = DialogueTree.from_json("dialogues/eldrin.json")

# Lancement dans l'interface de dialogue
dialogue_box.start_dialogue(tree)
```

Conditions supportées sous forme de texte :
- `"min_gold:20"` : accessible si le joueur a au moins 20 pièces d'or.
- `"has_item:nom_item"` : accessible si le joueur possède l'objet.

---

## 14. Système de Quêtes JSON (`QuestManager`)

### Format JSON d'une quête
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

### Types d'objectifs pris en charge
- `"kill"` : vaincre une entité (ex: `target: "goblin"` ou `target: "*"` pour n'importe quel monstre).
- `"talk"` : parler à un PNJ (`target: "Sage Eldrin"`).
- `"collect"` : ramasser un objet (`target: "potion_heal"`).
- `"chest"` : ouvrir un coffre (`target: "coffre_crypte"`).
- `"visit"` : explorer une carte (`target: "crypte"`).

### Utilisation dans le code
```python
quest_mgr = QuestManager(event_bus=engine.events, auto_claim_rewards=True)
quest_mgr.bind_player(player)

# Chargement du fichier
quest_mgr.load_from_json("quests.json", items_lookup=mes_items)
```
Grâce à la liaison avec l'`EventBus`, la mort d'un ennemi ou la discussion avec un PNJ met automatiquement à jour la quête et distribue les récompenses.

---

## 15. Interfaces Utilisateur Prêtes à l'Emploi (HUD, Menus, Journal)

Toutes les interfaces sont dessinées en pur pixel art et ne nécessitent aucun asset graphique externe obligatoire.

### 15.1 `PixelHUD` (Affichage tête haute)
Affiche les jauges de PV/MP, le niveau, la quête active, la jauge de Boss et les notifications temporaires (toasts).
```python
hud = PixelHUD(virtual_width, virtual_height)
hud.show_toast("Objet obtenu : Épée de Fer !", duration=3.0)
hud.render(surface, player, active_quest=quest_mgr.get_active_quest(), active_boss=mon_boss)
```

### 15.2 `PixelDialogueBox` (Boîte de dialogue)
Boîte de dialogue ornée avec affichage du nom de l'orateur et sélection des choix de réponses.
```python
dialogue_box = PixelDialogueBox(virtual_width, virtual_height)
dialogue_box.start_dialogue(tree)
dialogue_box.render(surface, game_context)
```

### 15.3 `PixelInventoryMenu` (Menu d'inventaire)
Menu complet d'inventaire affichant les objets en sac, les statistiques, l'or et l'équipement (ouvrable via `toggle()`).
```python
inv_menu = PixelInventoryMenu(virtual_width, virtual_height)
inv_menu.toggle()
inv_menu.render(surface, player)
```

### 15.4 `PixelQuestLogUI` (Journal des Quêtes)
Menu dédié affichant la liste des quêtes en cours et accomplies, avec le détail des objectifs cochés et des récompenses.
```python
quest_log = PixelQuestLogUI(virtual_width, virtual_height)
quest_log.toggle()
quest_log.render(surface, quest_mgr)
```

---

## 16. Système Audio (`SoundManager`)

Accessible via `engine.audio`.

### Réglage des volumes indépendants
```python
# Volumes compris entre 0.0 et 1.0
engine.audio.set_volumes(master=1.0, sfx=0.8, music=0.6)
```

### Bruitages (SFX)
- `load_sound(key: str, filepath: str)` : charge un fichier `.wav` ou `.ogg`.
- `load_directory(dir_path: str)` : charge automatiquement tous les bruitages d'un dossier.
- `play_sfx(sound_name: str, volume: float = 1.0)` : joue un effet sonore.

### Musique de fond (Streaming)
- `play_music(filepath: str, loop: bool = True, volume: float = 1.0)` : lance une musique de fond en streaming (mp3, ogg).
- `stop_music()`, `pause_music()`, `resume_music()`

### Synthétiseur rétro 8-bit procédural (Sans fichier audio)
Permet d'ajouter des effets sonores rétro par code sans nécessiter de fichiers audio :
```python
# Crée un son d'impact rétro
engine.audio.register_synth_sound("hit", duration=0.10, start_freq=200, end_freq=50, wave_type="square")
engine.audio.play_sfx("hit")
```

---

## 17. Sauvegardes & Persistance (`SaveSystem`)

Le `SaveSystem` implémente une écriture atomique (via fichier temporaire et remplacement) pour empêcher toute corruption en cas d'interruption.

### Sauvegarde simple
```python
# Enregistrer
SaveSystem.save_game("savegame.json", donnees_dict)

# Charger
donnees = SaveSystem.load_game("savegame.json")

# Vérifier existence
if SaveSystem.has_save("savegame.json"):
    pass
```

### Sauvegarde par emplacements (Slots)
```python
SaveSystem.save_slot(slot_number=1, game_state=donnees_dict)
donnees = SaveSystem.load_slot(slot_number=1)
```

---

## 18. Ambiance : Éclairage & Météo

### 18.1 Éclairage 2D dynamique (`LightingSystem` & `LightSource`)
Gère un cycle jour/nuit progressif et des halos de lumière (torches de donjon, lanterne du joueur).
```python
lighting = LightingSystem(virtual_width, virtual_height)
# Ajouter une torche vacillante
lighting.add_light(LightSource(x=100, y=80, radius=50, color=(255, 140, 40)))
lighting.render(surface, camera, player_screen_pos=(x, y))
```

### 18.2 Météo particulaire (`WeatherSystem`)
Gère des ambiances visuelles légères :
- Types supportés : `"none"`, `"leaves"` (feuilles d'automne), `"embers"` (braises de donjon), `"rain"` (pluie), `"snow"` (neige).
```python
weather = WeatherSystem(virtual_width, virtual_height)
weather.set_weather("leaves")
weather.update(dt)
weather.render(surface)
```

---

## 💡 Exemple Complet : "Mon Premier RPG" en 50 Lignes

Voici un script complet montrant comment assembler tous ces systèmes pour créer un jeu fonctionnel :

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

        # 1. Carte en tuiles
        self.tilemap = Tilemap.from_ascii(
            map_id="demo",
            layers={
                "ground": ["...................."] * 10,
                "solid":  ["####################"] + ["#..................#"] * 8 + ["####################"]
            },
            legend={".": "tile_grass", "#": "tile_wall"}
        )
        self.camera.set_bounds(self.tilemap.pixel_width, self.tilemap.pixel_height)

        # 2. Joueur en 1 ligne
        self.player = Player(x=40, y=40, sprite="hero")

        # 3. PNJ avec dialogue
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

        # 4. Ennemi
        self.enemy = Enemy("slime_1", x=160, y=60, enemy_type="slime")

        # 5. Quête reliée aux événements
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

        # Déplacement et collisions O(1)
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
