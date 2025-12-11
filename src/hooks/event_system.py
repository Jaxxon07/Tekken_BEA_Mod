"""
Game Event Hook System
Monitors Tekken gameplay events and triggers emotion updates
"""

import logging
import time
from typing import Callable, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class GameEvent(Enum):
    """Types of game events we can detect"""
    MATCH_START = "match_start"
    MATCH_END = "match_end"
    ROUND_START = "round_start"
    ROUND_END = "round_end"
    DAMAGE_TAKEN = "damage_taken"
    DAMAGE_DEALT = "damage_dealt"
    COMBO_START = "combo_start"
    COMBO_END = "combo_end"
    BLOCK_SUCCESS = "block_success"
    COUNTER_HIT = "counter_hit"
    RAGE_ACTIVATED = "rage_activated"
    HEAT_ACTIVATED = "heat_activated"  # Tekken 8
    THROW_SUCCESS = "throw_success"
    LOW_HEALTH = "low_health"


@dataclass
class EventData:
    """Data associated with a game event"""
    event_type: GameEvent
    timestamp: float
    player: int  # 1 or 2
    value: float = 0.0  # Damage, combo count, etc.
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class EventHookSystem:
    """
    Monitors game state and triggers callbacks on events
    """
    
    def __init__(self, memory_scanner):
        self.scanner = memory_scanner
        self.callbacks: Dict[GameEvent, List[Callable]] = {
            event: [] for event in GameEvent
        }
        self.running = False
        
        # Previous state tracking
        self.prev_health = {1: 100.0, 2: 100.0}
        self.prev_rage = {1: False, 2: False}
        self.prev_heat = {1: False, 2: False}
        self.combo_active = {1: False, 2: False}
        self.combo_count = {1: 0, 2: 0}
        self.in_match = False
    
    def register_callback(self, event: GameEvent, callback: Callable):
        """
        Register a callback function for an event
        
        Args:
            event: GameEvent to listen for
            callback: Function to call when event occurs
        """
        self.callbacks[event].append(callback)
        logger.info(f"Registered callback for {event.value}")
    
    def trigger_event(self, event_data: EventData):
        """
        Trigger all callbacks for an event
        
        Args:
            event_data: EventData object
        """
        callbacks = self.callbacks.get(event_data.event_type, [])
        for callback in callbacks:
            try:
                callback(event_data)
            except Exception as e:
                logger.error(f"Callback error for {event_data.event_type}: {e}")
    
    def start_monitoring(self, update_rate: float = 0.016):
        """
        Start monitoring game events
        
        Args:
            update_rate: Seconds between updates (default: 60fps)
        """
        self.running = True
        logger.info("🎮 Started event monitoring")
        
        while self.running:
            try:
                self._check_events()
                time.sleep(update_rate)
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(f"Event monitoring error: {e}")
    
    def stop_monitoring(self):
        """Stop monitoring events"""
        self.running = False
        logger.info("Stopped event monitoring")
    
    def _check_events(self):
        """Check for game events (called every frame)"""
        # Match state check
        in_match = self.scanner.is_in_match()
        if in_match and not self.in_match:
            self._on_match_start()
        elif not in_match and self.in_match:
            self._on_match_end()
        self.in_match = in_match
        
        if not in_match:
            return
        
        # Check health changes for both players
        for player in [1, 2]:
            self._check_health_events(player)
            self._check_rage_events(player)
            self._check_heat_events(player)
    
    def _on_match_start(self):
        """Match started"""
        self.trigger_event(EventData(
            event_type=GameEvent.MATCH_START,
            timestamp=time.time(),
            player=0
        ))
        
        # Reset state
        self.prev_health = {1: 100.0, 2: 100.0}
        self.combo_active = {1: False, 2: False}
        self.combo_count = {1: 0, 2: 0}
    
    def _on_match_end(self):
        """Match ended"""
        self.trigger_event(EventData(
            event_type=GameEvent.MATCH_END,
            timestamp=time.time(),
            player=0
        ))
    
    def _check_health_events(self, player: int):
        """Check for damage/health events"""
        # Placeholder - would read actual health from memory
        current_health = 100.0  # self.scanner.read_health(player)
        prev_health = self.prev_health[player]
        
        if current_health < prev_health:
            damage = prev_health - current_health
            self.trigger_event(EventData(
                event_type=GameEvent.DAMAGE_TAKEN,
                timestamp=time.time(),
                player=player,
                value=damage
            ))
            
            # Check for combo
            if not self.combo_active[player]:
                self.combo_active[player] = True
                self.combo_count[player] = 1
                self.trigger_event(EventData(
                    event_type=GameEvent.COMBO_START,
                    timestamp=time.time(),
                    player=player
                ))
            else:
                self.combo_count[player] += 1
        
        elif self.combo_active[player]:
            # Combo ended
            self.trigger_event(EventData(
                event_type=GameEvent.COMBO_END,
                timestamp=time.time(),
                player=player,
                value=self.combo_count[player]
            ))
            self.combo_active[player] = False
            self.combo_count[player] = 0
        
        self.prev_health[player] = current_health
    
    def _check_rage_events(self, player: int):
        """Check for Rage activation (Tekken 7)"""
        # Placeholder
        has_rage = False  # self.scanner.read_rage(player)
        
        if has_rage and not self.prev_rage[player]:
            self.trigger_event(EventData(
                event_type=GameEvent.RAGE_ACTIVATED,
                timestamp=time.time(),
                player=player
            ))
        
        self.prev_rage[player] = has_rage
    
    def _check_heat_events(self, player: int):
        """Check for Heat activation (Tekken 8)"""
        # Placeholder
        has_heat = False  # self.scanner.read_heat(player)
        
        if has_heat and not self.prev_heat[player]:
            self.trigger_event(EventData(
                event_type=GameEvent.HEAT_ACTIVATED,
                timestamp=time.time(),
                player=player
            ))
        
        self.prev_heat[player] = has_heat
