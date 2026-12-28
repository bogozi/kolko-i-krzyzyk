# -*- coding: utf-8 -*-
"""
KÓŁKO I KRZYŻYK 4.47 — Gomoku 9x9
Tkinter | Windows | komputer AI lub dwóch graczy
Wersja samodzielna: główny program i system audio w jednym pliku.

Muzyka:
- oryginalny, generowany przez program motyw elektroniczny (ok. 18 sekund),
- bez sampli i bez melodii utworu Daft Punk "Veridis Quo",
- zapętlany w tle; domyślnie włączony,
- wspólny przełącznik dźwięku w Opcjach;
Na Windows odtwarzanie wykorzystuje wbudowany moduł winsound.
Na innych systemach efekty korzystają z root.bell(), bez muzyki w tle.

Ikona opcjonalna obok programu: kolko_i_krzyzyk_4_4.ico

Kompilacja Windows (w katalogu z plikiem i ikoną):
pyinstaller --clean --noconfirm --onefile --windowed --name "Kolko_i_Krzyzyk_4_47" --icon="kolko_i_krzyzyk_4_4.ico" --add-data "kolko_i_krzyzyk_4_4.ico;." kik_v447.py
"""

import os
import sys
import json
import ctypes
import random
import math
import struct
import tempfile
import wave
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    import winsound
except ImportError:
    winsound = None

APP_ID = "OpenAI.KolkoIKrzyzyk.Wersja4_47"
ICON_NAME = "kolko_i_krzyzyk_4_4.ico"
SIZE, WIN = 9, 5
EMPTY, X, O = "", "X", "O"

BG = "#172B4D"
PANEL = "#203B63"
CELL = "#29466F"
HOVER = "#3A5E8C"
WHITE = "#F4F7FB"
MUTED = "#B8CBE2"
CYAN = "#65E5FF"
RED = "#FF7777"
GOLD = "#F8D66D"

LANG = {
    "pl": {
        "title": "Kółko i krzyżyk 4.47 — Gomoku 9x9",
        "game": "KÓŁKO I KRZYŻYK", "version": "WERSJA 4.47  •  GOMOKU 9×9  •  5 W LINII",
        "gear": "⚙", "mode": "Tryb gry:", "ai_mode": "Gracz kontra komputer",
        "two_mode": "Dwóch graczy", "mode_hint": "Gracz kontra komputer   |   dwóch graczy",
        "new": "NOWA GRA", "board": "PLANSZA 9 × 9", "history": "HISTORIA RUCHÓW",
        "undo": "COFNIJ RUCH", "save": "ZAPISZ GRĘ", "load": "WCZYTAJ GRĘ",
        "scores_reset": "ZERUJ WYNIKI", "rules": "Zwycięstwo: 5 znaków w linii\nPoziomo • pionowo • po skosie",
        "status_x": "Ruch gracza: X", "score": "X: {x}   O: {o}   Remisy: {d}",
        "win_x": "Wygrywa gracz X!", "win_o_ai": "Wygrywa komputer O!",
        "win_o": "Wygrywa gracz O!", "draw": "Remis! Plansza jest pełna.",
        "ai_turn": "Ruch komputera: O", "your_turn": "Twój ruch: X",
        "new_title": "Nowa gra", "new_confirm": "Wyczyścić bieżącą planszę i historię?",
        "reset_title": "Zerowanie wyników", "reset_confirm": "Wyzerować całą punktację?",
        "save_title": "Zapisz rozgrywkę", "save_ok": "Rozgrywka została zapisana.",
        "load_title": "Wczytaj rozgrywkę", "load_ok": "Rozgrywka została wczytana.",
        "save_error": "Błąd zapisu", "load_error": "Błąd odczytu",
        "move": "Ruch {n}: {s} na {c}", "save_type": "Pliki gry JSON",
        "options": "Opcje", "language": "Język", "appearance": "Wygląd",
        "dark": "Motyw ciemny", "light": "Motyw jasny",
        "apply": "Zastosuj", "cancel": "Anuluj", "settings": "Ustawienia gry",
        "music": "Dźwięk", "music_on": "Dźwięk włączony (domyślnie)",
        "music_off": "Dźwięk wyłączony",
        "music_board": "MUZYCZNA PLANSZA", "music_board_title": "Muzyczna plansza 9 × 9",
        "music_board_info": "Kliknij pole, aby zagrać nutę. Wzór: nuta MIDI = 60 + (kolumna + wiersz).",
        "music_board_sequence": "Sekwencja", "music_board_play": "ODTWÓRZ SEKWENCJĘ",
        "music_board_clear": "WYCZYŚĆ", "music_board_note": "Pole {coord} → MIDI {note} ({name})",
        "music_board_empty": "Kliknij pola planszy, aby ułożyć melodię.",
    },
    "en": {
        "title": "Tic-tac-toe 4.47 — Gomoku 9x9",
        "game": "TIC-TAC-TOE", "version": "VERSION 4.47  •  GOMOKU 9×9  •  5 IN A ROW",
        "gear": "⚙", "mode": "Game mode:", "ai_mode": "Player vs computer",
        "two_mode": "Two players", "mode_hint": "Player vs computer   |   two players",
        "new": "NEW GAME", "board": "BOARD 9 × 9", "history": "MOVE HISTORY",
        "undo": "UNDO MOVE", "save": "SAVE GAME", "load": "LOAD GAME",
        "scores_reset": "RESET SCORES", "rules": "Victory: 5 symbols in a row\nHorizontal • vertical • diagonal",
        "status_x": "Player's turn: X", "score": "X: {x}   O: {o}   Draws: {d}",
        "win_x": "Player X wins!", "win_o_ai": "Computer O wins!",
        "win_o": "Player O wins!", "draw": "Draw! The board is full.",
        "ai_turn": "Computer's turn: O", "your_turn": "Your turn: X",
        "new_title": "New game", "new_confirm": "Clear the current board and move history?",
        "reset_title": "Reset scores", "reset_confirm": "Reset all scores?",
        "save_title": "Save game", "save_ok": "The game has been saved.",
        "load_title": "Load game", "load_ok": "The game has been loaded.",
        "save_error": "Save error", "load_error": "Load error",
        "move": "Move {n}: {s} at {c}", "save_type": "JSON game files",
        "options": "Options", "language": "Language", "appearance": "Appearance",
        "dark": "Dark theme", "light": "Light theme",
        "apply": "Apply", "cancel": "Cancel", "settings": "Game settings",
        "music": "Sound", "music_on": "Sound on (default)",
        "music_off": "Sound off",
        "music_board": "MUSICAL BOARD", "music_board_title": "Musical board 9 × 9",
        "music_board_info": "Click a square to play a note. Formula: MIDI note = 60 + (column + row).",
        "music_board_sequence": "Sequence", "music_board_play": "PLAY SEQUENCE",
        "music_board_clear": "CLEAR", "music_board_note": "Square {coord} → MIDI {note} ({name})",
        "music_board_empty": "Click board squares to compose a melody.",
    },
    "de": {
        "title": "Tic-Tac-Toe 4.47 — Gomoku 9x9",
        "game": "TIC-TAC-TOE", "version": "VERSION 4.47  •  GOMOKU 9×9  •  5 IN EINER REIHE",
        "gear": "⚙", "mode": "Spielmodus:", "ai_mode": "Spieler gegen Computer",
        "two_mode": "Zwei Spieler", "mode_hint": "Spieler gegen Computer   |   zwei Spieler",
        "new": "NEUES SPIEL", "board": "SPIELFELD 9 × 9", "history": "ZUGVERLAUF",
        "undo": "ZUG ZURÜCK", "save": "SPIEL SPEICHERN", "load": "SPIEL LADEN",
        "scores_reset": "ERGEBNISSE ZURÜCKSETZEN", "rules": "Sieg: 5 Zeichen in einer Reihe\nWaagerecht • senkrecht • diagonal",
        "status_x": "Spieler am Zug: X", "score": "X: {x}   O: {o}   Unentschieden: {d}",
        "win_x": "Spieler X gewinnt!", "win_o_ai": "Computer O gewinnt!",
        "win_o": "Spieler O gewinnt!", "draw": "Unentschieden! Das Feld ist voll.",
        "ai_turn": "Computer am Zug: O", "your_turn": "Du bist am Zug: X",
        "new_title": "Neues Spiel", "new_confirm": "Aktuelles Spielfeld und Zugverlauf löschen?",
        "reset_title": "Ergebnisse zurücksetzen", "reset_confirm": "Alle Ergebnisse zurücksetzen?",
        "save_title": "Spiel speichern", "save_ok": "Das Spiel wurde gespeichert.",
        "load_title": "Spiel laden", "load_ok": "Das Spiel wurde geladen.",
        "save_error": "Speicherfehler", "load_error": "Ladefehler",
        "move": "Zug {n}: {s} auf {c}", "save_type": "JSON-Spieldateien",
        "options": "Optionen", "language": "Sprache", "appearance": "Darstellung",
        "dark": "Dunkles Design", "light": "Helles Design",
        "apply": "Übernehmen", "cancel": "Abbrechen", "settings": "Spieleinstellungen",
        "music": "Ton", "music_on": "Ton eingeschaltet (Standard)",
        "music_off": "Ton ausgeschaltet",
        "music_board": "MUSIKALISCHES SPIELFELD", "music_board_title": "Musikfeld 9 × 9",
        "music_board_info": "Klicke ein Feld, um einen Ton zu spielen. Formel: MIDI-Note = 60 + (Spalte + Zeile).",
        "music_board_sequence": "Sequenz", "music_board_play": "SEQUENZ ABSPIELEN",
        "music_board_clear": "LÖSCHEN", "music_board_note": "Feld {coord} → MIDI {note} ({name})",
        "music_board_empty": "Klicke Felder an, um eine Melodie zu komponieren.",
    },
}

