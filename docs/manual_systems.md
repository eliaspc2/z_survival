# Systems Manual

This document details the core technical systems of the game engine.

## 1. Input System
**Interface**: `src.core.input.input_provider.InputProvider`

Decouples Human input from AI input.
*   **HumanInputController**: Maps Keyboard/Mouse to actions.
*   **AutoplayController**: Simulates input for QA.

**Actions**: `LEFT`, `RIGHT`, `UP`, `DOWN`, `SHOOT`, `DASH` (Q), `PULSE` (E), `PAUSE`.

### Autoplay (QA Bot)
When `DEBUG_AUTOPLAY_MODE` is enabled, the `AutoplayController` simulates player input.

#### Decision Announcer
The AI is instrumented with a dedicated debugging subsystem controlled by `DEBUG_AUTOPLAY_DECISION_LOG`.
*   **Role**: Provides transparency into the AI's logic (White-box testing).
*   **Output**: Streams to the console via `LogManager` (does NOT appear in UI).
*   **Dependency**: Requires both `ALLOW_DEBUG` and `DEBUG_AUTOPLAY_DECISION_LOG` to be True.

#### Decision Pipeline
The Announcer logs events at each stage of the decision loop:
1.  **Evaluation**: Scans environment (Distance to enemies, Projectile trajectories, Health).
2.  **Intent**: Calculates probabilities (e.g. "70% Hit Chance").
    *   *Log*: `Targeting Zombie #123 | Intent: HIT (Roll 0.65 < 0.70)`
3.  **Action Selection**: Chooses between Shoots, Dashes, or Pickups.
    *   *Log*: `Dodge Triggered! Vector: (0.5, -0.8)`
    *   *Log*: `Pulse Triggered (Enemies Nearby: 5)`
4.  **Execution**: Updates the virtual input state.

---

## 2. Render System
**Class**: `src.core.render.render_system.RenderSystem`

*   **Logical Canvas**: Fixed `1280x720` resolution. Scaled to window size maintaining aspect ratio.
*   **Layering**: Background -> Decals -> Projectiles -> Enemies -> Player -> Particles -> UI -> HUD.
*   **Camera**: Offsets drawing position based on Player tracking and Screen Shake.

---

## 3. Collision System
**Class**: `src.managers.collision_manager.CollisionManager`

Uses `pygame.sprite` optimized collision functions.
*   **Bullet vs Zombie**: Damage Zombie, destroy Bullet.
*   **Player vs Zombie**: Damage Player (unless Shielded), Knockback.
*   **Zombie vs Zombie**: Fusion logic (check coincidence and cooldowns).
*   **Player vs Powerup**: Collect effect.

---

## 4. Spawn System
**Class**: `src.managers.spawn_manager.SpawnManager`

*   **Wave Logic**: Timed spawns (`spawn_rate`). Rate increases with Level.
*   **Positioning**: Random edge of screen + Padding. Ensures entities enter smoothly.
*   **Boss Events**: Stops normal spawning when Boss is active. Triggers Boss spawn at fixed Levels (5, 10).

---

## 5. User Interface (UI)
**Interface**: `src.ui.ui.UIManager` & `src.ui.menus`

*   **Interaction Model**: Strict Click Validation.
    *   Clicking empty space does **NOT** trigger actions.
    *   Cursor must explicitly collide with the active text/button Rect.
*   **Input Flow**: 
    *   `InputProvider` captures `PAUSE` request.
    *   `Game.run` loop checks `is_pause_requested()` every frame.
    *   Transitions to `menu_pause` overlay.
*   **Volume Control**: Located in Main Menu (Start Screen) for immediate access.

### 5.1 Aim System API
*   `Game.get_aim_line_end()`: Returns precise **Screen Coordinates** of the yellow aim dash tip.
*   **Usage**: Used by `DirectionManager` (Phase 2+) to anchor the directional triangle.
*   **Consistency**: Matches `UIManager.draw_aim_line` visuals (Angle + Offset + Length).

---

## 6. Visual Effects (VFX)
**Module**: `src.entities.base.vfx`

*   **Logic**: Explicit "Alpha Subtraction".
    *   Visuals do not rely on `Timer` inheritance for fading effectively.
    *   `update()` manually subtracts alpha based on `dt` until 0, then kills entity.
*   **Styles**:
    *   **GhostSprite**: Dash Trail. Fades out linear.
    *   **PulseWave**: "Explosion" Style (Filled Circle + Border). Expands and fades.

---

## 7. Directional System (Phase 1)
**Class**: `src.managers.direction_manager.DirectionManager`

### 7.1 Threat Priority
*   **Purpose**: To guide the player towards off-screen threats.
*   **Threat Priority**:
    1.  **Hostile Projectiles** (Acid/Spit) - IMMEDIATE THREAT.
    2.  **Enemies** (Nearest Zombie).

### 7.2 Components
*   **Aim Line**: Shows mouse aiming direction.
*   **Directional Triangle**: Orbits player, pointing to `primary_threat`.
*   **Edge Markers**: Portals on viewport edge indicating off-screen threat position.

### 7.3 Logic
Math backend for tracking off-screen enemies.
        *   **Responsibility**: Controlled by `UIManager` (Viewport Owner).
        *   **Boundary**: Strictly defined by **Playable Viewport** (Screen minus Header/Footer).
        *   **Origin Reference**: Ray cast from **Player Position** on screen to Target.
        *   **Rendering**: **Axis-Aligned** rectangles (horizontal/vertical) at the boundary edge. No radial rotation.
        *   **Visibility**: Only appears when enemy is OUTSIDE the Viewport.
