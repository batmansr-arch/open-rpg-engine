from collections import defaultdict
from typing import Callable, Any

class EventBus:
    """
    Système de communication découplé (Publish/Subscribe).
    Permet aux systèmes du jeu (quêtes, dialogues, UI, cinématiques) 
    d'émettre et d'écouter des événements sans dépendances circulaires.
    """
    def __init__(self):
        self._listeners: dict[str, list[Callable[..., Any]]] = defaultdict(list)

    def on(self, event_name: str, callback: Callable[..., Any]):
        """Abonne une fonction ou méthode à un événement."""
        if callback not in self._listeners[event_name]:
            self._listeners[event_name].append(callback)

    def off(self, event_name: str, callback: Callable[..., Any]):
        """Désabonne une fonction d'un événement."""
        if callback in self._listeners[event_name]:
            self._listeners[event_name].remove(callback)

    def emit(self, event_name: str, **kwargs):
        """Déclenche un événement avec des arguments nommés."""
        for callback in list(self._listeners.get(event_name, [])):
            try:
                callback(**kwargs)
            except Exception as e:
                print(f"[EventBus] Erreur lors de l'exécution de l'événement '{event_name}': {e}")

    def clear(self):
        """Réinitialise tous les abonnements."""
        self._listeners.clear()
