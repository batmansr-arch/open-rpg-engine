import pygame

class Scene:
    """
    Classe de base pour une scène du jeu (Menu principal, Scène d'exploration,
    Combat au tour par tour, Donjon, Scène de victoire, etc.).
    """
    def __init__(self, engine):
        self.engine = engine

    def on_enter(self, **kwargs):
        """Appelé lors de l'activation de la scène."""
        pass

    def on_exit(self):
        """Appelé lors de la sortie de la scène."""
        pass

    def handle_event(self, event: pygame.event.Event):
        """Gestion des événements SDL / Pygame."""
        pass

    def update(self, dt: float):
        """Mise à jour logique à chaque frame."""
        pass

    def render(self, surface: pygame.Surface):
        """Rendu graphique sur le canvas pixel."""
        pass


class SceneManager:
    """
    Gestionnaire de la pile de scènes actives.
    Permet de changer de scène de manière propre et découplée.
    """
    def __init__(self, engine):
        self.engine = engine
        self.current_scene: Scene = None

    def change_scene(self, new_scene: Scene, **kwargs):
        """Quitte la scène actuelle et bascule vers une nouvelle scène."""
        if self.current_scene:
            self.current_scene.on_exit()
        self.current_scene = new_scene
        if self.current_scene:
            self.current_scene.on_enter(**kwargs)

    def handle_event(self, event: pygame.event.Event):
        if self.current_scene:
            self.current_scene.handle_event(event)

    def update(self, dt: float):
        if self.current_scene:
            self.current_scene.update(dt)

    def render(self, surface: pygame.Surface):
        if self.current_scene:
            self.current_scene.render(surface)
