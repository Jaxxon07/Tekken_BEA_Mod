"""
Tekken BEA-32 Emotional AI Mod - Main Entry Point
"""

import logging
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import colorama
from rich.console import Console
from rich.logging import RichHandler

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from core.memory_scanner import TekkenMemoryScanner
from hooks.event_system import EventHookSystem, GameEvent
from emotion.bea32_mapper import BEA32EmotionMapper
from orion_client.orion_client import OrionESBClient

# Initialize colorama and rich console
colorama.init()
console = Console()

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(message)s",
    handlers=[RichHandler(console=console, rich_tracebacks=True)]
)
logger = logging.getLogger(__name__)


class TekkenBEAMod:
    """
    Main mod controller
    """
    
    def __init__(self):
        self.scanner = None
        self.event_system = None
        self.emotion_mapper = None
        self.orion_client = None
        self.running = False
        
        # Configuration
        self.process_name = os.getenv("TEKKEN_PROCESS_NAME", "TekkenGame-Win64-Shipping.exe")
        self.orion_url = os.getenv("ORION_ESB_URL", "http://localhost:5000")
        self.orion_api_key = os.getenv("ORION_ESB_API_KEY")
        self.enable_orion = os.getenv("ENABLE_ORION_INTEGRATION", "true").lower() == "true"
        self.update_rate = float(os.getenv("EMOTION_UPDATE_RATE", "0.016"))
    
    def initialize(self) -> bool:
        """Initialize all components"""
        console.print("\n[bold cyan]🎮 Tekken BEA-32 Emotional AI Mod[/bold cyan]")
        console.print("[dim]© 2025 Jeremy F. Jackson dba BEATEK[/dim]\n")
        
        # Initialize memory scanner
        console.print("📡 Attaching to Tekken process...")
        self.scanner = TekkenMemoryScanner(self.process_name)
        if not self.scanner.attach():
            console.print("[bold red]❌ Failed to attach to Tekken. Is the game running?[/bold red]")
            return False
        
        # Initialize emotion mapper
        console.print("🧠 Initializing BEA-32 emotion mapper...")
        self.emotion_mapper = BEA32EmotionMapper()
        
        # Initialize event system
        console.print("⚡ Setting up event hooks...")
        self.event_system = EventHookSystem(self.scanner)
        self._register_event_callbacks()
        
        # Initialize Orion ESB client
        if self.enable_orion:
            console.print(f"🌐 Connecting to Orion ESB at {self.orion_url}...")
            self.orion_client = OrionESBClient(self.orion_url, self.orion_api_key)
            if not self.orion_client.connect():
                console.print("[yellow]⚠️  Orion ESB not available. Running in offline mode.[/yellow]")
                self.orion_client = None
        
        console.print("\n[bold green]✅ Initialization complete![/bold green]\n")
        return True
    
    def _register_event_callbacks(self):
        """Register callbacks for game events"""
        self.event_system.register_callback(GameEvent.MATCH_START, self._on_match_start)
        self.event_system.register_callback(GameEvent.MATCH_END, self._on_match_end)
        self.event_system.register_callback(GameEvent.DAMAGE_TAKEN, self._on_damage_taken)
        self.event_system.register_callback(GameEvent.DAMAGE_DEALT, self._on_damage_dealt)
        self.event_system.register_callback(GameEvent.COMBO_END, self._on_combo_end)
        self.event_system.register_callback(GameEvent.RAGE_ACTIVATED, self._on_rage_activated)
    
    def _on_match_start(self, event_data):
        """Match started"""
        console.print("\n[bold]🥊 MATCH START[/bold]")
        self.emotion_mapper.reset()
        
        # Display initial states
        for player in [1, 2]:
            state = self.emotion_mapper.get_state(player)
            console.print(f"P{player}: E[{state.beu}] {state.name} - {state.personality}")
    
    def _on_match_end(self, event_data):
        """Match ended"""
        console.print("\n[bold]🏁 MATCH END[/bold]\n")
    
    def _on_damage_taken(self, event_data):
        """Player took damage"""
        player = event_data.player
        damage = event_data.value
        
        # Update emotion
        self.emotion_mapper.update_from_event(player, "damage_taken", damage)
        state = self.emotion_mapper.get_state(player)
        
        console.print(
            f"[red]💥 P{player} took {damage:.1f} damage[/red] → "
            f"E[{state.beu}] {state.name} (E°={state.e_degree:.1f})"
        )
        
        # Send to Orion ESB
        if self.orion_client:
            self._sync_emotion_to_orion(player, state)
    
    def _on_damage_dealt(self, event_data):
        """Player dealt damage"""
        player = event_data.player
        damage = event_data.value
        
        self.emotion_mapper.update_from_event(player, "damage_dealt", damage)
        state = self.emotion_mapper.get_state(player)
        
        console.print(
            f"[green]⚔️  P{player} dealt {damage:.1f} damage[/green] → "
            f"E[{state.beu}] {state.name} (E°={state.e_degree:.1f})"
        )
    
    def _on_combo_end(self, event_data):
        """Combo finished"""
        player = event_data.player
        hits = event_data.value
        
        if hits > 3:
            self.emotion_mapper.update_from_event(player, "combo_end", hits)
            state = self.emotion_mapper.get_state(player)
            console.print(
                f"[bold yellow]🔥 P{player} landed {int(hits)}-hit combo![/bold yellow] → "
                f"E[{state.beu}] {state.name}"
            )
    
    def _on_rage_activated(self, event_data):
        """Rage/Heat activated"""
        player = event_data.player
        self.emotion_mapper.update_from_event(player, "rage_activated")
        state = self.emotion_mapper.get_state(player)
        
        console.print(
            f"[bold red]🔥 P{player} RAGE ACTIVATED![/bold red] → "
            f"E[{state.beu}] {state.name} (E°={state.e_degree:.1f})"
        )
    
    def _sync_emotion_to_orion(self, player: int, state):
        """Sync emotion state to Orion ESB"""
        try:
            # Calculate E° with Orion
            result = self.orion_client.calculate_e_degree(
                peak=state.e_degree * 15,  # Scale to peak range
                rms=state.e_degree * 8.5,
                energy=state.e_degree / 100.0,
                beu=state.beu,
                element=state.hemisphere.value
            )
            
            if result:
                logger.debug(f"Orion E° sync: {result}")
        except Exception as e:
            logger.error(f"Orion sync error: {e}")
    
    def run(self):
        """Start the mod"""
        if not self.initialize():
            return
        
        console.print("[bold]🎮 Mod is running! Press Ctrl+C to stop.[/bold]\n")
        
        try:
            self.running = True
            self.event_system.start_monitoring(self.update_rate)
        except KeyboardInterrupt:
            console.print("\n[yellow]Stopping...[/yellow]")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Clean shutdown"""
        console.print("\n[dim]Shutting down...[/dim]")
        
        if self.event_system:
            self.event_system.stop_monitoring()
        
        if self.scanner:
            self.scanner.detach()
        
        if self.orion_client:
            self.orion_client.disconnect()
        
        console.print("[green]✅ Shutdown complete[/green]\n")


def main():
    """Main entry point"""
    mod = TekkenBEAMod()
    mod.run()


if __name__ == "__main__":
    main()
