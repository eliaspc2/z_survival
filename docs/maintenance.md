# Maintenance Tasks Guide (Revised)

This guide defines the mandatory maintenance routines that **must be applied whenever any modification is made to the project**, ensuring long-term stability, consistency, and documentation accuracy. It also reflects updated project rules, including the fixed **10-file documentation limit** under `root/docs`.

---

## 1. Code Cleanup & Normalization

**Goal:** Maintain clean, readable, and intention-driven code.

### 1.1 Remove Dead Code

* Delete unused functions, classes, variables.
* Remove commented-out logic and abandoned experiments.

### 1.2 Eliminate Duplication

* Extract duplicated logic into helpers or shared base classes.

### 1.3 Comment Hygiene

* Remove comments describing *what* the code does (self-evident).
* Keep only comments explaining *why* or design reasoning.

### 1.4 Remove Magic Values

* Replace hardcoded numbers or strings with centralized constants.
* All gameplay constants belong in settings modules.

### 1.5 Naming Consistency

* Variables and functions: `snake_case`, descriptive.
* Classes: `PascalCase`.
* Modules: lowercase, meaningful.

---

## 2. Localization Integrity

**Goal:** Ensure all user-facing text is centralized and translatable.

### 2.1 English-Only Codebase

* All docstrings, internal comments, and identifiers must remain in English.

### 2.2 No Hardcoded User Text

* Remove any inline user-facing strings from game logic.
* Use the localization system: `localization.t(key)`.

### 2.3 Centralize UI Content

* All menu labels, messages, errors, notifications, and popup text must be defined inside the active locale file.
* Ensure locale files follow the correct structure and remain consistent across languages.

---

## 3. Import Management

**Goal:** Maintain a clean and stable dependency graph.

### 3.1 Remove Unused Imports

* Delete any import not referenced in the file.

### 3.2 Avoid Redundant or Wildcard Imports

* Do not use `from module import *`.
* Prefer explicit imports or module-level namespaces.

### 3.3 Prevent Circular Imports

* Break cycles by reorganizing modules, introducing utility layers, or deferring imports.

### 3.4 Import Order Rules

1. Standard Library
2. Third-party Packages
3. Local Modules

---

## 4. Structural Review

**Goal:** Validate that all modules follow clear, single responsibilities.

### 4.1 Module Scope

* Split modules that contain unrelated logic (e.g., UI + gameplay logic).

### 4.2 Decoupling & Abstraction

* Use events, controllers, or DTOs to avoid tight coupling.

### 4.3 Layer Separation

* Logic layer must not import UI directly.
* Introduce service or interface layers where necessary.

---

## 5. Documentation Sync (root/docs)

**Goal:** Ensure documentation remains correct and consistent.

### 5.1 Enforce 10-File Documentation Structure

* All official documentation must remain within `root/docs`.
* Do not exceed the 10-file limit.

### 5.2 Update Whenever Code Changes

* Update the relevant markdown file immediately when:

  * architecture changes
  * systems or entities are modified
  * gameplay rules change
  * configuration structure changes

### 5.3 Remove Obsolete Information

* Delete or rewrite any outdated sections.

### 5.4 Validate Snippets

* Code samples in documentation must reflect the current implementation.

---

## 6. Configuration Centralization

**Goal:** Maintain a clear, unified configuration architecture.

* All gameplay and engine constants belong in the appropriate settings files.
* Debug flags must be isolated from core settings.
* Ensure settings files remain coherent after any refactor.

---

## 7. Functional Testing

**Goal:** Guarantee correctness after every change.

### 7.1 Startup Tests

* Project must run without warnings or errors.

### 7.2 Core Loop Tests

* Movement, shooting, collision, and death logic must be validated.

### 7.3 Menu Navigation

* Ensure all menus can be fully navigated with keyboard/controller/autoplay.
* **Strict Click Validation**: Verify that clicking *outside* menu options does nothing.
* **Pause Check**: Verify `ESC`/`P` works in-game and correctly resumes.

### 7.4 Save/Load Tests

* Validate schema correctness and backward compatibility.

### 7.5 Error Handling

* Test behaviour with missing assets, malformed saves, and invalid configuration.

---

## 8. Performance Check

**Goal:** Maintain smooth gameplay performance.

### 8.1 FPS Stability

* Confirm stable performance across typical scenes.

### 8.2 Hot Loop Efficiency

* Review per-frame update/draw logic for unnecessary work.

### 8.3 Debug Impact

* Ensure debug features are disabled or optimized for production.

---

## 9. Final Verification

**Goal:** Ensure the project is clean and ready.

* No empty folders.
* No orphaned classes, assets, or configs.
* Code runs cleanly on first attempt.
* Documentation, settings, and localization are synchronized.

