import pygame
import sys
from .input import InputManager
from .events import EventBus
from .scenes import SceneManager
from .audio.sound import SoundManager
from .graphics.pixel_assets import AssetManager

class GameEngine:
    """
    OPEN RPG ENGINE - Moteur de jeu 2D Pixel Art modulaire et extensible.
    
    Fournit l'architecture complète pour créer n'importe quel RPG 2D en pixel art :
    - Rendu sur un canvas virtuel basse résolution avec mise à l'échelle pixel-perfect nette (nearest-neighbor)
    - Gestionnaire de scènes (SceneManager)
    - Système d'événements découplé (EventBus)
    - Gestionnaire d'entrées agnostique avec remapping (InputManager)
    - Moteur audio rétro procédural
    - Zéro contenu de jeu imposé (univers, quêtes et règles entièrement libres)
    """
    def __init__(
        self,
        virtual_width: int = 384,
        virtual_height: int = 216,
        scale: int = 3,
        fps: int = 60,
        title: str = "Open RPG Pixel Engine"
    ):
        pygame.init()
        self.virtual_width = virtual_width
        self.virtual_height = virtual_height
        self.scale = scale
        self.fps = fps
        self.title = title

        self.window_width = virtual_width * scale
        self.window_height = virtual_height * scale

        self.screen = pygame.display.set_mode((self.window_width, self.window_height), pygame.RESIZABLE)
        pygame.display.set_caption(title)

        # Canvas pixel art virtuel
        self.canvas = pygame.Surface((self.virtual_width, self.virtual_height))

        self.clock = pygame.time.Clock()
        self.is_running = False

        # Sous-systèmes centraux
        self.events = EventBus()
        self.input = InputManager(self.virtual_width, self.virtual_height, self.window_width, self.window_height)
        self.scenes = SceneManager(self)
        self.audio = SoundManager()
        self.assets = AssetManager()

    def set_title(self, title: str):
        self.title = title
        pygame.display.set_caption(title)

    def run(self):
        """Boucle de jeu principale de l'Engine."""
        self.is_running = True

        while self.is_running:
            dt = min(self.clock.tick(self.fps) / 1000.0, 0.1)

            # Mise à jour des positions d'entrées
            self.input.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.is_running = False

                elif event.type == pygame.VIDEORESIZE:
                    self.window_width = event.w
                    self.window_height = event.h
                    self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                    self.input.set_window_size(event.w, event.h)

                else:
                    self.input.handle_event(event)
                    self.scenes.handle_event(event)

            # Mise à jour de la scène active
            self.scenes.update(dt)

            # Nettoyage de fin de frame des touches 'just pressed'
            self.input.end_frame()

            # Rendu sur le canvas pixel basse résolution
            self.canvas.fill((0, 0, 0))
            self.scenes.render(self.canvas)

            # Mise à l'échelle pixel-perfect vers la fenêtre d'affichage
            pygame.transform.scale(self.canvas, (self.window_width, self.window_height), self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit()
