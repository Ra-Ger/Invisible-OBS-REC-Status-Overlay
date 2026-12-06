# OBS REC Status Overlay

A lightweight Windows overlay showing **OBS Studio** recording status (`RECORDING` / `NOT RECORDING` / `NO OBS`) via **OBS WebSocket**, excluded from screen capture (`WDA_EXCLUDEFROMCAPTURE`), and automatically closing when OBS exits.

## Features

* **Live recording status:** Polls OBS WebSocket and updates text and color based on recording state.
* **Excluded from capture:** Uses the Win32 `SetWindowDisplayAffinity` API (`WDA_EXCLUDEFROMCAPTURE`) so the overlay is not captured in recordings.
* **Top-center placement:** Positions itself at the top center of the screen with a configurable top margin, and can be dragged with the left mouse button.
* **Opacity cycle & global hotkey:** Cycles opacity (`1.0` → `0.5` → `0.25` → `0.0` → `1.0`) on right-click or via the global hotkey **`Ctrl + Alt + F10`** (works even when the window is invisible or a game has focus).
* **Auto-exit:** Closes automatically once OBS is unreachable for longer than `grace_seconds`.
* **JSON config with fallback:** Generates `overlay_config.json` on first run and falls back to safe defaults if the file is missing or contains invalid values.

## How to Run

1. **Enable OBS WebSocket:**
   In OBS, open **Tools → WebSocket Server Settings**, enable the server, and note the port (default `4455`) and password.
2. **Install the Python dependency (64-bit):**
   ```bash
   pip install obsws-python
   
   
   
   ______________________________________________________________________________________________________________________________________________
 
 
   # OBS REC Status Overlay

Lekka nakładka na Windowsa pokazująca status nagrywania w **OBS Studio** (`RECORDING` / `NOT RECORDING` / `NO OBS`) za pomocą **OBS WebSocket**, wykluczona z przechwytywania ekranu (`WDA_EXCLUDEFROMCAPTURE`) i automatycznie zamykająca się po zamknięciu OBS-a.

## Funkcje

* **Status nagrywania na żywo:** odpytuje OBS WebSocket i zmienia kolor/napis w zależności od stanu nagrywania.
* **Wykluczenie z przechwytywania:** używa Win32 `SetWindowDisplayAffinity` (`WDA_EXCLUDEFROMCAPTURE`), dzięki czemu nakładka nie trafia do nagrania ekranu.
* **Pozycja na górze na środku:** domyślnie ustawia się na środku górnej krawędzi ekranu z konfigurowalnym marginesem, z możliwością przeciągania lewym przyciskiem myszy.
* **Cykl przezroczystości i globalny skrót:** przełącza przezroczystość (`1.0` → `0.5` → `0.25` → `0.0` → `1.0`) prawym przyciskiem myszy lub globalnym skrótem **`Ctrl + Alt + F10`** (działa również wtedy, gdy okno jest niewidoczne lub gra ma fokus).
* **Automatyczne zamykanie:** gdy połączenie z OBS zniknie na dłużej niż `grace_seconds`, nakładka sama się wyłącza.
* **Konfiguracja w JSON z fallbackiem:** przy pierwszym uruchomieniu tworzy `overlay_config.json` (jeśli brakuje pliku lub wartości są niepoprawne, używa bezpiecznych ustawień domyślnych).

## Jak uruchomić

1. **Włącz OBS WebSocket:**
   W OBS wejdź w **Narzędzia → Ustawienia WebSocket**, zaznacz **Włącz serwer WebSocket**, zanotuj port (domyślnie `4455`) i hasło.
2. **Zainstaluj zależność w Pythonie (64-bit):**
   ```bash
   pip install obsws-python