---

## 10. Cross-Cutting Consistency (New)

**Goal:** Reflect recent architectural changes.

### 10.1 Autoplay Integration

* Ensure autoplay hooks do not pollute user input pathways.
* Validate that events, menus, and AI-driven behaviours are documented.

### 10.2 Localization Expansion

* When adding languages, ensure consistency across all locale files.
* Verify that user strings removed from code are properly relocated.

### 10.3 Documentation Cohesion

* Cross-check all related markdown files to ensure they agree on terminology.

---

## 11. Development Changelog Tracking

**Goal:** Maintain a continuous internal audit log for all code changes.

### 11.1 Mandatory Entries
*   Every significant commit or modification (code, config, docs, architecture) **must** generate an entry in `dev_changelog.md`.

### 11.2 Entry Format
```
YYYY-MM-DD — [TYPE] — short message
```
*   **Types**: `FEATURE`, `FIX`, `REFACTOR`, `DOC`, `MAINT`, `REMOVE`, `ARCH`, `SETTINGS`.
*   Messages must be extremely short (one line).

### 11.3 Archival Policy
*   When `dev_changelog.md` approaches 1000 lines, archive it as `docs/history/dev_changelog_archive_XX.md`.
*   Archived files do not count toward the 10-file limit.

### 11.4 Scope Clarification
*   This log is purely for technical traceability.
*   It does **not** replace the user-facing `changelog.md` (version changelog).

---

## 12. Post-Maintenance Verification

**Goal:** Ensure system consistency after every maintenance task.

### 12.1 Mandatory Verification
*   No maintenance task is complete until verification passes.
*   Use `src.utils.maintenance_runner.run_post_maintenance_check()`.

### 12.2 Verification Pipeline
1.  Save current `ALLOW_DEBUG` state.
2.  Temporarily set `ALLOW_DEBUG = True`.
3.  Run sanity checks (Core imports, Settings load, Asset paths).
4.  **Restore** `ALLOW_DEBUG` to original state (using `try/finally`).
5.  Append result to `dev_changelog.md`.

### 12.3 Failure Handling
*   If any check fails, the verification must explicitly log the error.
*   The maintenance task is considered incomplete until the issue is resolved.

---

## 13. Backup Rules

**Goal:** Ensure backups are production-safe.

### 13.1 Pre-Backup Check
*   Before starting any backup, call `can_run_backup()`.
*   If `ALLOW_DEBUG == True`, the backup **must abort immediately**.

### 13.2 Logging
*   Blocked backups are logged to `dev_changelog.md` with reason.

### 13.3 State Preservation
*   The backup should reflect a clean, production-ready state.

---

## 14. Automated Version Updates (New)

**Goal:** Ensure the official version number always reflects the codebase state.

### 14.1 When to Bump Version
Increment the version number (Modify `display.py`) when:
*   Implementing a new visible feature (Feature Bump).
*   Altering game behavior or HUD (Feature/Fix Bump).
*   Modifying internal systems affecting compatibility (Minor Bump).
*   **Rule**: Increment version in `src/settings/display.py` for significant changes (Features, Behavior, System Refactors).
*   **Checklist**:
    1.  Update `VERSION`.
    2.  `compile_exe.bat` will produce `ZSurvival_<VERSION>.exe`.
    3.  Update `changelog.md` and `dev_changelog.md`.
    4.  **Verify**: Run `python tools/get_version.py` to confirm the new version is recognized.

---

## 15. Visual Feature Flags (Permanent)
*   **Rule**: Any new visual feature or assistive system (e.g., indicators, markers) MUST be togglable via a global flag in `src/settings`.
*   **Rule**: Logic involving angles/rotation MUST implement "Shortest Angular Distance" interpolation to prevent visual wrapping artifacts (jitter/jumps).

---

## 16. Methodology Iteration
*   **Goal**: Ensure the development process evolves with the project.
*   **Task**: Review `docs/methodology.md` periodically. If the actual workflow deviates from the document, update the document immediately.
*   **Trigger**: If a new type of task (e.g., Audio overhaul, AI integration) doesn't fit the existing MGID flow, proposing a methodology update is mandatory.

---

## 17. File Manifest Consistency
*   **Goal**: Ensure `docs/file_manifest.md` is an index of the physical codebase.
*   **Task**: Run `tools/update_manifest.py` whenever files are Created, Removed, Moved, or Renamed.
*   **Automation**: This is handled automatically by `maintenance_runner.py`.

---

This revised guide supersedes all earlier versions and reflects the updated architecture, documentation policy, and project workflow. Apply these tasks proactively whenever code is modified.
```
