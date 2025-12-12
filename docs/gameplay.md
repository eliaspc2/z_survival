# Gameplay Manual & Rules Specification

## 1. Objective
Survive as long as possible against endless waves of zombies.
*   **Classic Mode**: Complete Level 10 (Defeat the Hive).
*   **Progressive Mode**: Endless survival.

## 2. Controls
*   **WASD / Arrows**: Move
*   **Space / Left Click**: Shoot
*   **Q / Shift**: Dash
*   **E**: Pulse (AoE)
*   **P / ESC**: Pause

## 3. Scoring Formulas
*   **Standard Kill**: +10 pts
*   **Fast Kill**: +15 pts
*   **Tank Kill**: +30 pts
*   **Ranged Kill**: +20 pts
*   **Boss Kill**: +500 (Goliath) / +2000 (Hive)
*   **Hit/Miss Penalty**: -1 Point for every bullet that expires without hitting a target (unless Rapid Fire is active).

## 4. Scaling Logic
Difficulty increases with Level/Time:
*   **Spawn Rate**: `Rate = Max(200, BaseRate - (Level * 100))` (Sample Formula)
*   **Enemy Speed**: `Speed = BaseSpeed * (1.0 + (Level * 0.1))`
*   **Stats**: In Progressive mode, HP and Damage imply a multiplier of `1.0 + (DiffFactor * Level)`.

## 5. Combat Mechanics
*   **Damage**: `TargetHP -= IncomingDamage`.
*   **Invulnerability**: Upon taking damage, Player initiates `PLAYER_INVULNERABILITY` (1000ms window).
*   **Knockback**: `Velocity += ImpactVector.normalize() * KnockbackForce`. Friction decays this.
*   **Fusion**:
    *   Trigger: Two `FusibleEnemy` sprites overlap + Cooldown ready.
    *   Result: `Scale += 0.2`, `Health` summed, `Damage *= 1.5`. Consumed entity is removed.

## 6. Persistence
*   **Save**: Manual via Pause Menu.
*   **Load**: "Resume Game" via Main Menu.
*   **Scope**: Saves Player state (HP, Position, Buffs), Level progress, Score, and active Entities.
