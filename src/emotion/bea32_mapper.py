"""
BEA-32 Emotion State Mapper
Maps Tekken gameplay events to BEA-32 emotional states (32 BEUs)
"""

import logging
from typing import Dict, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class Hemisphere(Enum):
    """BEA-32 Hemispheres"""
    WATER = "Water"  # BEU 0-7: Calm, defensive
    SOLAR = "Solar"  # BEU 8-15: Warm, balanced
    AIR = "Air"      # BEU 16-23: Agile, curious
    FIRE = "Fire"    # BEU 24-31: Aggressive, intense


@dataclass
class EmotionState:
    """Current emotional state of a fighter"""
    beu: int  # 0-31
    hemisphere: Hemisphere
    e_degree: float  # 0-100 emotional temperature
    name: str
    personality: str
    confidence: float = 50.0
    aggression: float = 50.0
    fear: float = 0.0


class BEA32EmotionMapper:
    """
    Maps fight events to BEA-32 emotional states
    """
    
    # BEU State Definitions (32 total)
    BEU_STATES = {
        # Water Hemisphere (0-7): Defensive, calm
        0: {"name": "Serenity", "personality": "calm, defensive, patient"},
        1: {"name": "Caution", "personality": "careful, observant, guarded"},
        2: {"name": "Tranquility", "personality": "peaceful, centered, composed"},
        3: {"name": "Patience", "personality": "waiting, strategic, measured"},
        4: {"name": "Melancholy", "personality": "sad, withdrawn, passive"},
        5: {"name": "Sympathy", "personality": "understanding, gentle, compassionate"},
        6: {"name": "Sadness", "personality": "hurt, discouraged, low-energy"},
        7: {"name": "Grief", "personality": "defeated, despairing, broken"},
        
        # Solar Hemisphere (8-15): Balanced, reflective
        8: {"name": "Contentment", "personality": "satisfied, stable, balanced"},
        9: {"name": "Curiosity", "personality": "interested, probing, exploratory"},
        10: {"name": "Confidence", "personality": "assured, steady, capable"},
        11: {"name": "Hope", "personality": "optimistic, forward-looking, resilient"},
        12: {"name": "Pride", "personality": "accomplished, dignified, self-assured"},
        13: {"name": "Determination", "personality": "focused, committed, persistent"},
        14: {"name": "Respect", "personality": "honorable, admiring, reverent"},
        15: {"name": "Gratitude", "personality": "thankful, appreciative, humble"},
        
        # Air Hemisphere (16-23): Agile, reactive
        16: {"name": "Playfulness", "personality": "light, agile, unpredictable"},
        17: {"name": "Joy", "personality": "happy, energetic, free-flowing"},
        18: {"name": "Excitement", "personality": "thrilled, animated, eager"},
        19: {"name": "Surprise", "personality": "startled, reactive, alert"},
        20: {"name": "Anticipation", "personality": "ready, expectant, poised"},
        21: {"name": "Nervousness", "personality": "anxious, jittery, uncertain"},
        22: {"name": "Fear", "personality": "scared, defensive, survival-mode"},
        23: {"name": "Panic", "personality": "overwhelmed, desperate, chaotic"},
        
        # Fire Hemisphere (24-31): Aggressive, intense
        24: {"name": "Boldness", "personality": "daring, assertive, courageous"},
        25: {"name": "Passion", "personality": "intense, driven, fervent"},
        26: {"name": "Aggression", "personality": "forceful, attacking, dominant"},
        27: {"name": "Anger", "personality": "hostile, confrontational, heated"},
        28: {"name": "Fury", "personality": "enraged, violent, destructive"},
        29: {"name": "Contempt", "personality": "disdainful, dismissive, superior"},
        30: {"name": "Jealousy", "personality": "envious, resentful, competitive"},
        31: {"name": "Hatred", "personality": "vengeful, malicious, ruthless"},
    }
    
    def __init__(self):
        self.player_states: Dict[int, EmotionState] = {}
        self._initialize_states()
    
    def _initialize_states(self):
        """Initialize neutral states for both players"""
        for player in [1, 2]:
            self.player_states[player] = self._create_state(8)  # Start at Contentment
    
    def _create_state(self, beu: int) -> EmotionState:
        """Create emotion state from BEU"""
        beu_info = self.BEU_STATES[beu]
        hemisphere = self._get_hemisphere(beu)
        
        return EmotionState(
            beu=beu,
            hemisphere=hemisphere,
            e_degree=50.0,
            name=beu_info["name"],
            personality=beu_info["personality"]
        )
    
    def _get_hemisphere(self, beu: int) -> Hemisphere:
        """Get hemisphere from BEU number"""
        if 0 <= beu <= 7:
            return Hemisphere.WATER
        elif 8 <= beu <= 15:
            return Hemisphere.SOLAR
        elif 16 <= beu <= 23:
            return Hemisphere.AIR
        else:
            return Hemisphere.FIRE
    
    def update_from_event(self, player: int, event_type: str, value: float = 0.0):
        """
        Update player emotion based on game event
        
        Args:
            player: Player number (1 or 2)
            event_type: Type of event
            value: Event magnitude (damage, combo count, etc.)
        """
        state = self.player_states[player]
        
        # Adjust emotion parameters based on event
        if event_type == "damage_taken":
            state.confidence -= value * 0.5
            state.fear += value * 0.3
            
            if value > 30:  # Heavy damage
                state = self._shift_towards_fear(state)
            elif state.fear > 70:
                state = self._shift_towards_panic(state)
        
        elif event_type == "damage_dealt":
            state.confidence += value * 0.3
            state.aggression += value * 0.2
            
            if value > 30:  # Heavy combo
                state = self._shift_towards_aggression(state)
        
        elif event_type == "combo_end":
            if value > 5:  # Long combo
                state.confidence += 10
                state = self._shift_towards_fire(state)
        
        elif event_type == "block_success":
            state.confidence += 5
            state.fear -= 10
        
        elif event_type == "low_health":
            state.fear += 20
            state = self._shift_towards_desperation(state)
        
        elif event_type == "rage_activated":
            state.aggression += 30
            state = self._shift_towards_fury(state)
        
        # Clamp values
        state.confidence = max(0, min(100, state.confidence))
        state.aggression = max(0, min(100, state.aggression))
        state.fear = max(0, min(100, state.fear))
        
        # Calculate E° from emotion parameters
        state.e_degree = self._calculate_e_degree(state)
        
        self.player_states[player] = state
        logger.debug(f"P{player} → E[{state.beu}] {state.name} (E°={state.e_degree:.1f})")
    
    def _calculate_e_degree(self, state: EmotionState) -> float:
        """Calculate emotional temperature from state"""
        # Higher aggression/fear = higher E°
        intensity = (state.aggression + state.fear) / 2.0
        
        # Fire hemisphere runs hotter
        if state.hemisphere == Hemisphere.FIRE:
            intensity *= 1.3
        elif state.hemisphere == Hemisphere.WATER:
            intensity *= 0.7
        
        return max(0, min(100, intensity))
    
    def _shift_towards_fear(self, state: EmotionState) -> EmotionState:
        """Shift toward fear states (Air hemisphere)"""
        if state.beu < 22:
            return self._create_state(22)  # Fear
        return state
    
    def _shift_towards_panic(self, state: EmotionState) -> EmotionState:
        """Shift to panic (highest Air)"""
        return self._create_state(23)  # Panic
    
    def _shift_towards_aggression(self, state: EmotionState) -> EmotionState:
        """Shift toward aggression (Fire hemisphere)"""
        if state.beu < 26:
            return self._create_state(26)  # Aggression
        return state
    
    def _shift_towards_fire(self, state: EmotionState) -> EmotionState:
        """Shift into Fire hemisphere"""
        if state.hemisphere != Hemisphere.FIRE:
            return self._create_state(25)  # Passion
        return state
    
    def _shift_towards_fury(self, state: EmotionState) -> EmotionState:
        """Shift to fury (high Fire)"""
        return self._create_state(28)  # Fury
    
    def _shift_towards_desperation(self, state: EmotionState) -> EmotionState:
        """Shift to desperation (Water/Air boundary)"""
        if state.hemisphere == Hemisphere.FIRE:
            return self._create_state(23)  # Panic (Air)
        else:
            return self._create_state(7)  # Grief (Water)
    
    def get_state(self, player: int) -> EmotionState:
        """Get current emotion state for player"""
        return self.player_states.get(player)
    
    def reset(self):
        """Reset all players to neutral"""
        self._initialize_states()
