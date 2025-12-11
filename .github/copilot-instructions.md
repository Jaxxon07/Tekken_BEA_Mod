# Tekken BEA-32 Emotional AI Mod - Workspace Instructions

## Project Overview
Tekken 7/8 modding framework with BEA-32 emotional intelligence integration for dynamic fighter behavior.

## Project Type
- Python-based game mod framework
- UE4 memory manipulation
- Real-time emotion tracking
- Orion ESB client integration

## Development Guidelines
- Use Python 3.10+ for compatibility
- Follow game modding best practices
- Keep memory operations safe (read-only when possible)
- Test with Tekken 7 first (more mod-friendly)
- Document all memory offsets and signatures

## Architecture
- Memory scanner for Tekken process
- Event hook system (damage, combos, rounds)
- BEA-32 emotion state mapper (32 BEU states)
- Orion ESB client for AI routing
- E° temperature calculation from fight data

## Safety Rules
- Always validate memory addresses
- Use try-except for all game hooks
- Implement graceful shutdown
- Never write to protected memory without user consent
- Include disclaimers about game modification
