# Entity Manual

This document details all game entities, their stats, behaviors, and interactions.

## 1. Player Entity
**Class**: `src.entities.player.player.Player`

### Core Stats
| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `health` | int | 100 | Current HP. |
| `speed` | int | 300 | Movement speed (px/s). |
| `pos` | Vector2 | Center | Exact floating point position. |

### Abilities
*   **Shoot (Primary)**: Spawns `PlayerBullet`. Cooldown: `250ms` (Base).
*   **Dash (Q)**: Teleports **300px** to a "Safe Spot" (away from enemies). Scans for open space. Cooldown: `3000ms`.
*   **Pulse (E)**: AoE Damage (`20`) + Knockback (`100px`) in `200px` radius. Cooldown: `10000ms`.

---

## 2. Zombies
**Base Class**: `src.entities.base.enemy.Enemy`

### Variants & Colors
| Variant | Color | HP | Speed | Dmg | Behavior |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Standard** | **Red** 🔴 | 30 | 200 | 10 | Chases Player, Fuses. |
| **Fast** | **Purple** 🟣 | 15 | 320 | 5 | Rusher, chases low HP. |
| **Tank** | **Brown** 🟤 | 100 | 120 | 20 | Tanky, throws Rocks. |
| **Ranged** | **Cyan** 🔵 | 40 | 180 | 8 | Shoots Acid Orbs. |

### Fusion Mechanic
*   **Logic**: If two `FusibleEnemy` collide and cooldown ready -> Merge.
*   **Effect**: Sum Biomass, Scale up (+0.2), Heal.

---

## 3. Bosses
**Base Class**: `src.entities.base.boss.Boss`

| Boss | Color | Level | HP | Abilities |
| :--- | :--- | :--- | :--- | :--- |
| **Goliath** | **Dark Red** 👹 | 5 | 500 | **Charge** (Dash), **Quake** (AoE). Glows heavily. |
| **The Hive** | **Dark Yellow** 🐝 | 10 | 1500 | **Swarm Spawn** (Bees). Keeps distance. Massive glow. |

*   **Bee Minion**: **Yellow** 🟡. HP: 10. Low threat swarm.

---

## 4. Projectiles
**Base Class**: `src.model.entities.base.projectile.Projectile`

| Projectile | Color | Owner | Logic |
| :--- | :--- | :--- | :--- |
| **Bullet** | **Cyan/Yellow** | Player | Linear, expires on hit. |
| **Acid Orb** | **Green** | Ranged | Sine Wave pattern. |
| **Rock** | **Brown** | Tank | Linear, large hit box. |
| **Blood Shot** | **Red** | Standard | Linear (if enabled). |

---

## 5. Powerups
**Base Class**: `src.model.entities.base.powerup.PowerUp`

*   **Spawn**: 10% chance on enemy death. Lifetime: 10s.
*   **Medkit** (Red Cross): Restores 30 HP.
*   **Ammo Crate** (Ammo Box): Grants **Rapid Fire** (4x speed) for 5s.
*   **Shield** (Blue Orb): Grants **Invulnerability** for 5s. Kills on contact.
