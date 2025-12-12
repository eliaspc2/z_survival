# Contributing Guide

Information for developers working on Z Survival.

## Directory Structure
*   **Core** (`src/core`): Main Loop, Game Logic, Settings.
*   **Managers** (`src/managers`): Systems (Spawn, Collision, AI, UI).
*   **Entities** (`src/entities`): Game Objects (Player, Zombies, Items).
*   **UI** (`src/ui`): Menu Screens and HUD components.

## Adding New Content

### Adding an Enemy
1.  Create class in `src/entities/zombies/`.
2.  Inherit from `Enemy` or `FusibleEnemy`.
3.  Define stats in `src/settings/gameplay.py`.
4.  Add import to `src/managers/spawn_manager.py` and add to `SPAWN_WEIGHTS`.

### Adding a Powerup
1.  Create class in `src/entities/powerups/`.
2.  Inherit from `PowerUp`.
3.  Define effect logic in `PowerUp.apply_effect` or `CollisionManager`.

## Conventions
*   **Language**: English for all code and comments. `localization` package for user text.
*   **Imports**: Use absolute imports (`from src.entities...`) to avoid circular dependency hell.
*   **Type Hinting**: Encouraged for new methods.

## Workflow
1.  Make changes.
2.  Run `main.py` or `.venv/Scripts/python main.py` to test.
3.  Check console for any new debug warnings.
4.  Use `DEBUG_AUTOPLAY_MODE = True` in `src/settings/debug.py` to verify logic.
