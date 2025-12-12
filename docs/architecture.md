# Game Architecture Blueprint
version: 1.2
status: Living Document

This document maps all class relationships, inheritance hierarchies, and system dependencies within the project. It serves as the primary technical reference for the codebase.

## 1. System Overview
The game follows a **Composition-over-Inheritance** structure for the Engine (Managers), and a deep **Inheritance** hierarchy for Game Entities. The `Game` class acts as the central Mediator.

### High-Level Flow
```mermaid
graph TD
    User[User Input] --> Input[InputProvider];
    Input --> Core[Game Core];
    Core -->|Orchestrates| Managers[Managers Layer];
    Managers -->|Updates| Entities[Entities];
    Entities -->|Renders| Screen[Display];
    
    subgraph DebugSystem
        Input -.->|Legacy Logs| LogManager[Console Logs];
    end
```

## 2. Core Systems (`src.core`)
### Game (`src.core.game_controller.Game`)
*   **Role**: Root Controller, Event Loop, State Machine.
*   **Composes**:
    *   `InputProvider`: `HumanInputController` or `AutoplayController` (Instrumented for Debug).
    *   **New API**: `get_aim_line_end()` -> `Vector2` (Screen Space Endpoint for HUD/Directional System).
    *   `UIManager`: Delegates rendering of HUD/Menus.
    *   `SpawnManager`: Delegates entity creation.
    *   `CollisionManager`: Delegates physics interactions.
    *   `LevelManager`: Delegates progression logic.
    *   `ParticleManager`: Delegates VFX creation.
    *   `DebugManager`: Delegates developer tools.
    *   `LogManager`: Delegates internal text logging (Console only, no UI).
    *   `draw_hud()`: Renders static UI overlay.
        *   **Directional Triangle**: Draws solid indicator orbiting player (Phase 3). Checks `SHOW_DIRECTIONAL_INDICATORS`.
        *   **Edge Markers**: Draws proximity portal bars at screen edges (Phase 4). Checks `SHOW_DIRECTIONAL_INDICATORS`.
    *   `DirectionManager`: Directional indicators backend.
    *   **Localization (Provider)**: `src.localization` package (Static Proxy).

## 3. Manager Layer (`src.managers`)
Managers encapsulate specific domain logic and are instantiated once by `Game`.
*   **SpawnManager**: Factory logic for Enemies/Powerups.
*   **DirectionManager**: Tracks the `primary_threat` (Projectile or Enemy) via `primary_threat_screen_pos`. Pure data provider.
*   **UIManager**: Renders the HUD and **Directional System**. Calculates Playable Viewport Intersection (Player->Target) for Axis-Aligned Portals.
*   **AssetManager**: Resource loading and caching (Images/Sounds).
*   **DataManager**: Persistence (Save/Load).

## 4. Entity Hierarchy (`src.entities`)
All game objects inherit from Pygame's `Sprite` and the project's `GameEntity`.

```mermaid
classDiagram
    pygame_Sprite <|-- GameEntity
    GameEntity <|-- Player
    GameEntity <|-- Enemy
    GameEntity <|-- Projectile
    GameEntity <|-- PowerUp
    GameEntity <|-- Particle

    Enemy <|-- FusibleEnemy
    Enemy <|-- Boss

    FusibleEnemy <|-- StandardZombie
    FusibleEnemy <|-- FastZombie
    FusibleEnemy <|-- TankZombie
    FusibleEnemy <|-- RangedZombie

    Boss <|-- Goliath
    Boss <|-- Hive

    PowerUp <|-- Medkit
    PowerUp <|-- Ammo
    PowerUp <|-- Shield

    Projectile <|-- PlayerBullet
    Projectile <|-- TankRock
    Projectile <|-- AcidOrb
    Projectile <|-- PurpleShard
    Projectile <|-- BloodShot
```

### Class Details
*   **GameEntity**:
    *   **Props**: `pos`, `vel`, `lifetime_timer`.
    *   **Role**: Physics integration, Lifetime management.
    *   **Dependencies**: `Timer` (Composition).
*   **Enemy**:
    *   **Props**: `health`, `speed`, `target`.
    *   **Role**: Pathfinding (Chase Player).
*   **FusibleEnemy**:
    *   **Props**: `last_fusion`.
    *   **Role**: Logic for merging with other enemies.
*   **Player**:
    *   **Role**: Input handling, Weapons state, Health.
    *   **Dependencies**: `InputProvider` (via Game).

## 5. Logic Flows
### Projectile -> Enemy
1.  `Game.update()` calls `zombies.update()` and `bullets.update()`.
2.  `Game.update()` calls `CollisionManager.check_collisions()`.
3.  `CollisionManager` detects overlap.
4.  `CollisionManager` calls `enemy.take_damage()`.

### Projectile -> Player
1.  `CollisionManager` detects `spits` vs `player`.
2.  Applies damage to `Player.health`.

### Managers -> Entities
*   **SpawnManager** is the *only* allowed creator of Enemies during gameplay loops.
*   **ParticleManager** is the *only* creator of `Particle` entities (Exceptions: `FusibleEnemy.grow` calls `game.particles` direct).

## 6. Project Structure
*   `src/core`: Main Loop, Logic, Rendering.
*   `src/managers`: Systems logic.
*   `src/entities`: Game Objects.
*   `src/ui`: User Interface classes.
*   `src/settings`: Configuration files.
*   `src/utils`: Helpers (Timer, Paths, Logs).

## 7. The Game Loop (`run`)
This details the precise sequence of operations in a single frame.

```python
while self.running:
    dt = clock.tick(FPS) / 1000.0  # Delta time in seconds
    self.handle_events()
    self.update(dt)
    self.draw()
```

### 7.1 Handle Events (`handle_events`)
*   **Pygame Pump**: `pygame.event.get()`.
*   **Quit Check**: `pygame.QUIT`.
*   **Input Manager**: Pass events to `input_provider.process_event()`.

### 7.2 Update (`update`)
*   **Phase 1: Game State Handling**
    *   If `Paused` or `Menu`: Skip logic, update UI animations only.
*   **Phase 2: Action Layer**
    *   `InputProvider.update()`: Refresh continuous key states.
    *   `GameLogic.update(dt)`:
        *   `Player.update(dt)` (Move, Cooldowns).
        *   `Zombies.update(dt)` (Pathfind, Fuse Cooldowns).
        *   `Projectiles.update(dt)` (Move, Check Bounds).
    *   `Camera.update(target=player)`.
*   **Phase 3: Systems**
    *   `CollisionManager.check_collisions()`: Resolve impacts.
    *   `SpawnManager.update()`: Spawn new enemies.
    *   `LevelManager.update()`: Check XP/Time thresholds.
    *   `ParticleManager.update(dt)`: Move/Fade VFX.

### 7.3 Draw (`draw`)
*   `RenderSystem.draw()`:
    *   **Clear** Canvas.
    *   **Draw World**: Apply Camera Offset.
    *   **Draw UI**: No Camera Offset (HUD).
    *   **Present**: Scale and Flip Buffer (Letterboxing).
