"""
AutoPlay Controller - QA Testing System.

Autonomous gameplay controller for automated testing.
Replaces HumanInputController when DEBUG_AUTOPLAY_MODE is True.
"""

import pygame
import math
import random
import sys
from src.core.input.input_provider import InputProvider
from src.settings.display import WIDTH, HEIGHT
from src.settings.ui import TOP_BAR_HEIGHT, FOOTER_HEIGHT
from src.settings.gameplay import PLAYER_SPEED
from src.settings.debug import (
    DEBUG_AUTOPLAY_MODE, DEBUG_AUTOPLAY_LOG, ALLOW_DEBUG,
    DEBUG_AUTOPLAY_MODE, DEBUG_AUTOPLAY_LOG, ALLOW_DEBUG,
    AUTOPLAY_SEQUENCE, AUTOPLAY_EXIT_ON_FINISH,
    AUTOPLAY_DODGE_CHANCE, AUTOPLAY_PICKUP_CHANCE,
    AUTOPLAY_JITTER_AMOUNT, AUTOPLAY_AIM_JITTER, AUTOPLAY_HIT_CHANCE,
    DEBUG_AUTOPLAY_SCREENS, AUTOPLAY_DASH_CHANCE, AUTOPLAY_PULSE_CHANCE,
    DEBUG_AUTOPLAY_DECISION_LOG
)
from src.utils.debug_log import log_debug

