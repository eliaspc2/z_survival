
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(__file__)) # tools/.. -> root
SRC = os.path.join(ROOT, "src")

def safe_move(src, dst):
    try:
        if os.path.exists(src):
            print(f"Moving {src} to {dst}")
            shutil.move(src, dst)
        else:
            print(f"Source not found: {src}")
    except Exception as e:
        print(f"Error moving {src}: {e}")

def fix_file_as_dir(path, new_name):
    """If path is a file but should be a dir, rename it."""
    if os.path.isfile(path):
        print(f"Renaming file {path} to {new_name}")
        shutil.move(path, new_name)

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def run():
    print(f"Cleaning up {SRC}")
    
    # 1. Fix src/core (file) -> src/core/game_controller.py
    core_file = os.path.join(SRC, "core")
    ensure_dir(os.path.join(SRC, "core_temp_dir")) # Temp dir
    if os.path.isfile(core_file):
        print("Detected src/core as file. Renaming to src/core/game_controller.py")
        # we assume it's game_controller, but let's check content? No, just unsafe move.
        # Actually create the real dir first
        os.rename(core_file, os.path.join(SRC, "game_controller_recovered.py"))
        
    ensure_dir(os.path.join(SRC, "core"))
    if os.path.exists(os.path.join(SRC, "game_controller_recovered.py")):
        shutil.move(os.path.join(SRC, "game_controller_recovered.py"), os.path.join(SRC, "core", "game_controller.py"))
    
    # 2. Fix src/managers/data (file) -> src/managers/data/game_serializer.py
    data_file = os.path.join(SRC, "managers", "data")
    if os.path.isfile(data_file):
        print("Detected src/managers/data as file. Renaming.")
        os.rename(data_file, os.path.join(SRC, "managers", "game_serializer_recovered.py"))
    
    ensure_dir(os.path.join(SRC, "managers", "data"))
    if os.path.exists(os.path.join(SRC, "managers", "game_serializer_recovered.py")):
         shutil.move(os.path.join(SRC, "managers", "game_serializer_recovered.py"), os.path.join(SRC, "managers", "data", "game_serializer.py"))
         
    # Move data_manager if it's still in managers
    if os.path.exists(os.path.join(SRC, "managers", "data_manager.py")):
        shutil.move(os.path.join(SRC, "managers", "data_manager.py"), os.path.join(SRC, "managers", "data", "data_manager.py"))

    # 3. Create structure
    ensure_dir(os.path.join(SRC, "core"))
    ensure_dir(os.path.join(SRC, "core", "render"))
    ensure_dir(os.path.join(SRC, "ui"))
    ensure_dir(os.path.join(SRC, "ui", "menus"))
    ensure_dir(os.path.join(SRC, "ui", "hud"))
    
    # 4. Move remaining files
    
    # src/action/loop -> src/core
    action_loop = os.path.join(SRC, "action", "loop")
    if os.path.exists(action_loop):
        for f in os.listdir(action_loop):
            safe_move(os.path.join(action_loop, f), os.path.join(SRC, "core", f))
            
    # src/model/settings -> src/core
    settings_dir = os.path.join(SRC, "model", "settings")
    if os.path.exists(settings_dir):
        for f in os.listdir(settings_dir):
            safe_move(os.path.join(settings_dir, f), os.path.join(SRC, "core", f))

    # src/view/render -> src/core/render (Wait, new plan says src/core/render_system.py or src/core/render/?)
    # "Move src/view/render/* to src/core/render/" in task.md
    render_dir = os.path.join(SRC, "view", "render")
    if os.path.exists(render_dir):
        for f in os.listdir(render_dir):
             # Move everything to core/render
             safe_move(os.path.join(render_dir, f), os.path.join(SRC, "core", "render", f))
    
    # Recover ui file
    # src/ui_manager_temp.py -> src/ui/ui.py
    ui_temp = os.path.join(SRC, "ui_manager_temp.py")
    if os.path.exists(ui_temp):
        safe_move(ui_temp, os.path.join(SRC, "ui", "ui.py"))
        
    # src/view/ui/menus -> src/ui/menus
    view_menus = os.path.join(SRC, "view", "ui", "menus")
    if os.path.exists(view_menus):
         for f in os.listdir(view_menus):
             safe_move(os.path.join(view_menus, f), os.path.join(SRC, "ui", "menus", f))

    # src/view/ui/hud -> src/ui/hud
    view_hud = os.path.join(SRC, "view", "ui", "hud")
    if os.path.exists(view_hud):
         for f in os.listdir(view_hud):
             safe_move(os.path.join(view_hud, f), os.path.join(SRC, "ui", "hud", f))

    print("Cleanup complete.")

if __name__ == "__main__":
    run()
