
import os

ROOT = os.path.dirname(os.path.dirname(__file__)) # tools/.. -> root
SRC = os.path.join(ROOT, "src")

REPLACEMENTS = [
    ("src.action.loop.game_controller", "src.core.game_controller"),
    ("src.action.loop.game_logic", "src.core.game_logic"),
    ("src.action.loop.game_logic", "src.core.game_logic"),
    # ("src.model.settings.settings", "src.core.settings"), # DEPRECATED: Split into src.settings.*
    ("src.model.settings.localization", "src.core.localization"),
    ("src.view.render.camera", "src.core.camera"),
    ("src.view.render.render_system", "src.core.render.render_system"), # Wait, did I put it in src/core or src/core/render?
    # Cleanup script: safe_move(os.path.join(render_dir, f), os.path.join(SRC, "core", "render", f))
    # So it is in src/core/render/render_system.py
    ("src.view.render.render_context", "src.core.render.render_context"),
    
    # Systems -> Managers
    ("src.action.systems.input_manager", "src.managers.input_manager"),
    ("src.action.systems.collision_manager", "src.managers.collision_manager"),
    ("src.action.systems.spawn_manager", "src.managers.spawn_manager"),
    ("src.action.systems.level_manager", "src.managers.level_manager"),
    ("src.action.systems.log_manager", "src.managers.log_manager"),
    ("src.action.systems.debug_manager", "src.managers.debug_manager"),
    ("src.action.systems.particles", "src.managers.particles"),
    ("src.action.systems.sound_manager", "src.managers.sound_manager"),
    
    # Data
    ("src.model.data.data_manager", "src.managers.data.data_manager"),
    ("src.model.data.game_serializer", "src.managers.data.game_serializer"),
    
    # Entities
    ("src.model.entities", "src.entities"),
    
    # UI
    ("src.view.ui.ui", "src.ui.ui"),
    ("src.view.ui.menus", "src.ui.menus"),
    ("src.view.ui.hud", "src.ui.hud"),
    
    # Catch-all specifics if needed
    ("src.action.loop", "src.core"),
    ("src.model.settings", "src.core"),
]

# Adjust for RenderSystem location confirmation
# If I moved src/view/render/* to src/core/render/, then src.view.render.render_system -> src.core.render.render_system is correct.

def run():
    print("Fixing imports...")
    count = 0
    for root, dirs, files in os.walk(SRC):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root, file)
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                new_content = content
                for old, new in REPLACEMENTS:
                    new_content = new_content.replace(old, new)
                
                if new_content != content:
                    print(f"Patching {path}")
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(new_content)
                    count += 1
    
    # Also patch main.py in ROOT
    main_py = os.path.join(ROOT, "main.py")
    if os.path.exists(main_py):
        with open(main_py, "r", encoding="utf-8") as f:
            content = f.read()
        new_content = content
        for old, new in REPLACEMENTS:
            new_content = new_content.replace(old, new)
        if new_content != content:
             print(f"Patching {main_py}")
             with open(main_py, "w", encoding="utf-8") as f:
                f.write(new_content)
             count += 1
             
    print(f"Fixed imports in {count} files.")

if __name__ == "__main__":
    run()
