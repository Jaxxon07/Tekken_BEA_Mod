# Tekken BEA-32 Emotional AI Mod

🎮 **Real-time emotional AI for Tekken 7/8 using BEA-32 E-Grid architecture**

Transform your Tekken experience with dynamic emotional intelligence that responds to every punch, combo, and round.

---

## 🌟 Features

- **BEA-32 Emotional States**: Maps fight events to 32 distinct emotions (4 hemispheres × 8 sub-cells)
- **Real-Time Tracking**: Monitors damage, combos, blocks, rage/heat activation at 60fps
- **Orion ESB Integration**: Connects to Orion ESB for advanced AI routing and E° calculation
- **TANYA Drift Correction**: Smooth emotional transitions using TANYA's temporal smoothing
- **Memory-Safe**: Read-only mode by default, safe memory scanning
- **Rich Console Output**: Beautiful color-coded emotion tracking with Rich library

---

## 🧠 BEA-32 Emotion System

### Hemispheres

| Hemisphere | BEU Range | Description | Fight Context |
|------------|-----------|-------------|---------------|
| **Water** 💧 | 0-7 | Calm, defensive, patient | Blocking, low aggression |
| **Solar** ☀️ | 8-15 | Balanced, confident, focused | Neutral game, steady play |
| **Air** 💨 | 16-23 | Reactive, agile, nervous | Quick exchanges, pressure |
| **Fire** 🔥 | 24-31 | Aggressive, intense, furious | Combos, rage, dominance |

### Example Emotional States

- **E[0] Serenity** (Water): Perfect defense, calm under pressure
- **E[10] Confidence** (Solar): Winning, steady control
- **E[22] Fear** (Air): Low health, defensive panic
- **E[28] Fury** (Fire): Rage activated, all-out aggression

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **Tekken 7 or Tekken 8** installed
- **Orion ESB** running (optional but recommended)
- **Administrator privileges** (for memory reading)

### Installation

1. **Clone or download this repository**

```powershell
cd "Q:\Documents\BEATEK Ecosystem\Tekken_BEA_Mod"
```

2. **Install dependencies**

```powershell
pip install -r requirements.txt
```

3. **Configure environment**

```powershell
cp .env.example .env
# Edit .env with your settings
```

4. **Start Orion ESB** (if using integration)

```powershell
cd "..\Orion_ESB"
python run_gateway.py
```

5. **Launch Tekken 7/8**

6. **Run the mod**

```powershell
python src/main.py
```

---

## ⚙️ Configuration

Edit `.env` file:

```env
# Orion ESB Connection
ORION_ESB_URL=http://localhost:5000
ENABLE_ORION_INTEGRATION=true

# Game Settings
TEKKEN_PROCESS_NAME=TekkenGame-Win64-Shipping.exe
TEKKEN_VERSION=8

# BEA-32 Settings
DEFAULT_HEMISPHERE=Water
EMOTION_UPDATE_RATE=0.016  # 60fps
ENABLE_DRIFT_CORRECTION=true

# Safety
READ_ONLY_MODE=true  # Recommended!
```

---

## 📖 Usage Examples

### Basic Emotion Tracking

```python
from emotion.bea32_mapper import BEA32EmotionMapper

mapper = BEA32EmotionMapper()

# Player took heavy damage
mapper.update_from_event(player=1, event_type="damage_taken", value=35.0)
state = mapper.get_state(1)

print(f"E[{state.beu}] {state.name} - {state.personality}")
# Output: E[22] Fear - scared, defensive, survival-mode
```

### Orion ESB Integration

```python
from orion_client import OrionESBClient

client = OrionESBClient("http://localhost:5000")
client.connect()

# Calculate E° temperature
result = client.calculate_e_degree(
    peak=1200.0,
    rms=850.0,
    energy=0.95,
    beu=28,  # Fury
    element="Fire"
)

print(f"E° = {result['e_degree']}")  # E° = 94.5
```

### Event Monitoring

```python
from hooks.event_system import EventHookSystem, GameEvent

def on_combo(event_data):
    print(f"P{event_data.player} landed {int(event_data.value)}-hit combo!")

event_system = EventHookSystem(scanner)
event_system.register_callback(GameEvent.COMBO_END, on_combo)
event_system.start_monitoring()
```

---

## 🛠️ Project Structure