class AutoPlayController(InputProvider):
    """
    Controls autonomous player behavior for QA testing.
    Implements InputProvider interface to substitute Human Input.
    """
    
    # Test phases
    PHASE_MENU = "menu"
    PHASE_GAMEPLAY = "gameplay"
    PHASE_FINISHED = "finished"
    
    def __init__(self, game):
        self.game = game
        self.enabled = DEBUG_AUTOPLAY_MODE
        self.debug_log = DEBUG_AUTOPLAY_LOG 
        self.debug_screens = DEBUG_AUTOPLAY_SCREENS 
        
        # Output State (InputProvider implementation)
        self._move_vec = pygame.math.Vector2(0, 0)
        self._aim_pos = (0, 0) # Not really used if we strictly handle rotation, but good for compatibility
        self._should_fire = False
        self._menu_action = "NONE"
        self._should_dash = False
        self._should_pulse = False
        self._virtual_mouse_pos = pygame.math.Vector2(WIDTH // 2, HEIGHT // 2)

        # Timing
        self.start_time = 0
        self.phase_start_time = 0
        self.last_log_time = 0
        self.last_fire_time = 0
        
        # Phase tracking
        # Phase tracking
        self.step_index = 0
        self.sequence = AUTOPLAY_SEQUENCE.copy()
        
        # Determine initial phase from sequence
        if self.sequence:
            self.current_phase = self.sequence[0][0].lower() # "menu" or "gameplay"
        else:
            self.current_phase = self.PHASE_FINISHED

        
        # AI state
        self.last_decision_time = 0
        self.decision_interval = 150
        self.decision_interval = 150
        # self.mode_duration is now self.step_duration, set in _setup_step
        
        # Condition Tracking (QA Checklist)
        self.qa_checklist = {
            "hit_enemy": False,
            "miss_enemy": False,
            "player_hit": False,
            "powerup_ignored": False,
            "bullet_expired": False
        }
        
        # Internal AI vars
        self.movement_direction = pygame.math.Vector2(0, 0)
        self.should_dodge = False
        self.should_pickup = False
        
        if self.enabled:
            log_debug(True, "AUTOPLAY", "=== QA TEST RUN STARTED ===")
        if self.enabled:
            log_debug(True, "AUTOPLAY", "=== QA TEST RUN STARTED ===")
            log_debug(True, "AUTOPLAY", f"Total Steps: {len(self.sequence)}")
            self._setup_step()

    def _log_decision(self, msg: str):
        """Helper to log granular AI decisions if enabled."""
        if DEBUG_AUTOPLAY_DECISION_LOG:
             log_debug(True, "AUTOPLAY_DECISION", msg)
    
    # ==============================================================================
    # INPUT PROVIDER INTERFACE
    # ==============================================================================

    def process_events(self):
        """
        Process OS events to keep window responsive, but ignore input.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game.playing = False
                self.game.running = False
                sys.exit(0) # Ensure clean exit

    def get_movement_vector(self) -> pygame.math.Vector2:
        return self._move_vec

    def get_aim_position(self):
        return (int(self._virtual_mouse_pos.x), int(self._virtual_mouse_pos.y))
    
    def get_aim_data_is_mouse(self) -> bool:
        return True # We update _virtual_mouse_pos

    def should_fire(self) -> bool:
        return self._should_fire

    def should_dash(self) -> bool:
        # 1. Check Sequence Override
        if self.step_index < len(self.sequence):
            step_data = self.sequence[self.step_index]
            if step_data[0] == "ACTION" and len(step_data) >= 4:
                command = step_data[3]
                if command == "DASH" and not self.action_step_handled:
                    self.action_step_handled = True
                    return True

        if self._should_dash:
            self._should_dash = False # Consume
            return True
        return False

    def should_pulse(self) -> bool:
        # 1. Check Sequence Override
        if self.step_index < len(self.sequence):
            step_data = self.sequence[self.step_index]
            if step_data[0] == "ACTION" and len(step_data) >= 4:
                command = step_data[3]
                if command == "PULSE" and not self.action_step_handled:
                    self.action_step_handled = True
                    return True

        if self._should_pulse:
            self._should_pulse = False # Consume
            return True
        return False

    def is_pause_requested(self) -> bool:
        # Check if current step is ACTION: PAUSE
        if self.step_index < len(self.sequence):
            step_data = self.sequence[self.step_index]
            if step_data[0] == "ACTION" and len(step_data) >= 4:
                command = step_data[3]
                if command == "PAUSE":
                    # Only trigger once per step?
                    # Or check duration?
                    # Trigger immediately, then wait for step advance?
                    # If we return True, Game pauses and enters Menu phase.
                    # We need to distinguish "Request Filter" vs "Hold".
                    # Let's return True if we are in this step.
                    return True
        return False

    def get_menu_action(self, options=None, selected_index=0):
        """
        Determine menu action based on AI state.
        This is called by Menu loops.
        """
        if not self.enabled: return "NONE"
        
        # Rate Limiting
        now = pygame.time.get_ticks()
        if now - self.last_decision_time < 500: # 500ms between menu actions
            return "NONE"
        self.last_decision_time = now
        
        if self.current_phase == self.PHASE_GAMEPLAY:
            # Analyze options to guess which menu we are in
            
            # CASE 1: Main Menu (Items like "Resume", "New Game", "Quit")
            # We want "New Game".
            target_idx = -1
            if options and isinstance(options, list):
                for i, opt in enumerate(options):
                    # Check for "new" or "novo" in label
                    val = ""
                    if isinstance(opt, tuple): val = str(opt[1]).lower() # Action key
                    else: val = str(opt).lower() # Label string
                    
                    if "new" in val or "novo" in val:
                        target_idx = i
                        break
            
            # If we found "New Game", navigate to it
            if target_idx != -1:
                if selected_index < target_idx: return "DOWN"
                if selected_index > target_idx: return "UP"
                return "SELECT"

            # CASE 2: Difficulty Menu (Usually 4 items: Easy, Med, Hard, Prog)
            # We want game.next_difficulty (1-based ID converted to 0-based index)
            if options and len(options) == 4:
                # Assume Difficulty Menu
                next_diff = getattr(self.game, 'next_difficulty', 2) # Default Medium
                target_idx = next_diff - 1
                if target_idx < 0: target_idx = 0
                if target_idx >= len(options): target_idx = len(options) - 1
                
                if selected_index < target_idx: return "DOWN"
                if selected_index > target_idx: return "UP"
                return "SELECT"

            # Fallback: Just spam SELECT if we can't figure it out.
            return "SELECT"

        # Phase Check
        # If we are in FINISHED phase, we just want to proceed (SELECT)
        # But wait for duration?
        # Phase Check
        if self.current_phase == self.PHASE_FINISHED:
              if now - self.phase_start_time > 2000:
                  return "SELECT"
              return "NONE"
              
        # Explicit Menu Step
        if self.current_phase == self.PHASE_MENU:
             # Just navigate randomly or towards 'new'
             pass

        # Start Screen Logic
        if options:
            # Look for specific targets based on context
            target_ids = ["new", "resume"] # Keywords in option IDs
            best_opt_idx = 0
            
            # Simple heuristic: Prefer 'new' if we want clean start, 'resume' if verifying persistence
            # For this task: "passar pelo ecrã inicial", "escolher o modo Easy" (handled in difficulty)
            # Let's prefer 'new' for now?
            # Find index of 'new'
            # Nav Logic
            # 1. Check if Sequence provides specific target
            seq_target_id = None
            if self.step_index < len(self.sequence):
                step_data = self.sequence[self.step_index]
                if step_data[0] == "MENU" and len(step_data) >= 4:
                    seq_target_id = step_data[3]
            
            # 2. If explicit target, find it
            if seq_target_id:
                for i, opt in enumerate(options):
                    if isinstance(opt, tuple) and len(opt) >= 2:
                        opt_id = opt[1]
                    else:
                        opt_id = str(opt).lower()
                    if str(seq_target_id).lower() in str(opt_id).lower():
                        best_opt_idx = i
                        break
            else:
                # 3. Fallback Heuristic
                for i, opt in enumerate(options):
                    # Handle both tuple (label, id) and string
                    if isinstance(opt, tuple) and len(opt) >= 2:
                        opt_id = opt[1]
                    else:
                        opt_id = str(opt).lower()
                    
                    if "new" in str(opt_id).lower() or "novo" in str(opt_id).lower():
                        best_opt_idx = i
                        break
            
            # Nav Logic
            # Nav Logic
            if selected_index != best_opt_idx:
                return "DOWN"
            else:
                # Enforce Duration Check for Start Screen too
                now = pygame.time.get_ticks()
                elapsed = (now - self.phase_start_time) / 1000.0
                if elapsed > self.step_duration - 1.0:
                     return "SELECT"
                return "NONE"
        
        # Difficulty Selection Logic (Heuristic based on scenario)
        if options and len(options) == 4: # Easy, Medium, Hard, Progressive
             # Peek at next step to find target difficulty
             target_idx = 0
             if self.step_index + 1 < len(self.sequence):
                 next_step = self.sequence[self.step_index + 1]
                 if next_step[0] == "GAMEPLAY" and len(next_step) >= 4:
                     # Tuple: (Type, Dur, Desc, DiffID, Lvl)
                     d_id = next_step[3]
                     target_idx = d_id - 1
             
             if selected_index != target_idx:
                 return "DOWN" # Simple scroll
             
             # If correct, wait for duration check below
             # But first, wait for duration? 
             # ...
             pass

        # GENERIC MENU LOGIC
        # 1. Navigation (Random or Specific)
        # 2. Selection (Only at end of step)
        
        now = pygame.time.get_ticks()
        elapsed = (now - self.phase_start_time) / 1000.0
        
        # If we are nearing the end of the step duration, trigger SELECTION
        if elapsed > self.step_duration - 1.0:
            return "SELECT"
            
        # Otherwise, just scroll occasionally
        return self._menu_action # Updated by _update_menu_phase or Tick?
        # Actually _update_menu_phase updates self._menu_action? No.
        
        if now - self.last_decision_time > 1000:
             self.last_decision_time = now
             # Scroll randomly to simulate activity
             return "DOWN"
             
        return "NONE"

    def get_rotation_direction(self) -> float:
        return 0.0

    # ==============================================================================
    # AI LOGIC UPDATE
    # ==============================================================================

    def update(self, dt):
        """Main update loop called by Game."""
        if not self.enabled:
            return
        
        # Ensure we have start time
        now = pygame.time.get_ticks()
        if self.start_time == 0:
            self.start_time = now
            self.phase_start_time = now
            
        # Reset transient flags
        self._should_fire = False
        self._should_dash = False
        self._should_pulse = False

        # Phase Synchronization Check
        # If Game is 'playing' (in run loop) but we are in MENU phase,
        # it means we successfully exited the menu and started the game.
        # We must switch to GAMEPLAY phase.
        if self.game.playing and self.current_phase == self.PHASE_MENU:
             # Wait, Game.run() sets playing=True.
             # But Game.run() is also called when we are in a session.
             # How do we know we just left the menu?
             # Simple heuristic: If we issued "SELECT" recently in menu phase?
             # Or simply: If we are in MENU phase, but update is running?
             # Game.update() is ONLY called when Game.run() is active (Gameplay).
             # It is NOT called during Menus (which block in their own loops).
             # Therefore, if update() is called, we ARE in gameplay (or close to it).
             
             # EXCEPTION: Pause Menu? Pause calls Game.draw but NOT Game.update usually?
             # Let's check Game.run loop. It calls update().
             # Menus (Start/Pause) have their own blocking loops.
             # So if we are in this update() method, we are DEFINITELY in the main game loop.
             self._change_phase(self.PHASE_GAMEPLAY, now)

        if self.current_phase == self.PHASE_MENU:
            self._update_menu_phase(now)
        elif self.current_phase == "action": # New Action Phase
             self._update_action_phase(now)
        elif self.current_phase == self.PHASE_GAMEPLAY:
            self._update_gameplay_phase(now, dt)
        elif self.current_phase == self.PHASE_FINISHED:
            self._handle_finish()
        
        self._log_countdown(now)

    def _setup_step(self):
        if self.step_index >= len(self.sequence):
            self._force_end_session()
            return
            
        step_data = self.sequence[self.step_index]
        s_type, s_dur, s_desc = step_data[0], step_data[1], step_data[2]
        
        self.current_phase = s_type.lower()
        self.phase_start_time = pygame.time.get_ticks()
        self.step_duration = s_dur
        self.game_active_in_phase = False
        self.action_step_handled = False
        
        log_debug(True, "AUTOPLAY", f"STARTING STEP {self.step_index + 1}: {s_desc} ({s_dur}s)")
        
        if self.current_phase == self.PHASE_GAMEPLAY:
             # Args: (Difficulty, StartLevel)
             if len(step_data) >= 5:
                 d_id, lvl = step_data[3], step_data[4]
                 # Wait, we can't switch difficulty mid-game easily without restart.
                 # Usually the game loop handles restarts.
                 # If we are already in gameplay, we might need to trigger a restart?

        
    def _update_action_phase(self, now):
        """Logic for Action Steps."""
        
        # Check if we need to force state only once
        if self.step_index < len(self.sequence):
             step_data = self.sequence[self.step_index]
             if step_data[0] == "ACTION" and len(step_data) >= 4:
                 cmd = step_data[3]
                 if cmd == "WIN_GAME":
                     self.game.playing = False
                     self.game.victory = True
                     self._advance_step() # Skip wait? Or wait for duration?
                     return
                 elif cmd == "LOSE_GAME":
                     self.game.playing = False
                     self.game.victory = False
                     self._advance_step()
                     return
                 elif cmd == "DASH":
                     self._should_dash = True
                 elif cmd == "PULSE":
                     self._should_pulse = True
                     
        elapsed = (now - self.phase_start_time) / 1000.0
        if elapsed > self.step_duration:
             self._advance_step()
             return

    def _update_menu_phase(self, now):
        """Logic for Menu Navigation."""
        # Check Step Duration
        elapsed = (now - self.phase_start_time) / 1000.0
        if elapsed > self.step_duration:
             self._advance_step()
             return
        # This update runs when Game.update() runs.
        # BUT Game.update() DOES NOT RUN inside Menu Loops (wait_for_key).
        # This is the tricky part.
        # The Menu Manager MUST call input_provider.get_menu_action(), 
        # but that only returns 'UP/DOWN'.
        # Who advances the timer?
        # Ideally, get_menu_action() checks the time and advances state.
        pass # Logic moved to _decide_menu_action which is called by get_menu_action wrapper?
             # No, get_menu_action is called by the Menu Loop.
             # So we need to put time-checking logic there or in a tick method called by menu.
             
        # Because we can't easily change the Menu Loop to call 'update(dt)',
        # we will put the logic inside `get_menu_action` or `process_events`?
        # `process_events` is called by Menu Loops!
        # Game.run calls process_events. Menu loops usually call pygame.event.get() directly.
        # I need to change Menu Loops to call input.process_events().

    def handle_menu_tick(self):
        """
        Called by Menu Loops to allow AI to 'think' while in a menu.
        """
        now = pygame.time.get_ticks()
        
        # 1. Randomly Scroll for activity visual
        if now - self.last_decision_time > 1000:
            self.last_decision_time = now
            self._menu_action = "DOWN"
            
        # Note: Actual transitions are handled by get_menu_action("SELECT") 
        # based on Step Duration.

    def _update_gameplay_phase(self, now, dt):
        player = self.game.player
        if not player: return


        if self.game.playing:
            self.game_active_in_phase = True

        # Check Duration
        elapsed = (now - self.phase_start_time) / 1000.0
        
        if elapsed >= self.step_duration:
            self._advance_step()
            return
            
        # Check if Game Ended Prematurely (e.g. Died)
        if not self.game.playing:
             # Only handle if we WERE playing (Death)
             # And confirmed death via health or victory flag
             if self.game_active_in_phase and self.game.player.health <= 0:
                 # We are in GAMEPLAY phase, but engine died.
                 # We should probably exit the Game Over screen to proceed?
                 # Game Over screen waits for SELECT.
                 if self._menu_action != "SELECT": # Only log once
                     log_debug(True, "AUTOPLAY", "Game Ended Early (Death). Recovering...")
                 self._menu_action = "SELECT" # Force exit of Game Over
                 return
             elif self.game_active_in_phase and not self.game.victory:
                 # Playing stopped but not dead? Could be Quit or error.
                 # If we just switched phase, game_active_in_phase might be True from previous frame?
                 # No, setup resets it.
                 # Just ignore if health > 0?
                 pass
             else:
                 # We are waiting for game to start (Menu/Setup transition)
                 # Do nothing
                 return

        # AI Decisions
        if now - self.last_decision_time > self.decision_interval:
            self.last_decision_time = now
            self._make_decisions()
            
        # Apply Movement (Vector)
        # _make_decisions sets self.movement_direction
        
        # Jitter
        jitter = pygame.math.Vector2(
            random.uniform(-AUTOPLAY_JITTER_AMOUNT, AUTOPLAY_JITTER_AMOUNT),
            random.uniform(-AUTOPLAY_JITTER_AMOUNT, AUTOPLAY_JITTER_AMOUNT)
        )
        
        final_dir = self.movement_direction + jitter
        if final_dir.length() > 0:
            final_dir = final_dir.normalize()
        
        self._move_vec = final_dir
        
        # Aiming
        self._auto_aim_and_fire(player)

    def _auto_aim_and_fire(self, player):
        """Updates _virtual_mouse_pos and _should_fire."""
        # Reuse logic from original, but update output vars
        if not self.game.zombies:
            return

        offset = self.game.camera.get_offset()
        viewport_rect = pygame.Rect(
            -offset.x, 
            -offset.y + TOP_BAR_HEIGHT, 
            WIDTH, 
            HEIGHT - TOP_BAR_HEIGHT - FOOTER_HEIGHT
        )
        
        player_pos = player.pos
        target = None
        min_dist_sq = float('inf')
        
        for z in self.game.zombies:
            if not viewport_rect.colliderect(z.rect): continue
            d_sq = (z.pos.x - player_pos.x)**2 + (z.pos.y - player_pos.y)**2
            if d_sq < min_dist_sq:
                min_dist_sq = d_sq
                target = z
                
        if target:
            # Aim Logic
            aim_point = pygame.math.Vector2(target.rect.center)
            
            # Intent
            hit_roll = random.random()
            intent_hit = hit_roll < AUTOPLAY_HIT_CHANCE

            if intent_hit:
                self._log_decision(f"Targeting Zombie #{id(target) % 1000} | Distance: {int(min_dist_sq**0.5)} | Intent: HIT (Roll {hit_roll:.2f} < {AUTOPLAY_HIT_CHANCE})")
                jitter = random.uniform(-AUTOPLAY_AIM_JITTER, AUTOPLAY_AIM_JITTER)
                aim_point.x += jitter
                aim_point.y += jitter
            else:
                # Miss
                self._log_decision(f"Targeting Zombie #{id(target) % 1000} | Intent: MISS (Roll {hit_roll:.2f} >= {AUTOPLAY_HIT_CHANCE})")
                aim_point.x += random.choice([-50, 50])
                aim_point.y += random.choice([-50, 50])
            
            # Map World -> Screen for "Mouse" position
            # Mouse = World + Offset
            screen_pos = aim_point + offset
            self._virtual_mouse_pos = screen_pos
            
            # Fire
            now = pygame.time.get_ticks()
            if now - self.last_fire_time > 200 + random.randint(0, 300):
                self._should_fire = True # Pulse trigger
                self.last_fire_time = now
            else:
                self._should_fire = False
        else:
             self._should_fire = False
             # If no enemy, look at where we are moving
             if self.movement_direction.length() > 0:
                  target_look = player.pos + self.movement_direction * 200
                  offset = self.game.camera.get_offset()
                  self._virtual_mouse_pos = target_look + offset

    def _make_decisions(self):
        player = self.game.player
        
        # Dodge Logic
        self.should_dodge = random.random() < AUTOPLAY_DODGE_CHANCE
        if random.random() < AUTOPLAY_DODGE_CHANCE:
             dodge_vec = self._calc_dodge_vector(player)
             if dodge_vec.length() > 0:
                 self._log_decision(f"Dodge Triggered! Vector: ({dodge_vec.x:.1f}, {dodge_vec.y:.1f})")
                 self.movement_direction = dodge_vec
                 return

        # Q (Dash) Logic - Check if surrounded
        nearby_enemies = 0
        collision_risk = False
        if self.game.zombies:
             for z in self.game.zombies:
                 d = self._distance_to(player.pos, z.rect.center)
                 if d < 150: nearby_enemies += 1
                 if d < 60: collision_risk = True
        
        if nearby_enemies >= 2 or collision_risk:
             if random.random() < AUTOPLAY_DASH_CHANCE: 
                 self._should_dash = True
                 self._log_decision("Dash Triggered (Enemy Proximity)")
                 log_debug(True, "AUTOPLAY", "DECISION: Dash triggered (Danger)")
        
        # Also Dash if Health low to escape
        if player.health < 40 and nearby_enemies > 0:
             if random.random() < 0.1:
                 self._should_dash = True
                 log_debug(True, "AUTOPLAY", "DECISION: Dash triggered (Low HP)")
                 
        # E (Pulse) Logic
        # E (Pulse) Logic
        # Increase threshold to make it meaningful (clustered enemies)
        # Pulse Radius is 200. Check enemies in that range.
        enemies_in_pulse = 0
        for z in self.game.zombies:
             if self._distance_to(player.pos, z.rect.center) < 200:
                 enemies_in_pulse += 1
                 
        if enemies_in_pulse >= 4:
             if random.random() < AUTOPLAY_PULSE_CHANCE: 
                 self._should_pulse = True
                 self._log_decision(f"Pulse Triggered (Enemies Nearby: {enemies_in_pulse})")
                 log_debug(True, "AUTOPLAY", f"DECISION: Pulse triggered! (Enemies: {enemies_in_pulse})")

        # 1. Critical Health Priority
        # If HP < 30%, ignore pickup chance and FORCE Medkit search
        LOW_HP_THRESHOLD = 30
        if player.health < LOW_HP_THRESHOLD:
             powerup = self._find_nearest_powerup(type_filter="Medkit")
             if powerup:
                 log_debug(True, "AUTOPLAY", "DECISION: Low HP! Hunting Medkit.")
                 target_dir = pygame.math.Vector2(powerup.rect.center) - player.pos
                 if target_dir.length() > 0:
                     self.movement_direction = target_dir.normalize()
                 return

        # Pickup Logic (Normal)
        self.should_pickup = random.random() < AUTOPLAY_PICKUP_CHANCE
        if self.should_pickup:
            powerup = self._find_nearest_powerup()
            if powerup and self._distance_to(player.pos, powerup.rect.center) < 400:
                target_dir = pygame.math.Vector2(powerup.rect.center) - player.pos
                if target_dir.length() > 0:
                    self.movement_direction = target_dir.normalize()
                return
        
        # Chase Enemy (Prioritize Hives/Bosses)
        # We need a smarter finder
        enemy = self._find_best_target()
        if enemy:
            target_dir = pygame.math.Vector2(enemy.rect.center) - player.pos
            dist = target_dir.length()
            if dist > 250:
                 self.movement_direction = target_dir.normalize()
            elif dist < 150:
                 self.movement_direction = -target_dir.normalize()
            else:
                 self.movement_direction = pygame.math.Vector2(target_dir.y, -target_dir.x).normalize() # Strafe
        else:
            # Wander
             self.movement_direction = pygame.math.Vector2(random.uniform(-1,1), random.uniform(-1,1)).normalize()

    # Helpers reusing code
    def _calc_dodge_vector(self, player):
        # ... (Same as original)
        dodge = pygame.math.Vector2(0, 0)
        if not self.game.spits: return dodge
        player_pos = player.pos
        limit_sq = 80 * 80
        for spit in self.game.spits:
             spit_pos = pygame.math.Vector2(spit.rect.center)
             if player_pos.distance_squared_to(spit_pos) < limit_sq:
                 diff = player_pos - spit_pos
                 if diff.length() > 0:
                     dodge += diff.normalize()
        return dodge

    def _find_nearest_powerup(self, type_filter=None):
        if not self.game.powerups: return None
        candidates = self.game.powerups
        if type_filter:
            candidates = [p for p in self.game.powerups if type_filter in str(type(p))]
            if not candidates: return None
            
        return min(candidates, key=lambda p: self._distance_to(self.game.player.pos, p.rect.center))

    def _find_best_target(self):
        if not self.game.zombies: return None
        
        # Scoring: 
        # - Distance: Lower is better
        # - Type: Boss/Hive = Bonus
        
        best_score = -float('inf')
        best_target = None
        player_pos = self.game.player.pos
        
        for z in self.game.zombies:
            dist = self._distance_to(player_pos, z.rect.center)
            score = -dist # Closer is better (less negative)
            
            # Bonus for High Value Targets
            # Check class name or attributes
            z_type = str(type(z)).lower()
            if 'hive' in z_type:
                score += 1000
            elif 'goliath' in z_type or 'boss' in z_type:
                score += 500
                
            if score > best_score:
                best_score = score
                best_target = z
                
        return best_target
        
    def _find_nearest_enemy(self):
        if not self.game.zombies: return None
        return min(self.game.zombies, key=lambda z: self._distance_to(self.game.player.pos, z.rect.center))

    def _distance_to(self, p1, p2):
        return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)
        
    def _force_end_session(self):
        log_debug(True, "AUTOPLAY", "Forcing End Session")
        self.game.playing = False
        self.game.victory = random.choice([True, False])
        self._change_phase(self.PHASE_FINISHED, pygame.time.get_ticks())
        
    def _advance_step(self, kill_game_loop=True):
        self.step_index += 1
        if self.step_index < len(self.sequence):
             step_data = self.sequence[self.step_index]
             next_phase = step_data[0].lower()
             
             if next_phase == self.PHASE_GAMEPLAY and len(step_data) >= 5:
                 d_id = step_data[3]
                 lvl = step_data[4]
                 
                 # PROACTIVE SETUP: Set phase to GAMEPLAY before blocking new_game loop
                 self.step_index = self.step_index # Already incremented
                 self.current_phase = self.PHASE_GAMEPLAY
                 
                 # We must call _setup_step logic manually or split it?
                 # _setup_step sets duration and logs.
                 self._setup_step()
                 
                 # Now start the blocking game loop
                 # Use Queued Parameters to avoid Recursion
                 self.game.next_difficulty = d_id
                 self.game.next_start_level = lvl
                 
                 # If we are in a game loop, stop it.
                 # If we are in a game loop, stop it.
                 if self.game.playing and kill_game_loop:
                     self.game.playing = False 
                 else:
                     # If we are in a Menu Loop (e.g. Game Over), we need to exit it.
                     # Sending SELECT usually does that.
                     # But we are here because of _advance_step usually called from update.
                     # If called from update(), we are in the loop.
                     pass
                 
                 # When new_game returns (game over), we are done with this step?
                 # No, advanced_step might have been called INSIDE the loop.
                 # So we return.
                 return
             else:
                 self._setup_step()
        else:
             self._force_end_session()

    def _change_phase(self, new_phase, now):
        # Override phase change from synchronization logic
        # If we detect game start, ensure we align with sequence?
        # If sequence says MENU but game started, force push to next Gameplay step?
        if new_phase == self.PHASE_GAMEPLAY and self.current_phase == self.PHASE_MENU:
             # We assume we just finished the menu step.
             # Check if current step IS menu
             if self.sequence[self.step_index][0] == "MENU":
                 self._advance_step(kill_game_loop=False)
             else:
                 self.current_phase = new_phase
                 self.phase_start_time = now
        else:
             self.current_phase = new_phase
             self.phase_start_time = now
             
    def _handle_finish(self):
        log_debug(True, "AUTOPLAY", "Testing Complete.")
        if AUTOPLAY_EXIT_ON_FINISH:
            pygame.quit()
            sys.exit(0)

    def _log_countdown(self, now):
        if now - self.last_log_time > 10000:
            self.last_log_time = now
            log_debug(True, "AUTOPLAY", f"Phase: {self.current_phase}")
            
    def get_demo_context(self):
        # Format: "DEMO: [Step Description] - [TimeRemaining]s"
        if self.step_index < len(self.sequence):
            desc = self.sequence[self.step_index][2]
        else:
            desc = "Finished"
            
        now = pygame.time.get_ticks()
        elapsed = (now - self.phase_start_time) / 1000.0
        remaining = max(0, int(self.step_duration - elapsed))
        
        return f"DEMO: {desc} - {remaining}s" + (" (FAILED)" if (self.current_phase == self.PHASE_GAMEPLAY and not self.game.playing) else "")

