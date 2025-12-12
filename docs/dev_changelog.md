# Development Changelog (Internal Audit Log)

This file tracks all individual changes for development traceability.
Format: `YYYY-MM-DD — [TYPE] — short message`
Types: FEATURE, FIX, REFACTOR, DOC, MAINT, REMOVE, ARCH, SETTINGS

---

2025-12-10 — DOC — Created dev_changelog.md for internal traceability
2025-12-10 — FEATURE — Added DEBUG_AUTOPLAY_DECISION_LOG flag
2025-12-10 — FEATURE — Implemented Autoplay Decision Announcer (log pipeline)
2025-12-10 — DOC — Updated architecture.md with Autoplay->LogManager link
2025-12-10 — DOC — Expanded manual_systems.md with Decision Pipeline section
2025-12-10 — FIX — Fixed _calc_dodge_vector signature (TypeError crash)
2025-12-10 — FIX — Fixed Autoplay ability spam (one-shot action steps)
2025-12-10 — SETTINGS — Added BOSS_GOLIATH_GLOW_RADIUS and BOSS_HIVE_GLOW_RADIUS
2025-12-10 — REFACTOR — Refactored SpawnManager imports and removed magic values
2025-12-10 — DOC — Synchronized changelog.md with version 2.3.0
2025-12-10 — FEATURE — Created maintenance_runner.py (Post-Maintenance Verification)
2025-12-10 — DOC — Added Sections 12 & 13 to maintenance.md (Verification + Backup Rules)
2025-12-10 — FEATURE — Created transfer_project.ps1 (ZIP-based atomic project transfer)
2025-12-11 — REFACTOR — Cleaned root directory (Moved scripts/spec to tools/)
2025-12-11 — FIX — Fixed icon path in ZSurvival.spec
2025-12-11 — FIX — Fixed icon path in ZSurvival.spec
2025-12-11 — FEATURE — Added pre-compile checks (Debug flag verification) to compile_exe.bat
2025-12-11 — SETTINGS — Enabled AUDIO (ENABLE_AUDIO=False)
2025-12-11 — REFACTOR — Renamed build system to "Compile" (compile_exe.bat)
2025-12-11 — FEATURE — Upgraded pre_compile_check.py to Auto-Config (Enforces settings automatically)
2025-12-11 — INTEGRATION — Added Auto-Config to backup_to_S.bat (Enforces Clean State on Backup)
2025-12-11 — FEATURE — Enhanced Auto-Config with Save/Restore (Non-destructive release setup)
2025-12-11 — FIX — Converted build to Single-File Portable EXE (--onefile, embedded assets)
2025-12-11 — FIX — Restored functionality of Volume Buttons in Main Menu settings
2025-12-11 — FIX — Added missing API methods (change_vol_sfx/music) to SoundManager to prevent crashes
2025-12-11 — FIX — Added missing API methods (change_vol_sfx/music) to SoundManager to prevent crashes
2025-12-11 — FIX — Intercepted 'SELECT' action to separate Volume Clicks from Game Start (Robust Event Handling)
2025-12-11 — REFACTOR — Moved Volume Controls to Main Menu (Design UX)
2025-12-11 — REFACTOR — Moved Volume Controls to Main Menu (Design UX)
2025-12-11 — FIX — Implemented Strict Click Validation (Empty Space clicks no longer trigger actions)
2025-12-11 — FIX — Aligned Volume Button Click Zones with Rendered Text (Fixed Vertical Offset)
2025-12-11 — FIX — Restored Pause Functionality (Linked Input events to Game Loop state)
2025-12-11 — FIX — Corrected Dash Ghost lifecycle (Fixed API mismatch preventing cleanup)
2025-12-11 — POLISH — Extended Pulse Effect duration (+0.5s) for better visibility
2025-12-11 — REFACTOR — Updated Pulse Visuals to match Explosion Style (Filled Circle + Border)
2025-12-11 — REFACTOR — Updated Pulse Visuals to match Explosion Style (Filled Circle + Border)
2025-12-11 — FIX — Hardened Ghost cleanup logic (Brute force timer check)
2025-12-11 — FIX — Hardened Ghost cleanup logic (Brute force timer check)
2025-12-11 — REFACTOR — Implemented explicit "Subtraction Fade" logic for Ghost and Pulse (Removed inheritance dependency for transparency)
2025-12-11 — DOC — Updated Systems Manual and Maintenance Guide with new UI/VFX architecture
2025-12-11 — FIX — CRITICAL: Added VFX sprites to update loop (Previously missing from ParticleManager group)
2025-12-11 — POLISH — Extended Pulse Effect duration (+0.5s) for better visibility
2025-12-11 — BUILD — Added automatic versioned filename for release executable
2025-12-11 — FEATURE — Implemented DirectionManager (Phase 1 Math Backend)
2025-12-11 — FEATURE — Added aim endpoint API for directional system (Phase 2)
2025-12-11 — DOC — Added version update rule to maintenance tasks
2025-12-11 — FEATURE — Added on-screen directional triangle (Phase 3)
2025-12-11 — FIX — Corrected directional triangle to follow enemy direction (not aim)
2025-12-11 — FIX — Directional triangle now persists and always tracks the nearest enemy
2025-12-11 — FIX — Implemented continuous angular interpolation for directional triangle
2025-12-11 — FEATURE — Added SHOW_DIRECTIONAL_INDICATORS global flag
2025-12-11 — DOC — Added permanent maintenance rule for visualization flags and angular continuity
2025-12-11 — FEATURE — Implemented Edge Markers with portal effect (Phase 4)
2025-12-11 — FIX — Fixed Edge Marker visibility (Safety Margin + Size Increase)
2025-12-11 — DOC — Rewritten and normalized project methodology (English, maintenance-driven)
2025-12-11 — FIX — Corrected `docs/methodology.md` to be 100% English (removed appended Portuguese text)
2025-12-11 — FIX — Force Overwrite `docs/methodology.md` to ensure cleanup
2025-12-11 — DOC — Added LLM Instructions to README and Methodology Review to Maintenance
2025-12-11 — REFACTOR — Changed Edge Markers from Screen-Edge to Player-Awareness Radial Projection
2025-12-11 — FIX — Fixed Radial Portal visibility logic (decoupled from screen bounds)
2025-12-12 — FIX — Corrected edge marker placement to use playable area boundary (header/footer aware)
2025-12-12 — REFACTOR — Moved Portal logic to UI to enforce strict Playable Viewport boundaries (Removed DM projection)
2025-12-12 — FIX — Edge markers now align to playable viewport edges (axis-aligned, no radial rotation)
2025-12-12 — FEATURE — Directional indicator now prioritizes hostile projectiles over enemies
2025-12-11 — FEATURE — Implemented Automated File Manifest Governance
2025-12-11 — MAINT — Integrated `update_manifest.py` into `run_game.bat` (runs on success)
2025-12-11 — MAINT — Post-maintenance verification PASSED
2025-12-11 — MAINT — Post-maintenance verification PASSED
2025-12-11 — MAINT — Post-maintenance verification PASSED
2025-12-11 — MAINT — Post-maintenance verification PASSED
2025-12-11 — MAINT — Post-maintenance verification PASSED
2025-12-11 — MAINT — Post-maintenance verification PASSED
2025-12-12 — MAINT — Post-maintenance verification PASSED
2025-12-12 — MAINT — Post-maintenance verification PASSED
2025-12-12 — MAINT — Post-maintenance verification PASSED
2025-12-12 — MAINT — Post-maintenance verification PASSED
2025-12-12 — MAINT — Post-maintenance verification PASSED
2025-12-12 — MAINT — Post-maintenance verification PASSED