```
Tekken_BEA_Mod/
├── src/
│   ├── main.py                    # Main entry point
│   ├── core/
│   │   └── memory_scanner.py      # Tekken memory reading
│   ├── hooks/
│   │   └── event_system.py        # Game event detection
│   ├── emotion/
│   │   └── bea32_mapper.py        # BEA-32 emotion mapping
│   └── orion_client/
│       └── orion_client.py        # Orion ESB integration
├── config/
│   └── character_profiles.yaml    # Per-character emotion tuning
├── examples/
│   └── basic_tracking.py          # Example scripts
├── tests/
│   └── test_emotion_mapper.py     # Unit tests
├── .env.example                   # Configuration template
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

---

## 🎯 Roadmap

### Phase 1: Core Foundation ✅
- [x] Memory scanner
- [x] Event hook system
- [x] BEA-32 emotion mapper
- [x] Orion ESB client
- [x] Rich console output

### Phase 2: Advanced Features
- [ ] Character-specific emotion profiles
- [ ] Historical emotion tracking (rounds, matches)
- [ ] AI behavior prediction
- [ ] Audio/visual effect triggers
- [ ] Web dashboard (real-time visualization)

### Phase 3: Deep Integration
- [ ] Frame data analysis
- [ ] Move emotion classification
- [ ] Training mode integration
- [ ] Replay analysis
- [ ] Tournament emotion heatmaps

---

## 🔒 Safety & Disclaimers

⚠️ **IMPORTANT DISCLAIMERS:**

1. **This mod is READ-ONLY by default** - It only reads game memory, does not modify gameplay
2. **For research and educational purposes** - Use at your own risk
3. **May violate game Terms of Service** - Online play not recommended
4. **Not affiliated with Bandai Namco** - Unofficial fan project
5. **Requires administrator privileges** - Only to read process memory

**Recommended Usage:**
- ✅ Offline practice mode
- ✅ Training mode analysis
- ✅ Replay emotion tracking
- ❌ Online ranked matches
- ❌ Tournament play

---

## 🧪 Testing

Run unit tests:

```powershell
pytest tests/
```

Test Orion connection:

```powershell
python -c "from src.orion_client import OrionESBClient; c = OrionESBClient(); print('✅' if c.connect() else '❌')"
```

---

## 📊 Example Output

```
🎮 Tekken BEA-32 Emotional AI Mod
© 2025 Jeremy F. Jackson dba BEATEK

📡 Attaching to Tekken process...
✅ Attached to TekkenGame-Win64-Shipping.exe at 0x7FF6A0000000
🧠 Initializing BEA-32 emotion mapper...
⚡ Setting up event hooks...
🌐 Connecting to Orion ESB at http://localhost:5000...
✅ Connected to Orion ESB

✅ Initialization complete!

🥊 MATCH START
P1: E[8] Contentment - satisfied, stable, balanced
P2: E[8] Contentment - satisfied, stable, balanced

💥 P1 took 25.0 damage → E[4] Melancholy (E°=45.2)
⚔️  P2 dealt 25.0 damage → E[10] Confidence (E°=55.8)
🔥 P2 landed 5-hit combo! → E[25] Passion
💥 P2 took 40.0 damage → E[22] Fear (E°=72.1)
🔥 P1 RAGE ACTIVATED! → E[28] Fury (E°=91.3)
```

---

## 🤝 Contributing

Contributions welcome! Areas of interest:

- Memory offset research (Tekken 7/8 addresses)
- Character emotion profiles
- Additional event detection
- Performance optimization
- Documentation improvements

---

## 📜 License

MIT License - See [LICENSE](LICENSE) file

---

## 🙏 Acknowledgments

- **Orion ESB** - Emotional Service Bus architecture
- **BEA-32 E-Grid** - 4×8 hemisphere emotional framework
- **TanyaAI** - Drift correction and spatial optimization
- **PyMem** - Python memory manipulation library
- **Rich** - Beautiful terminal output

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/Beat-k/Tekken_BEA_Mod/issues)
- **Documentation**: See `docs/` folder
- **Orion ESB**: Requires Orion_ESB running locally

---

## 🔗 Related Projects

- **[Orion ESB](../Orion_ESB)** - MCP gateway with BEA-32 integration
- **[BEA-32 E-Grid](../Orion_ESB/BEA-32_E-Grid)** - Core emotion architecture
- **[TanyaAI](../Orion_ESB/mcp_servers/tanya_spatial_optimizer)** - Edge AI inference

---

**Made with 🔥 Fire Hemisphere energy and ❤️ for the FGC**

*Jeremy F. Jackson dba BEATEK © 2025*
