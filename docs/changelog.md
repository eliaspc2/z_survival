# Changelog


## [2.3.1] - Maintenance Polish & VFX Fixes
### Fixed
- **VFX Update Loop**: Fixed critical bug where Dash Ghost and Pulse effects were not animating/fading.
- **Dash Visuals**: Ghost trail now reliably fades out.
- **Pause System**: Restored `ESC` / `P` functionality.
- **Menu Interaction**: Clicking empty space no longer triggers menu options (Strict Validation).

### Changed
- **Pulse Ability**: Visuals updated to "Solid Energy Sphere" (Explosion style) for better visibility.
- **Volume Controls**: Moved to Main Menu for easier access.

---

## [2.3.0] - Autoplay Decision Announcer
### Added
- **Decision Announcer**: New debug flag `DEBUG_AUTOPLAY_DECISION_LOG` to stream granular AI logic (Targeting intent, Hit/Miss rolls, Dodge vectors) to console.
- **Autoplay Instrumentation**: `AutoplayController` now logs "Why" it made specific moves or ability triggers.


### Added
- **Unified Documentation**: Consolidated entity, system, and architecture docs.
- **Maintenance Pass**: Cleaned up code, removed dead feature flags, and unified settings.

### Fixed
- **Autoplay "False Death"**: Fixed bug where menu transitions were detected as premature game end.
- **Autoplay Menus**: Fixed "Stuck in Difficulty Menu" blocking Autoplay runs.
- **Autoplay Logs**: Fixed "Executing PULSE" spam due to improper cooldown handling.
- **Autoplay Abilities**: AI now correctly triggers Dash and Pulse abilities during tests (One-shot actions).
- **Autoplay Visibility**: AI no longer targets enemies hidden behind UI bars.
- **FusibleEnemy Bug**: Fixed sprite size not updating after growth.

### Changed
- **Player Refactor**: Merged `player_core` and `player_abilities` back into `Player` class for simplicity.
- **Safe Dash**: Dash now teleports 300px to a scanned "Safe Spot" (away from enemies).
- **Visuals**: Increased Glow Radius for Bosses (Goliath/Hive).
- **SpawnManager**: Refactored to remove magic values and fix imports.
- **Project Structure**: Consolidated documentation into 8 key files.

---

## [2.1.0] - Asset Organization & Debug System
### Added
- **Asset Organization**: Images reorganized into subfolders (`img/enemies/`, `img/projectiles/`, etc.)
- **Debug Flags System**: Configurable via `settings.py`:
  - `ALLOW_DEBUG`: Master switch for all debug features
  - `GOD_MODE`: Invincibility mode
  - `DEBUG_OVERLAY`: Entity event logging
  - `DEBUG_INPUT_LOG`: Input logging
  - `DEBUG_ASSET_LOADING`: Asset loading verbose logs
  - `DEBUG_GAME_EVENTS`: Game event logging (spawns, level ups, collisions)
- **Mouse Inversion**: `INVERT_MOUSE_BUTTONS` flag to swap mouse buttons

### Changed
- **Project Structure**: Migrated from MVA to Core/Managers/Entities pattern
- **AssetManager**: Enhanced error logging with full paths
- **Enemy.load_image**: Fixed to use AssetManager correctly

### Removed
- **F1/F2 Hotkeys**: Debug is now entirely configuration-based

---

## [2.0.0] - Model-View-Action Refactor
### Added
- **MVA Architecture**: Restructuring into `model`, `view`, and `action` directories
- **Docs**: Comprehensive documentation
- **Timer**: Restored `src/model/utils/timer.py`
- **Save & Resume**: Session persistence via Pause Menu

### Changed
- **Auto-Fire**: Cooldown increased to 1200ms
- **Main Menu**: Fixed Black Screen bug

### Fixed
- `ModuleNotFoundError` imports
- `Timer` class compatibility
- `Bee` entity initialization crash
- `Rapid Fire` infinite rate bug
- `NameError` for missing `GREY` constant

### Removed
- Legacy directories (`core`, `managers`, `ui`)

---

## [1.0.0] - Initial Release
- Base game functionalities
- Standard, Fast, Tank, Ranged zombies
- Goliath and Hive bosses
- Initial Save/Load system