THEMES = {
    "dark": {"BG": "#172B4D", "PANEL": "#203B63", "CELL": "#29466F",
             "HOVER": "#3A5E8C", "WHITE": "#F4F7FB", "MUTED": "#B8CBE2",
             "CYAN": "#65E5FF", "RED": "#FF7777", "GOLD": "#F8D66D",
             "LIST": "#12243E", "ACCENT": "#00AEEF", "BUTTON": "#31577F"},
    "light": {"BG": "#EAF0F7", "PANEL": "#FFFFFF", "CELL": "#D8E5F2",
              "HOVER": "#B8D2EA", "WHITE": "#20344D", "MUTED": "#536B84",
              "CYAN": "#0077B6", "RED": "#C62828", "GOLD": "#B77900",
              "LIST": "#F1F5F9", "ACCENT": "#087DB5", "BUTTON": "#527A9F"},
}

def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

if sys.platform == "win32":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Wbudowany system audio — całość znajduje się w tym jednym pliku.
# Windows: winsound; pozostałe systemy: bezpieczny fallback root.bell().
# Pliki WAV są przechowywane w katalogu tymczasowym użytkownika.
# ---------------------------------------------------------------------------
_SOUND_DIR = Path(tempfile.gettempdir()) / "kik_sounds"
_SAMPLE_RATE = 22050

try:
    import winsound
except ImportError:
    winsound = None

_SAMPLE_RATE = 22050

_SOUND_DIR = Path(tempfile.gettempdir()) / "kik_sounds"

