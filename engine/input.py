import pygame

class InputManager:
    """
    Gestionnaire d'entrées agnostique. Mappe des actions abstraites (ex: 'move_up', 'attack')
    vers des touches réelles (clavier / souris).
    Prend également en charge la conversion des coordonnées souris vers la résolution virtuelle pixel.
    """
    def __init__(self, virtual_width: int, virtual_height: int, window_width: int, window_height: int):
        self.virtual_width = virtual_width
        self.virtual_height = virtual_height
        self.window_width = window_width
        self.window_height = window_height

        # Actions par défaut
        self.key_bindings = {
            "move_up": [pygame.K_z, pygame.K_UP, pygame.K_w],
            "move_down": [pygame.K_s, pygame.K_DOWN],
            "move_left": [pygame.K_q, pygame.K_LEFT, pygame.K_a],
            "move_right": [pygame.K_d, pygame.K_RIGHT],
            "attack": [pygame.K_SPACE],
            "cast": [pygame.K_f],
            "interact": [pygame.K_e, pygame.K_RETURN],
            "inventory": [pygame.K_i, pygame.K_TAB],
            "pause": [pygame.K_ESCAPE],
            "save": [pygame.K_F5],
            "load": [pygame.K_F9],
            "toggle_day": [pygame.K_t]
        }

        self.mouse_bindings = {
            "attack": 1,  # Clic gauche
            "cast": 3     # Clic droit
        }

        self._current_keys = set()
        self._just_pressed_keys = set()
        self._just_released_keys = set()

        self._current_mouse_buttons = set()
        self._just_pressed_mouse = set()
        self._just_released_mouse = set()

        self.mouse_pos_virtual = (0, 0)

    def set_window_size(self, window_width: int, window_height: int):
        self.window_width = window_width
        self.window_height = window_height

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            self._current_keys.add(event.key)
            self._just_pressed_keys.add(event.key)
        elif event.type == pygame.KEYUP:
            self._current_keys.discard(event.key)
            self._just_released_keys.add(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self._current_mouse_buttons.add(event.button)
            self._just_pressed_mouse.add(event.button)
        elif event.type == pygame.MOUSEBUTTONUP:
            self._current_mouse_buttons.discard(event.button)
            self._just_released_mouse.add(event.button)

    def update(self):
        # Mettre à jour la position virtuelle de la souris
        raw_x, raw_y = pygame.mouse.get_pos()
        scale_x = self.virtual_width / max(1, self.window_width)
        scale_y = self.virtual_height / max(1, self.window_height)
        self.mouse_pos_virtual = (int(raw_x * scale_x), int(raw_y * scale_y))

    def end_frame(self):
        self._just_pressed_keys.clear()
        self._just_released_keys.clear()
        self._just_pressed_mouse.clear()
        self._just_released_mouse.clear()

    def is_action_down(self, action: str) -> bool:
        """Vérifie si une action est maintenue enfoncée."""
        keys = self.key_bindings.get(action, [])
        if any(k in self._current_keys for k in keys):
            return True
        btn = self.mouse_bindings.get(action)
        if btn and btn in self._current_mouse_buttons:
            return True
        return False

    def is_action_just_pressed(self, action: str) -> bool:
        """Vérifie si une action vient d'être pressée cette frame."""
        keys = self.key_bindings.get(action, [])
        if any(k in self._just_pressed_keys for k in keys):
            return True
        btn = self.mouse_bindings.get(action)
        if btn and btn in self._just_pressed_mouse:
            return True
        return False

    def is_action_just_released(self, action: str) -> bool:
        keys = self.key_bindings.get(action, [])
        if any(k in self._just_released_keys for k in keys):
            return True
        btn = self.mouse_bindings.get(action)
        if btn and btn in self._just_released_mouse:
            return True
        return False

    def get_movement_vector(self) -> pygame.Vector2:
        """Renvoie un vecteur de déplacement normalisé selon les touches pressées."""
        dx = 0
        dy = 0
        if self.is_action_down("move_left"):
            dx -= 1
        if self.is_action_down("move_right"):
            dx += 1
        if self.is_action_down("move_up"):
            dy -= 1
        if self.is_action_down("move_down"):
            dy += 1

        vec = pygame.Vector2(dx, dy)
        if vec.length_squared() > 0:
            vec = vec.normalize()
        return vec
