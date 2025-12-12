# Data Schema

The game persists state using a JSON file (`save_data.json`). The **DataManager** (`src/model/data/data_manager.py`) ensures schema validity and handles migration.

## JSON Structure (v2)

```json
{
    "meta": {
        "version": 2,              // Schema version for migration logic
        "created_at": 1712345678,  // Unix timestamp of file creation
        "timestamp": 1712354321    // Unix timestamp of last save
    },
    "stats": {
        "total_kills": 150,        // Global kill count
        "total_deaths": 5,         // Global death count
        "playtime_seconds": 3600.5,// Total time played
        "runs_started": 10,        // Number of games launched
        "max_wave": 15             // Highest wave reached
    },
    "progression": {
        "level": 5,                // Global player level (Meta-progression)
        "xp": 2500,                // Global XP
        "unlocks": ["dash_mk2"]    // List of unlocked IDs (Future use)
    },
    "preferences": {
        "vol_music": 0.8,          // Music Volume (0.0 to 1.0)
        "vol_sfx": 0.5,            // SFX Volume (0.0 to 1.0)
        "fullscreen": false,       // Window mode preference
        "last_difficulty": 2       // Last selected difficulty ID
    },
    "highscores": {
        "easy": 1000,
        "medium": 500,
        "hard": 0,
        "hard": 0,
        "progressive": 250
    },
    "active_session": {            // Null if no session active
        "version": 1,
        "level": 3,
        "score": 450,
        "difficulty": 2,
        "spawn_rate": 1500,
        "rng_state": [3, [234, 12, ...], None], // Random seed state
        "player": {
            "x": 400.0,
            "y": 300.0,
            "hp": 90,
            "vel_x": 0.0,
            "vel_y": 0.0,
            "shield_data": [false, 0],
            "rapid_data": [true, 2500],
            "cooldowns": {"dash": 1234, "pulse": 0}
        },
        "zombies": [
            {"type": "standard", "x": 100, "y": 100, "hp": 50},
            {"type": "tank", "x": 500, "y": 200, "hp": 200}
        ],
        "powerups": [
            {"type": "medkit", "x": 300, "y": 300}
        ]
    }
}
```

## Migration Policies
*   **Legacy (v1)**: If `meta` key is missing, `DataManager` treats it as v1 (flat structure) and migrates Highscore/Settings to the new nested format automatically.
*   **Corrupt Data**: If JSON parse fails, the file is renamed to `.corrupt` and a fresh default file is generated.
