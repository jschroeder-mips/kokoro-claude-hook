# Copilot Instructions for kokoro-claude-hook

## Project Overview

A **PEP 723 standalone script** that adds text-to-speech notifications to Claude Code using the Kokoro TTS engine. The core design principle is **zero-config deployment**: one self-contained Python script with inline dependencies, auto-downloading models on first run.

## Architecture

### Single-Script Design (PEP 723)
[kokoro_tts_hook.py](../kokoro_tts_hook.py) is the entire application. The PEP 723 header (lines 1-10) declares dependencies for `uv run`:
```python
# /// script
# requires-python = ">=3.11"
# dependencies = ["kokoro-onnx>=0.4.0", "pyaudio>=0.2.11", ...]
# ///
```

### Data Flow
1. Claude Code sends JSON via stdin: `{"message": "...", "title": "..."}`
2. Script parses voice argument, downloads models if needed (~353 MB to `~/.claude/kokoro-models/`)
3. Generates audio via kokoro-onnx ONNX inference
4. Plays through PyAudio or saves to file
5. Returns JSON to stdout: `{"continue": true, "suppressOutput": true}`

### Voice Blending System
Custom voices use weighted-average blending of voice embeddings:
```python
# Blend syntax in VOICES dict or CLI
"bf_emma(0.7)+af_sarah(0.3)"  # 70% Emma, 30% Sarah
```
`parse_voice_blend()` handles parsing and `kokoro.get_voice_style()` retrieves embeddings.

## Key Conventions

### Adding Voice Presets
Add to the `VOICES` dictionary in [kokoro_tts_hook.py](../kokoro_tts_hook.py#L58-L65):
```python
VOICES = {
    "my_voice": "voice1(weight)+voice2(weight)",
    # Single voices: just the voice name string
    # Blends: "voice(weight)+voice(weight)+..."
}
```
Voice names are in [examples/custom_voices.py](../examples/custom_voices.py) `AVAILABLE_VOICES` dict.

### Error Handling Pattern
All errors go to stderr, success JSON to stdout. Exit codes:
- `0`: Success (with JSON output)
- `1`: Any failure (no stdout, error details to stderr)

### Model Management
Models auto-download from GitHub releases to `~/.claude/kokoro-models/`. Verification uses file size tolerance (±10%). The `--no-download` flag skips this for offline use.

## Testing Changes

```bash
# Test with sample notification
echo '{"message":"Hello world","title":"Test"}' | uv run kokoro_tts_hook.py --voice bf_isabella

# Test specific voice blend
echo '{"message":"Testing blend"}' | uv run kokoro_tts_hook.py --voice gentle_blend
```

## Platform-Specific Notes

- **macOS/Linux**: Uses [install.sh](../install.sh) - installs PortAudio via brew/apt
- **Windows**: Uses [install.ps1](../install.ps1) - PyAudio may need manual wheel installation
- Audio backend is PyAudio (paInt16, mono, default device)

## File Organization

| Path | Purpose |
|------|---------|
| `kokoro_tts_hook.py` | Main script - all core logic here |
| `install.{sh,ps1,bat}` | Platform installers (copy script, install deps) |
| `examples/` | Configuration examples, voice reference |
| `docs/` | Troubleshooting and voice documentation |

## Configuration Integration

Hook is configured in `~/.claude/settings.json`. Event matchers allow per-event voices:
```json
{"type": "notification", "matcher": {"event": "permission_prompt"}, "command": "..."}
```
See [examples/advanced_hooks.json](../examples/advanced_hooks.json) for patterns.
