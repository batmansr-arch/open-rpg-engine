import pygame
import io
import struct
import math
import os
import logging
from typing import Optional

logger = logging.getLogger("OpenRPG.Sound")

class SoundManager:
    """
    Système audio agnostique, modulaire et robuste pour Open RPG Engine :
    - Prise en charge des bruitages externes (.wav, .ogg).
    - Prise en charge des musiques d'ambiance en streaming (.mp3, .ogg).
    - Séparation stricte et indépendante des volumes : Master, SFX et Musique.
    - Découverte et chargement automatique d'un dossier audio complet.
    - Synthétiseur procédural de bruitages rétro 8-bit (zéro dépendance externe).
    - Résilience totale : fonctionne en mode headless ou sans carte son sans jamais crasher.
    """
    def __init__(self):
        self.enabled = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self.enabled = True
        except Exception as e:
            logger.info("Sous-système audio non disponible (mode muet ou headless) : %s", e)
            self.enabled = False

        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self.master_volume = 1.0
        self.sfx_volume = 1.0
        self.music_volume = 0.8
        self._current_music_path: Optional[str] = None

    def set_master_volume(self, volume: float):
        self.master_volume = max(0.0, min(1.0, volume))
        self._refresh_music_volume()

    def set_sfx_volume(self, volume: float):
        self.sfx_volume = max(0.0, min(1.0, volume))

    def set_music_volume(self, volume: float):
        self.music_volume = max(0.0, min(1.0, volume))
        self._refresh_music_volume()

    def set_volumes(self, master: float = 1.0, sfx: float = 1.0, music: float = 0.8):
        self.master_volume = max(0.0, min(1.0, master))
        self.sfx_volume = max(0.0, min(1.0, sfx))
        self.music_volume = max(0.0, min(1.0, music))
        self._refresh_music_volume()

    def _refresh_music_volume(self):
        if self.enabled:
            effective = self.music_volume * self.master_volume
            try:
                pygame.mixer.music.set_volume(effective)
            except Exception:
                pass

    # --- BRUITAGES (SFX) ---

    def load_sound(self, key: str, filepath: str) -> bool:
        """Charge un fichier audio (.wav, .ogg) et l'associe à une clé."""
        if not self.enabled or not os.path.exists(filepath):
            return False
        try:
            snd = pygame.mixer.Sound(filepath)
            self._sounds[key] = snd
            return True
        except Exception as e:
            logger.warning("Erreur chargement son '%s': %s", filepath, e)
            return False

    def load_directory(self, dir_path: str) -> int:
        """
        Scanne un répertoire et charge automatiquement tous les bruitages (.wav, .ogg)
        en utilisant le nom du fichier sans extension comme clé.
        """
        if not self.enabled or not os.path.isdir(dir_path):
            return 0

        loaded = 0
        for file in os.listdir(dir_path):
            lower = file.lower()
            if lower.endswith((".wav", ".ogg")):
                key = os.path.splitext(file)[0]
                full_path = os.path.join(dir_path, file)
                if self.load_sound(key, full_path):
                    loaded += 1
        return loaded

    def play(self, sound_name: str, volume: float = 1.0):
        """Joue un effet sonore (alias de play_sfx)."""
        self.play_sfx(sound_name, volume)

    def play_sfx(self, sound_name: str, volume: float = 1.0):
        """Joue un effet sonore préalablement chargé ou généré."""
        if not self.enabled:
            return
        snd = self._sounds.get(sound_name)
        if snd:
            vol = max(0.0, min(1.0, volume * self.sfx_volume * self.master_volume))
            snd.set_volume(vol)
            snd.play()

    def has_sound(self, sound_name: str) -> bool:
        return sound_name in self._sounds

    # --- MUSIQUE STREAMÉE ---

    def play_music(self, filepath: str, loop: bool = True, volume: float = 1.0):
        """Lance une musique de fond en streaming (mp3, ogg, wav)."""
        if not self.enabled or not os.path.exists(filepath):
            return
        try:
            pygame.mixer.music.load(filepath)
            self._current_music_path = filepath
            eff_vol = max(0.0, min(1.0, volume * self.music_volume * self.master_volume))
            pygame.mixer.music.set_volume(eff_vol)
            pygame.mixer.music.play(-1 if loop else 0)
        except Exception as e:
            logger.warning("Erreur lecture musique '%s': %s", filepath, e)

    def stop_music(self):
        if self.enabled:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass

    def pause_music(self):
        if self.enabled:
            try:
                pygame.mixer.music.pause()
            except Exception:
                pass

    def resume_music(self):
        if self.enabled:
            try:
                pygame.mixer.music.unpause()
            except Exception:
                pass

    # --- SYNTHÉTISEUR RÉTRO 8-BIT INTÉGRÉ ---

    def register_synth_sound(self, key: str, duration: float, start_freq: float, end_freq: float, wave_type: str = "sine"):
        """Permet au jeu d'enregistrer un effet sonore 8-bit généré par programmation."""
        if not self.enabled:
            return
        try:
            sample_rate = 22050
            num_samples = int(sample_rate * duration)
            raw_data = bytearray()

            for i in range(num_samples):
                t = i / num_samples
                freq = start_freq + (end_freq - start_freq) * t
                phase = 2.0 * math.pi * freq * (i / sample_rate)

                if wave_type == "sine":
                    val = math.sin(phase)
                elif wave_type == "square":
                    val = 1.0 if (phase % (2 * math.pi)) < math.pi else -1.0
                elif wave_type == "triangle":
                    val = (2.0 / math.pi) * math.asin(math.sin(phase))
                else:
                    val = math.sin(phase)

                # Enveloppe d'atténuation linéaire (fade out)
                envelope = 1.0 - t
                sample = int(val * envelope * 24000)
                raw_data.extend(struct.pack("<h", sample))

            sound = pygame.mixer.Sound(buffer=bytes(raw_data))
            self._sounds[key] = sound
        except Exception as e:
            logger.warning("Erreur lors de la synthese du son '%s': %s", key, e)

    def register_noise_sound(self, key: str, duration: float = 0.1):
        """Génère un son de bruit blanc rétro pour les impacts, explosions ou bruit de pas."""
        if not self.enabled:
            return
        try:
            import random
            sample_rate = 22050
            num_samples = int(sample_rate * duration)
            raw_data = bytearray()

            for i in range(num_samples):
                t = i / num_samples
                val = random.uniform(-1.0, 1.0)
                envelope = 1.0 - t
                sample = int(val * envelope * 20000)
                raw_data.extend(struct.pack("<h", sample))

            sound = pygame.mixer.Sound(buffer=bytes(raw_data))
            self._sounds[key] = sound
        except Exception as e:
            logger.warning("Erreur lors de la synthese de bruit '%s': %s", key, e)
