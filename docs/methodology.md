# 📘 **Methodology Guide — Maintenance-Gated Iterative Development (MGID)**

**The official development workflow for this project.**

---

## 🎯 1. Objective

This methodology ensures:
*   **Continuous Evolution** without accumulating technical debt.
*   **Living Documentation** that stays synchronized with code.
*   **Zero Hidden Regressions** through mandatory verification gates.
*   **Architectural Clarity** and strict responsibility boundaries.
*   **Total Traceability** of every change.

Every task must pass through mandatory *gates* (Maintenance, Documentation, Verification) before being considered complete. This prevents project degradation over time.

---

## 🧠 2. Core Principles

### **2.1 Incremental Development**
Work is divided into small, complete phases. Each phase produces a functional, testable, and integrated unit of work. We do not commit "broken" or "work-in-progress" states to the main branch logic.

### **2.2 Iterative Refinement**
Features are refined over multiple cycles. Errors and misconceptions are corrected rapidly in short loops.

### **2.3 Maintenance-Gated Workflow**
A task is **NEVER** finished until:
1.  Maintenance tasks have been applied.
2.  Documentation is updated.
3.  Internal verifications (Sanity Checks) have passed.
4.  Changelogs are updated.

This gate is non-negotiable.

### **2.4 Documentation as Source of Truth**
Documentation describes the **current state** of the system, not its history or future aspirations. If the code changes, the documentation must change immediately.

### **2.5 Feature Flags & Safety**
All visual, assistive, or experimental features must be controlled by a global flag (e.g., in `src/settings`). This ensures the game remains stable even if a new feature fails.

---

## 🛠️ 3. The Work Cycle

Every Feature, Fix, or Refactoring must follow this strict cycle:

### **Step 1 — Understand Context**
Before touching code:
*   Read `architecture.md`.
*   Read `manual_systems.md` relevant to the task.
*   Identify cross-system impacts.
*   **Never implement without understanding where it fits.**

### **Step 2 — Define the Task**
The task must be small, objective, verifiable, and isolated. Avoid broad, dispersed changes that are hard to track.

### **Step 3 — Incremental Implementation**
Implement only what is necessary for the current phase.
*   Do not solve future phases prematurely.
*   Typical flow: Backend -> Integration -> Visualization -> Polish.

### **Step 4 — Apply Maintenance Tasks**
Whenever code changes, you **must** apply the Core Maintenance Tasks defined in **`maintenance.md`**:
*   Clean dead code and duplication.
*   Organize imports.
*   Validate naming conventions.
*   Ensure no circular dependencies.
*   Verify settings/flags consistency.

### **Step 5 — Update Documentation**
Update only the relevant files in `root/docs`:
*   `architecture.md`: If structure changed.
*   `manual_systems.md`: If behavior changed.
*   `manual_entities.md`: If entities changed.
*   `data_schema.md`: If save data changed.
*   `gameplay.md`: If rules changed.

### **Step 6 — Update Changelogs**
*   **User-facing**: Update `changelog.md` if the change is visible/significant.
*   **Technical**: Always update `dev_changelog.md` with:
    ```
    YYYY-MM-DD — [TYPE] — Short description
    ```
    Types: `FEATURE`, `FIX`, `REFACTOR`, `DOC`, `MAINT`, `ARCH`, `SETTINGS`, `REMOVE`.

### **Step 7 — Execute Verification**
Run the automated verification script:
`python src/utils/maintenance_runner.py`
*   Passes only if the build is healthy, imports are correct, and debug states are safe.

### **Step 8 — Delivery**
Only after steps 1-7 are complete is the task considered "Done".

---

## 🧹 4. Core Maintenance Tasks

The `maintenance.md` file acts as the backbone of this methodology. It contains the specific checklists. However, the **Core Tasks** applicable to any project under this methodology are:

1.  **Code Cleanup**: Removal of dead code, duplication, and unused imports.
2.  **Architectural Coherence**: Ensuring no module violates its responsibility scope.
3.  **Documentation Sync**: Keeping docs reflected as a snapshot of the code.
4.  **Settings Validation**: Ensuring all magic values are constants and flags exist.
5.  **Integrity Checks**: Automated verification of the build pipeline.

**Project-Specific Extensions**:
Each project extends this core. For *Z-Survival*, this includes:
*   Input Provider separation (Human vs Autoplay).
*   Asset path validation.
*   Pygame initialization checks.
*   Save schema migration rules.

---

## 📐 5. Golden Rules

### **5.1 Never Skip Maintenance**
Skipping maintenance today creates technical debt that kills the project tomorrow.

### **5.2 Every Visual Feature Needs a Flag**
If it draws on screen or assists the player, it must be togglable.

### **5.3 Documentation is Code**
Incorrect documentation is treated as a bug.

### **5.4 Architecture is Binding**
The code must basically look like the architecture diagram. If they diverge, one is wrong.

### **5.5 Traceability is Mandatory**
If it's not in `dev_changelog.md`, it didn't happen.

---

## 🧩 6. Conclusion

This methodology provides focus, order, and quality. It transforms development from a chaotic process into a structured, predictable flow.

**Owner**: AntiGravity
**Status**: Active Governance