def _write_tone(path: Path, frequency: float, duration: float,
                volume: float = 0.18) -> None:
    count = max(1, int(_SAMPLE_RATE * duration))
    samples = bytearray()
    for i in range(count):
        t = i / _SAMPLE_RATE
        fade_in = min(1.0, i / max(1, int(_SAMPLE_RATE * 0.012)))
        fade_out = min(1.0, (count - i) / max(1, int(_SAMPLE_RATE * 0.035)))
        value = int(32767 * volume * min(fade_in, fade_out) *
                    math.sin(2 * math.pi * frequency * t))
        samples.extend(struct.pack('<h', value))
    with wave.open(str(path), 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(_SAMPLE_RATE)
        wav.writeframes(samples)

def _write_melody(path: Path, notes, durations, volume: float = 0.18) -> None:
    if len(notes) != len(durations):
        raise ValueError('Liczba nut musi odpowiadać liczbie czasów.')
    samples = bytearray()
    for note, duration in zip(notes, durations):
        duration = float(duration)
        if not 0 < duration <= 10:
            raise ValueError('Czas każdej nuty musi być większy od 0 i nie większy niż 10 s.')
        frequency = 440.0 * (2.0 ** ((int(note) - 69) / 12.0))
        count = int(_SAMPLE_RATE * duration)
        for i in range(count):
            t = i / _SAMPLE_RATE
            fade_in = min(1.0, i / max(1, int(_SAMPLE_RATE * 0.012)))
            fade_out = min(1.0, (count - i) / max(1, int(_SAMPLE_RATE * 0.035)))
            value = int(32767 * volume * min(fade_in, fade_out) *
                        math.sin(2.0 * math.pi * frequency * t))
            samples.extend(struct.pack('<h', value))
    with wave.open(str(path), 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(_SAMPLE_RATE)
        wav.writeframes(samples)

def _write_background(path: Path) -> None:
    """Generuje 18-sekundowy, autorski motyw ambient/electro."""
    chords = ((110.00, 164.81, 220.00), (98.00, 146.83, 196.00),
              (130.81, 196.00, 261.63), (116.54, 174.61, 233.08))
    melody = (440.00, 392.00, 329.63, 392.00, 493.88, 440.00, 392.00, 329.63)
    total = int(_SAMPLE_RATE * 18)
    samples = bytearray()
    for i in range(total):
        t = i / _SAMPLE_RATE
        chord = chords[int(t // 4.5) % len(chords)]
        local = t % 4.5
        fade = min(1.0, t / 0.8, (18.0 - t) / 1.0)
        pad = sum(math.sin(2 * math.pi * f * t + j * 0.4) * (0.075 / (j + 1))
                  for j, f in enumerate(chord))
        pulse = (0.5 + 0.5 * math.sin(2 * math.pi * 0.5 * t)) ** 2
        note_freq = melody[int(t / 0.75) % len(melody)]
        env = max(0.0, 1.0 - (local % 0.75) / 0.75)
        lead = math.sin(2 * math.pi * note_freq * t) * 0.045 * env
        bass = math.sin(2 * math.pi * (chord[0] / 2) * t) * 0.035
        sample = max(-1.0, min(1.0, (pad + lead + bass) * (0.55 + 0.45 * pulse) * fade))
        samples.extend(struct.pack('<h', int(sample * 32767)))
    with wave.open(str(path), 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(_SAMPLE_RATE)
        wav.writeframes(samples)

class AudioController:
    """Jeden kontroler dla muzyki w tle, ruchu, zwycięstwa i remisu."""
    def __init__(self, root, enabled: bool = True):
        self.root = root
        self.enabled = bool(enabled)
        self.available = winsound is not None
        self._resume_after = None
        self._closed = False
        self.files = {}
        if self.available:
            try:
                _SOUND_DIR.mkdir(parents=True, exist_ok=True)
                self.files = {
                    'background': _SOUND_DIR / 'background.wav',
                    'move': _SOUND_DIR / 'move.wav',
                    'win': _SOUND_DIR / 'win.wav',
                    'draw': _SOUND_DIR / 'draw.wav',
                    'melody': _SOUND_DIR / 'melody.wav',
                }
                if not self.files['background'].exists():
                    _write_background(self.files['background'])
                if not self.files['move'].exists():
                    _write_tone(self.files['move'], 660, 0.10, 0.16)
                if not self.files['win'].exists():
                    _write_melody(self.files['win'], [72, 76, 79, 84],
                                  [0.16, 0.16, 0.18, 0.42], 0.20)
                if not self.files['draw'].exists():
                    _write_melody(self.files['draw'], [67, 65, 62],
                                  [0.18, 0.18, 0.32], 0.18)
                if not self.files['melody'].exists():
                    _write_melody(self.files['melody'], [60, 62, 64, 65, 67],
                                  [0.5, 0.5, 1.0, 0.5, 1.0], 0.16)
            except (OSError, ValueError, wave.Error):
                self.available = False

    def _cancel_resume(self):
        if self._resume_after is not None:
            try:
                self.root.after_cancel(self._resume_after)
            except Exception:
                pass
            self._resume_after = None

    def _stop_stream(self):
        if self.available:
            try:
                winsound.PlaySound(None, winsound.SND_PURGE)
            except (RuntimeError, OSError):
                pass

    def start_music(self):
        if not self.enabled or not self.available or self._closed:
            return
        self._cancel_resume()
        try:
            winsound.PlaySound(str(self.files['background']),
                               winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
        except (RuntimeError, OSError):
            self.available = False

    def stop_music(self):
        self._cancel_resume()
        self._stop_stream()

    def set_enabled(self, enabled: bool):
        self.enabled = bool(enabled)
        if self.enabled:
            self.start_music()
        else:
            self.stop_music()

    def _play_effect(self, name: str, duration_ms: int):
        if not self.enabled or self._closed:
            return
        if not self.available:
            try:
                self.root.bell()
            except Exception:
                pass
            return
        self._cancel_resume()
        self._stop_stream()
        try:
            winsound.PlaySound(str(self.files[name]),
                               winsound.SND_FILENAME | winsound.SND_ASYNC)
            self._resume_after = self.root.after(duration_ms + 120, self.start_music)
        except (RuntimeError, OSError):
            self.available = False

    def play_move(self):
        self._play_effect('move', 100)

    def play_win(self):
        self._play_effect('win', 920)

    def play_draw(self):
        self._play_effect('draw', 680)

    def play_simple_melody(self):
        self._play_effect('melody', 3500)

    def play_note(self, midi_note: int, duration: float = 0.32):
        """Odtwarza pojedynczą nutę MIDI (zakres edukacyjnej planszy: 60–76)."""
        try:
            midi_note = int(midi_note)
            if not 0 <= midi_note <= 127:
                raise ValueError("Numer nuty MIDI musi mieścić się w zakresie 0–127.")
            path = _SOUND_DIR / f"board_note_{midi_note}_{int(duration * 1000)}.wav"
            if self.available and not path.exists():
                _write_melody(path, [midi_note], [duration], 0.20)
            if self.available:
                self._play_path(path, int(duration * 1000))
            elif self.enabled and not self._closed:
                self.root.bell()
        except (OSError, ValueError, wave.Error):
            try:
                self.root.bell()
            except Exception:
                pass

    def _play_path(self, path: Path, duration_ms: int):
        if not self.enabled or self._closed:
            return
        self._cancel_resume()
        self._stop_stream()
        try:
            winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            self._resume_after = self.root.after(duration_ms + 100, self.start_music)
        except (RuntimeError, OSError):
            self.available = False

    def play_sequence(self, notes, duration: float = 0.32):
        """Odtwarza listę nut po kolei, bez blokowania pętli Tkintera."""
        if not notes or not self.enabled or self._closed:
            return
        notes = [int(note) for note in notes]
        if any(note < 0 or note > 127 for note in notes):
            raise ValueError("Nuty MIDI muszą mieścić się w zakresie 0–127.")
        if not self.available:
            try:
                self.root.bell()
            except Exception:
                pass
            return
        self._cancel_resume()
        self._stop_stream()
        duration_ms = int(duration * 1000)
        def play_at(index):
            if self._closed or not self.enabled:
                return
            if index >= len(notes):
                self.start_music()
                return
            note = notes[index]
            path = _SOUND_DIR / f"board_note_{note}_{duration_ms}.wav"
            try:
                if not path.exists():
                    _write_melody(path, [note], [duration], 0.20)
                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            except (OSError, RuntimeError, wave.Error):
                self.available = False
                self.start_music()
                return
            self._resume_after = self.root.after(duration_ms + 45, lambda: play_at(index + 1))
        play_at(0)

    def close(self):
        self._closed = True
        self._cancel_resume()
        self._stop_stream()


class GomokuEngine:
    DIRECTIONS = ((1, 0), (0, 1), (1, 1), (1, -1))

    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]
        self.moves = []
        self.current = X
        self.winner = None
        self.winning_cells = []
        self.last_move = None

    @staticmethod
    def inside(r, c):
        return 0 <= r < SIZE and 0 <= c < SIZE

    def play(self, r, c, symbol=None):
        if self.winner or not self.inside(r, c) or self.board[r][c] != EMPTY:
            return False
        symbol = symbol or self.current
        if symbol not in (X, O):
            return False
        self.board[r][c] = symbol
        self.moves.append({"number": len(self.moves) + 1, "row": r, "col": c, "symbol": symbol})
        self.last_move = (r, c)
        line = self.winning_line(r, c, symbol)
        if line:
            self.winner, self.winning_cells = symbol, line
        elif len(self.moves) == SIZE * SIZE:
            self.winner = "DRAW"
        else:
            self.current = O if symbol == X else X
        return True

    def winning_line(self, r, c, symbol):
        for dr, dc in self.DIRECTIONS:
            line = [(r, c)]
            rr, cc = r + dr, c + dc
            while self.inside(rr, cc) and self.board[rr][cc] == symbol:
                line.append((rr, cc)); rr += dr; cc += dc
            rr, cc = r - dr, c - dc
            while self.inside(rr, cc) and self.board[rr][cc] == symbol:
                line.insert(0, (rr, cc)); rr -= dr; cc -= dc
            if len(line) >= WIN:
                return line
        return []

    def undo_one(self):
        if not self.moves:
            return False
        move = self.moves.pop()
        self.board[move["row"]][move["col"]] = EMPTY
        self.winner, self.winning_cells = None, []
        self.last_move = (self.moves[-1]["row"], self.moves[-1]["col"]) if self.moves else None
        self.current = move["symbol"]
        return True

    def undo_turn(self, against_ai):
        if not self.moves:
            return 0
        count = 1 if self.undo_one() else 0
        if against_ai and self.moves and self.current == O:
            self.undo_one()
            count += 1
        return count

    def export_data(self, mode, scores):
        return {"format": "gomoku-9x9-v1", "size": SIZE, "win": WIN,
                "mode": mode, "scores": scores, "moves": self.moves}

    def import_data(self, data):
        # Validate into a temporary engine so a bad file never damages the
        # currently running game.
        if not isinstance(data, dict):
            raise ValueError("Nieprawidłowy plik gry: oczekiwano obiektu JSON.")
        if data.get("format") != "gomoku-9x9-v1":
            raise ValueError("Nieobsługiwany format pliku.")
        if data.get("size") != SIZE or data.get("win") != WIN:
            raise ValueError("Plik nie odpowiada zasadom 9x9 i 5 w linii.")
        moves = data.get("moves")
        if not isinstance(moves, list) or len(moves) > SIZE * SIZE:
            raise ValueError("Nieprawidłowa lista ruchów.")

        candidate = GomokuEngine()
        for index, item in enumerate(moves):
            if not isinstance(item, dict):
                raise ValueError("Nieprawidłowy wpis w historii ruchów.")
            try:
                r, c, symbol = item["row"], item["col"], item["symbol"]
            except KeyError as exc:
                raise ValueError("Brak danych ruchu w historii.") from exc
            if (isinstance(r, bool) or not isinstance(r, int) or
                    isinstance(c, bool) or not isinstance(c, int) or
                    symbol not in (X, O)):
                raise ValueError("Nieprawidłowe dane ruchu.")
            expected = X if index % 2 == 0 else O
            if symbol != expected or not candidate.play(r, c, symbol):
                raise ValueError("Nieprawidłowy ruch lub kolejność w historii gry.")

        self.board = candidate.board
        self.moves = candidate.moves
        self.current = candidate.current
        self.winner = candidate.winner
        self.winning_cells = candidate.winning_cells
        self.last_move = candidate.last_move

class GomokuAI:
    def candidates(self, board):
        occupied = [(r, c) for r in range(SIZE) for c in range(SIZE) if board[r][c] != EMPTY]
        if not occupied:
            return [(SIZE // 2, SIZE // 2)]
        result = set()
        for r, c in occupied:
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < SIZE and 0 <= cc < SIZE and board[rr][cc] == EMPTY:
                        result.add((rr, cc))
        return list(result)

    def line_count(self, board, r, c, symbol, dr, dc):
        count, ends = 1, 0
        for sign in (1, -1):
            rr, cc = r + sign * dr, c + sign * dc
            while 0 <= rr < SIZE and 0 <= cc < SIZE and board[rr][cc] == symbol:
                count += 1; rr += sign * dr; cc += sign * dc
            if 0 <= rr < SIZE and 0 <= cc < SIZE and board[rr][cc] == EMPTY:
                ends += 1
        return count, ends

    def wins_at(self, board, r, c, symbol):
        board[r][c] = symbol
        won = any(self.line_count(board, r, c, symbol, dr, dc)[0] >= WIN
                  for dr, dc in GomokuEngine.DIRECTIONS)
        board[r][c] = EMPTY
        return won

    def evaluate(self, board, r, c, symbol):
        weights = {1: 2, 2: 15, 3: 120, 4: 1800, 5: 1000000}
        score = 0
        for dr, dc in GomokuEngine.DIRECTIONS:
            count, ends = self.line_count(board, r, c, symbol, dr, dc)
            value = weights[min(count, 5)]
            score += value if ends == 2 else value // 3 if ends == 1 else 0
        return score

    def choose(self, board):
        moves = self.candidates(board)
        if not moves:
            return None
        for r, c in moves:
            if self.wins_at(board, r, c, O):
                return r, c
        for r, c in moves:
            if self.wins_at(board, r, c, X):
                return r, c
        center = (SIZE - 1) / 2
        best_score, best = None, []
        for r, c in moves:
            board[r][c] = O
            attack = self.evaluate(board, r, c, O)
            board[r][c] = EMPTY
            board[r][c] = X
            defense = self.evaluate(board, r, c, X)
            board[r][c] = EMPTY
            score = attack + int(defense * 0.9) + 8 - abs(r-center) - abs(c-center)
            if best_score is None or score > best_score:
                best_score, best = score, [(r, c)]
            elif score == best_score:
                best.append((r, c))
        return random.choice(best)

class GomokuApp:
    def __init__(self, root):
        self.root = root
        self.game = GomokuEngine()
        self.ai = GomokuAI()
        self.mode = tk.StringVar(value="ai")
        self.scores = {"X": 0, "O": 0, "DRAW": 0}
        self.buttons = {}
        self.icon_handle = None
        self.language, self.theme, self.music_enabled = "pl", "dark", True
        self.settings_path = os.path.join(os.path.expanduser("~"), ".gomoku_9x9_settings.json")
        self.audio = AudioController(root, enabled=self.music_enabled)
        self.load_settings()
        self.audio.set_enabled(self.music_enabled)
        self.apply_palette()
        self.configure_window()
        self.build_ui()
        self.refresh()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def t(self, key):
        return LANG.get(self.language, LANG["pl"]).get(key, LANG["pl"].get(key, key))

    def load_settings(self):
        try:
            with open(self.settings_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.language = data.get("language", "pl")
            self.theme = data.get("theme", "dark")
            self.music_enabled = bool(data.get("music", True))
            if self.language not in LANG: self.language = "pl"
            if self.theme not in THEMES: self.theme = "dark"
        except (OSError, ValueError, TypeError):
            pass

    def save_settings(self):
        try:
            with open(self.settings_path, "w", encoding="utf-8") as f:
                json.dump({"language": self.language, "theme": self.theme,
                           "music": self.music_enabled}, f, ensure_ascii=False, indent=2)
        except OSError as exc:
            messagebox.showwarning(self.t("settings"), str(exc), parent=self.root)

    def apply_palette(self):
        globals().update(THEMES[self.theme])

    def configure_window(self):
        self.root.title(self.t("title"))
        self.root.geometry("1120x790")
        self.root.minsize(980, 700)
        self.root.configure(bg=BG)
        icon = resource_path(ICON_NAME)
        if os.path.isfile(icon):
            try:
                self.root.iconbitmap(icon)
                self.root.iconbitmap(default=icon)
            except Exception:
                pass
            if sys.platform == "win32":
                try:
                    self.root.update_idletasks()
                    self.set_native_icon(icon)
                except Exception:
                    pass

    def set_native_icon(self, icon_path):
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.LoadImageW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint,
                                      ctypes.c_int, ctypes.c_int, ctypes.c_uint]
        user32.SendMessageW.restype = ctypes.c_ssize_t
        user32.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t,
                                        ctypes.c_ssize_t]
        hicon = user32.LoadImageW(None, os.path.abspath(icon_path), 1, 0, 0, 0x10 | 0x40)
        if hicon:
            self.icon_handle = hicon
            hwnd = self.root.winfo_id()
            user32.SendMessageW(hwnd, 0x0080, 0, hicon)
            user32.SendMessageW(hwnd, 0x0080, 1, hicon)

    def build_ui(self):
        for child in self.root.winfo_children():
            child.destroy()
        self.buttons = {}
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=18, pady=(12, 8))
        tk.Label(header, text=self.t("game"), font=("Segoe UI", 23, "bold"),
                 fg=WHITE, bg=BG).pack(side="left")
        tk.Label(header, text=self.t("version"), font=("Segoe UI", 10, "bold"),
                 fg="#80D8FF" if self.theme == "dark" else "#087DB5",
                 bg=BG).pack(side="right", padx=(0, 10))
        tk.Button(header, text=self.t("gear"), command=self.open_options,
                  font=("Segoe UI Symbol", 15, "bold"), bg=PANEL, fg=WHITE,
                  activebackground=HOVER, relief="flat", bd=0, width=3,
                  cursor="hand2").pack(side="right", padx=(0, 8))

        toolbar = tk.Frame(self.root, bg=PANEL)
        toolbar.pack(fill="x", padx=18, pady=5)
        tk.Label(toolbar, text=self.t("mode"), font=("Segoe UI", 10, "bold"),
                 fg=WHITE, bg=PANEL).pack(side="left", padx=(12, 5), pady=9)
        self.mode_display = tk.StringVar(value=self.t("ai_mode" if self.mode.get() == "ai" else "two_mode"))
        combo = ttk.Combobox(toolbar, textvariable=self.mode_display,
                             values=(self.t("ai_mode"), self.t("two_mode")),
                             state="readonly", width=22)
        combo.pack(side="left", padx=4, pady=7)
        combo.bind("<<ComboboxSelected>>", self.mode_changed)
        tk.Label(toolbar, text=self.t("mode_hint"), font=("Segoe UI", 9),
                 fg=MUTED, bg=PANEL).pack(side="left", padx=10)
        tk.Button(toolbar, text=self.t("music_board"), command=self.open_music_board,
                  bg=THEMES[self.theme]["BUTTON"], fg="white", relief="flat",
                  font=("Segoe UI", 9, "bold"), padx=10, pady=6).pack(side="left", padx=6, pady=6)
        tk.Button(toolbar, text=self.t("new"), command=self.new_game,
                  bg=THEMES[self.theme]["ACCENT"], fg="white", relief="flat",
                  font=("Segoe UI", 9, "bold"), padx=12, pady=6).pack(side="right", padx=10, pady=6)

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=18, pady=10)
        board_panel = tk.Frame(main, bg=PANEL)
        board_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        side = tk.Frame(main, bg=PANEL, width=300)
        side.pack(side="right", fill="y")
        side.pack_propagate(False)
        self.build_board(board_panel)
        self.build_side_panel(side)

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=18, pady=(0, 12))
        self.status = tk.Label(footer, text=self.t("status_x"),
                               font=("Segoe UI", 13, "bold"), fg=WHITE, bg=BG)
        self.status.pack(side="left")
        self.score_label = tk.Label(footer, text="", font=("Segoe UI", 11, "bold"),
                                    fg=GOLD, bg=BG)
        self.score_label.pack(side="right")

    def build_board(self, parent):
        tk.Label(parent, text=self.t("board"), font=("Segoe UI", 13, "bold"),
                 fg=WHITE, bg=PANEL).pack(pady=(12, 5))
        grid = tk.Frame(parent, bg=PANEL)
        grid.pack(expand=True, padx=10, pady=8)
        tk.Label(grid, text="", width=3, bg=PANEL).grid(row=0, column=0)
        for c in range(SIZE):
            tk.Label(grid, text=chr(65+c), width=4, font=("Segoe UI", 9, "bold"),
                     fg="#A9D8FF" if self.theme == "dark" else "#315B80",
                     bg=PANEL).grid(row=0, column=c+1, padx=1, pady=2)
        for r in range(SIZE):
            tk.Label(grid, text=str(r+1), width=3, font=("Segoe UI", 9, "bold"),
                     fg="#A9D8FF" if self.theme == "dark" else "#315B80",
                     bg=PANEL).grid(row=r+1, column=0, padx=2)
            for c in range(SIZE):
                button = tk.Button(grid, text="", width=4, height=2,
                    font=("Segoe UI", 13, "bold"), bg=CELL, fg=WHITE,
                    activebackground=HOVER, relief="raised", bd=1,
                    command=lambda rr=r, cc=c: self.cell_click(rr, cc))
                button.grid(row=r+1, column=c+1, padx=1, pady=1, sticky="nsew")
                button.bind("<Enter>", lambda event, b=button: self.hover(b))
                button.bind("<Leave>", lambda event: self.refresh_board())
                self.buttons[(r, c)] = button

    def build_side_panel(self, parent):
        tk.Label(parent, text=self.t("history"), font=("Segoe UI", 13, "bold"),
                 fg=WHITE, bg=PANEL).pack(pady=(12, 8))
        frame = tk.Frame(parent, bg=PANEL)
        frame.pack(fill="both", expand=True, padx=10)
        self.history = tk.Listbox(frame, font=("Consolas", 10), bg=LIST, fg=WHITE,
                                  selectbackground="#287CB5", activestyle="none", relief="flat")
        self.history.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.history.yview)
        scroll.pack(side="right", fill="y")
        self.history.configure(yscrollcommand=scroll.set)
        self.history.bind("<<ListboxSelect>>", self.history_selected)
        actions = [(self.t("undo"), self.undo), (self.t("save"), self.save_game),
                   (self.t("load"), self.load_game), (self.t("scores_reset"), self.reset_scores)]
        for label, callback in actions:
            tk.Button(parent, text=label, command=callback, bg=THEMES[self.theme]["BUTTON"],
                      fg="white", activebackground=HOVER, font=("Segoe UI", 9, "bold"),
                      relief="flat", pady=7).pack(fill="x", padx=12, pady=4)
        tk.Label(parent, text=self.t("rules"), font=("Segoe UI", 8),
                 fg=MUTED, bg=PANEL, justify="center").pack(pady=10)

    def open_music_board(self):
        """Otwiera niezależną planszę edukacyjną: współrzędne zamieniają się w nuty."""
        win = tk.Toplevel(self.root)
        win.title(self.t("music_board_title"))
        win.configure(bg=BG)
        win.resizable(False, False)
        win.transient(self.root)
        sequence = []
        note_names = ("C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B")
        def note_name(number):
            return f"{note_names[number % 12]}{number // 12 - 1}"
        tk.Label(win, text=self.t("music_board_info"), bg=BG, fg=WHITE,
                 font=("Segoe UI", 10), wraplength=560, justify="center").pack(padx=18, pady=(16, 10))
        board = tk.Frame(win, bg=PANEL)
        board.pack(padx=16, pady=6)
        tk.Label(board, text="", width=3, bg=PANEL).grid(row=0, column=0)
        for col in range(SIZE):
            tk.Label(board, text=chr(65 + col), width=4, bg=PANEL, fg=CYAN,
                     font=("Segoe UI", 9, "bold")).grid(row=0, column=col + 1, padx=1, pady=2)
        for row in range(SIZE):
            tk.Label(board, text=str(row + 1), width=3, bg=PANEL, fg=CYAN,
                     font=("Segoe UI", 9, "bold")).grid(row=row + 1, column=0, padx=2)
            for col in range(SIZE):
                midi = 60 + col + row
                coord = chr(65 + col) + str(row + 1)
                tk.Button(board, text=note_name(midi), width=4, height=2,
                          font=("Segoe UI", 9, "bold"), bg=CELL, fg=WHITE,
                          activebackground=HOVER, relief="raised", bd=1,
                          command=lambda r=row, c=col, n=midi, co=coord:
                              add_note(r, c, n, co)).grid(row=row + 1, column=col + 1,
                                                          padx=1, pady=1, sticky="nsew")
        info = tk.Label(win, text=self.t("music_board_empty"), bg=BG, fg=GOLD,
                        font=("Segoe UI", 10, "bold"), wraplength=560)
        info.pack(padx=14, pady=(10, 4))
        sequence_label = tk.Label(win, text=self.t("music_board_sequence") + ": —",
                                  bg=BG, fg=MUTED, font=("Consolas", 9), wraplength=560)
        sequence_label.pack(padx=14, pady=4)
        def update_sequence():
            if sequence:
                sequence_label.configure(text=self.t("music_board_sequence") + ": " +
                    "  →  ".join(f"{item[1]} ({item[2]})" for item in sequence))
            else:
                sequence_label.configure(text=self.t("music_board_sequence") + ": —")
        def add_note(row, col, midi, coord):
            sequence.append((midi, coord, note_name(midi)))
            info.configure(text=self.t("music_board_note").format(
                coord=coord, note=midi, name=note_name(midi)))
            update_sequence()
            self.audio.play_note(midi)
        controls = tk.Frame(win, bg=BG)
        controls.pack(fill="x", padx=14, pady=(8, 14))
        tk.Button(controls, text=self.t("music_board_play"), command=lambda: self.audio.play_sequence(
            [item[0] for item in sequence]), bg=THEMES[self.theme]["ACCENT"], fg="white",
            relief="flat", font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left", padx=4)
        def clear_sequence():
            sequence.clear()
            info.configure(text=self.t("music_board_empty"))
            update_sequence()
        tk.Button(controls, text=self.t("music_board_clear"), command=clear_sequence,
                  bg=THEMES[self.theme]["BUTTON"], fg="white", relief="flat",
                  font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left", padx=4)
        win.update_idletasks()
        win.geometry(f"+{self.root.winfo_rootx()+50}+{self.root.winfo_rooty()+35}")

    def open_options(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("options"))
        win.transient(self.root)
        win.resizable(False, False)
        win.configure(bg=PANEL)
        win.grab_set()
        lang_var = tk.StringVar(value=self.language)
        theme_var = tk.StringVar(value=self.theme)
        music_var = tk.BooleanVar(value=self.music_enabled)
        tk.Label(win, text=self.t("options"), font=("Segoe UI", 15, "bold"),
                 fg=WHITE, bg=PANEL).pack(padx=22, pady=(16, 8))
        tk.Label(win, text=self.t("language"), font=("Segoe UI", 10, "bold"),
                 fg=WHITE, bg=PANEL).pack(anchor="w", padx=22, pady=(8, 3))
        for code, label in (("pl", "🇵🇱 Polski"), ("en", "🇬🇧 English"), ("de", "🇩🇪 Deutsch")):
            tk.Radiobutton(win, text=label, variable=lang_var, value=code,
                bg=PANEL, fg=WHITE, selectcolor=BG, activebackground=PANEL,
                activeforeground=WHITE).pack(anchor="w", padx=28)
        tk.Label(win, text=self.t("appearance"), font=("Segoe UI", 10, "bold"),
                 fg=WHITE, bg=PANEL).pack(anchor="w", padx=22, pady=(12, 3))
        for code, key in (("dark", "dark"), ("light", "light")):
            tk.Radiobutton(win, text=self.t(key), variable=theme_var, value=code,
                bg=PANEL, fg=WHITE, selectcolor=BG, activebackground=PANEL,
                activeforeground=WHITE).pack(anchor="w", padx=28)
        tk.Label(win, text=self.t("music"), font=("Segoe UI", 10, "bold"),
                 fg=WHITE, bg=PANEL).pack(anchor="w", padx=22, pady=(12, 3))
        tk.Radiobutton(win, text=self.t("music_on"), variable=music_var, value=True,
            bg=PANEL, fg=WHITE, selectcolor=BG, activebackground=PANEL,
            activeforeground=WHITE).pack(anchor="w", padx=28)
        tk.Radiobutton(win, text=self.t("music_off"), variable=music_var, value=False,
            bg=PANEL, fg=WHITE, selectcolor=BG, activebackground=PANEL,
            activeforeground=WHITE).pack(anchor="w", padx=28)

        buttons = tk.Frame(win, bg=PANEL)
        buttons.pack(fill="x", padx=18, pady=18)
        def apply():
            self.language = lang_var.get()
            self.theme = theme_var.get()
            self.music_enabled = music_var.get()
            self.save_settings()
            self.audio.set_enabled(self.music_enabled)
            win.destroy()
            self.apply_palette()
            self.configure_window()
            self.build_ui()
            self.refresh()
        tk.Button(buttons, text=self.t("apply"), command=apply,
                  bg=THEMES[self.theme]["ACCENT"], fg="white", relief="flat",
                  padx=14, pady=6).pack(side="left", expand=True, padx=4)
        tk.Button(buttons, text=self.t("cancel"), command=win.destroy,
                  bg=THEMES[self.theme]["BUTTON"], fg="white", relief="flat",
                  padx=14, pady=6).pack(side="left", expand=True, padx=4)
        win.update_idletasks()
        win.geometry(f"+{self.root.winfo_rootx()+self.root.winfo_width()//2-win.winfo_width()//2}+{self.root.winfo_rooty()+self.root.winfo_height()//2-win.winfo_height()//2}")

    def hover(self, button):
        if button["text"] == "":
            button.configure(bg=HOVER)

    def cell_click(self, r, c):
        if self.game.winner or (self.mode.get() == "ai" and self.game.current == O):
            return
        if self.game.play(r, c):
            self.after_move()
            if self.mode.get() == "ai" and not self.game.winner:
                self.root.after(220, self.computer_move)

    def computer_move(self):
        if self.mode.get() != "ai" or self.game.winner or self.game.current != O:
            return
        move = self.ai.choose(self.game.board)
        if move and self.game.play(move[0], move[1], O):
            self.after_move()

    def after_move(self):
        if self.game.winner == X:
            self.scores["X"] += 1
            self.audio.play_win()
        elif self.game.winner == O:
            self.scores["O"] += 1
            self.audio.play_win()
        elif self.game.winner == "DRAW":
            self.scores["DRAW"] += 1
            self.audio.play_draw()
        else:
            # Ruch na planszy gra nutę: MIDI = 60 + wiersz + kolumna (zakres 60–76).
            # Krótszy czas trwania nuty odróżnia dźwięk gracza O od gracza X.
            move = self.game.moves[-1]
            self.audio.play_note(60 + move["row"] + move["col"],
                                 0.32 if move["symbol"] == X else 0.26)
        self.refresh()

    def new_game(self):
        if self.game.moves and not messagebox.askyesno(self.t("new_title"), self.t("new_confirm")):
            return
        self.game.reset()
        self.refresh()

    def undo(self):
        if not self.game.moves:
            return
        # A completed game has already contributed one point to the score.
        # Remove that point when its final move is undone.
        result = self.game.winner
        if result in (X, O, "DRAW"):
            self.scores[result] = max(0, self.scores.get(result, 0) - 1)
        self.game.undo_turn(self.mode.get() == "ai")
        self.refresh()

    def mode_changed(self, event=None):
        self.mode.set("ai" if self.mode_display.get() == self.t("ai_mode") else "two")
        self.game.reset()
        self.refresh()

    def reset_scores(self):
        if not messagebox.askyesno(self.t("reset_title"), self.t("reset_confirm")):
            return
        self.scores = {"X": 0, "O": 0, "DRAW": 0}
        self.refresh_score()

    def refresh(self):
        self.refresh_board()
        self.refresh_history()
        self.refresh_status()
        self.refresh_score()

    def refresh_board(self):
        winning = set(self.game.winning_cells)
        for (r, c), button in self.buttons.items():
            symbol = self.game.board[r][c]
            fg = CYAN if symbol == X else RED if symbol == O else WHITE
            bg = GOLD if (r, c) in winning else CELL
            if self.game.last_move == (r, c) and not winning:
                bg = "#426B98"
            button.configure(text=symbol, fg=fg, bg=bg, activebackground=HOVER)

    def refresh_history(self):
        self.history.delete(0, tk.END)
        for move in self.game.moves:
            coord = chr(65 + move["col"]) + str(move["row"] + 1)
            self.history.insert(tk.END, f'{move["number"]:02d}.  {move["symbol"]}   {coord}')
        if self.game.moves:
            self.history.see(tk.END)

    def refresh_status(self):
        if self.game.winner == X:
            text = self.t("win_x")
        elif self.game.winner == O:
            text = self.t("win_o_ai") if self.mode.get() == "ai" else self.t("win_o")
        elif self.game.winner == "DRAW":
            text = self.t("draw")
        elif self.mode.get() == "ai":
            text = self.t("ai_turn") if self.game.current == O else self.t("your_turn")
        else:
            text = self.t("status_x").replace("X", self.game.current)
        self.status.configure(text=text, fg=GOLD if self.game.winner else WHITE)

    def refresh_score(self):
        self.score_label.configure(text=self.t("score").format(
            x=self.scores["X"], o=self.scores["O"], d=self.scores["DRAW"]))

    def history_selected(self, event=None):
        selection = self.history.curselection()
        if not selection:
            return
        move = self.game.moves[selection[0]]
        coord = chr(65 + move["col"]) + str(move["row"] + 1)
        self.status.configure(text=self.t("move").format(
            n=move["number"], s=move["symbol"], c=coord), fg=MUTED)

    def save_game(self):
        filename = filedialog.asksaveasfilename(
            title=self.t("save_title"), defaultextension=".json",
            filetypes=[(self.t("save_type"), "*.json")], initialfile="gomoku_9x9.json")
        if not filename:
            return
        data = self.game.export_data(self.mode.get(), self.scores)
        try:
            with open(filename, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            messagebox.showinfo(self.t("save_title"), self.t("save_ok"))
        except OSError as exc:
            messagebox.showerror(self.t("save_error"), str(exc))

    def load_game(self):
        filename = filedialog.askopenfilename(
            title=self.t("load_title"), filetypes=[(self.t("save_type"), "*.json")])
        if not filename:
            return
        try:
            with open(filename, "r", encoding="utf-8") as file:
                data = json.load(file)
            new_game = GomokuEngine()
            new_game.import_data(data)

            # Validate scores before changing any live application state.
            loaded = data.get("scores", {})
            if not isinstance(loaded, dict):
                raise ValueError("Nieprawidłowy format wyników w pliku.")
            new_scores = {}
            for key in ("X", "O", "DRAW"):
                value = loaded.get(key, 0)
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValueError("Wyniki muszą być nieujemnymi liczbami całkowitymi.")
                new_scores[key] = value

            mode = data.get("mode", "ai")
            new_mode = mode if mode in ("ai", "two") else "ai"
            self.game = new_game
            self.scores = new_scores
            self.mode.set(new_mode)
            if hasattr(self, "mode_display"):
                self.mode_display.set(self.t("ai_mode" if new_mode == "ai" else "two_mode"))
            self.refresh()
            messagebox.showinfo(self.t("load_title"), self.t("load_ok"))
            if self.mode.get() == "ai" and self.game.current == O and not self.game.winner:
                self.root.after(220, self.computer_move)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, json.JSONDecodeError) as exc:
            messagebox.showerror(self.t("load_error"), str(exc))

    def close(self):
        self.audio.close()
        self.root.destroy()

def main():
    root = tk.Tk()
    GomokuApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
