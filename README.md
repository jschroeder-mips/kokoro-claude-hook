# Kokoro TTS Hook for Claude Code

Add **text-to-speech notifications** to Claude Code using the high-quality Kokoro TTS engine with voice blending support!

This is a standalone PEP 723 script that works across MacOS, Linux, and Windows with automatic model downloads and minimal setup.

## Features

- 🎯 **PEP 723 Standalone**: Self-contained script with inline dependencies
- 🗣️ **54 Voices**: Support for 9 languages (English, Japanese, Chinese, Spanish, French, Hindi, Italian, Portuguese)
- 🎭 **Voice Blending**: Create custom voice characteristics by blending multiple voices
- 📦 **Auto-Download**: Models download automatically on first use (~353 MB)
- 🔌 **Easy Setup**: Installation scripts for all platforms
- ⚡ **Fast**: Local inference, no API calls or network required
- 🎨 **Customizable**: Event-specific voices, custom blends, and more

## Quick Start

### MacOS / Linux

```bash
# Clone the repository
git clone https://github.com/jschroeder-mips/kokoro-claude-hook.git
cd kokoro-claude-hook

# Run the installer
chmod +x install.sh
./install.sh

# Follow the prompts to complete installation
```

### Windows

```powershell
# Clone the repository
git clone https://github.com/jschroeder-mips/kokoro-claude-hook.git
cd kokoro-claude-hook

# Run the installer (PowerShell)
.\install.ps1

# Or double-click install.bat in Windows Explorer
```

## System Requirements

- **Python**: 3.11 or later
- **uv**: Recommended for PEP 723 support (installer can install this)
- **PortAudio**: Required for audio playback (installer handles this)
- **Disk Space**: ~400 MB for models and dependencies

## Installation Details

The installer will:
1. ✅ Check for Python 3.11+
2. ✅ Offer to install `uv` (PEP 723 runner)
3. ✅ Create necessary directories
4. ✅ Install system dependencies (PortAudio)
5. ✅ Copy the hook script to `~/.claude/hooks/utils/tts/`
6. ✅ Test the installation
7. ✅ Show configuration instructions

Models will be downloaded automatically on first use to `~/.claude/kokoro-models/`.

## Configuration

After installation, edit your Claude Code settings:

**Location**: `~/.claude/settings.json`

### Basic Configuration

```json
{
  "hooks": [
    {
      "type": "notification",
      "matcher": "",
      "command": "~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella"
    }
  ]
}
```

### Advanced Configuration (Event-Specific Voices)

```json
{
  "hooks": [
    {
      "type": "notification",
      "matcher": { "event": "permission_prompt" },
      "command": "~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice professional"
    },
    {
      "type": "notification",
      "matcher": { "event": "idle_prompt" },
      "command": "~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice gentle_blend"
    },
    {
      "type": "notification",
      "matcher": "",
      "command": "~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella"
    }
  ]
}
```

See `examples/advanced_hooks.json` for more configuration examples.

## Available Voice Presets

The hook includes several pre-configured voice presets:

| Voice Preset | Description | Type |
|--------------|-------------|------|
| `bf_isabella` | British female, clear and professional | Single |
| `am_adam` | American male, neutral | Single |
| `gentle_blend` | Soft, friendly female voice | Blend |
| `professional` | Authoritative mixed voice | Blend |
| `narrator` | Storytelling voice | Blend |
| `energetic` | Upbeat female voice | Blend |

### Using Custom Voice Blends

You can create custom voice blends directly in the command:

```bash
# Blend syntax: "voice1(weight1)+voice2(weight2)+..."
--voice "bf_emma(0.7)+af_sarah(0.3)"
```

See `examples/custom_voices.py` for more blend examples and the complete list of 54 available voices.

## Voice Blending Guide

Voice blending creates unique voice characteristics by combining multiple voice embeddings:

```python
# Equal blend (balanced mix)
"bf_emma(1.0)+af_sarah(1.0)"

# Weighted blend (emphasize first voice)
"bf_emma(0.7)+af_sarah(0.3)"

# Multi-voice blend
"bf_isabella(1.5)+bm_george(1.0)+af_bella(0.5)"
```

**Tips**:
- Start with 2-3 voices for best results
- Use voices from the same language/accent
- Higher weights (0.5-1.5) for dominant characteristics
- Lower weights (0.1-0.4) for subtle influences
- Same-gender voices typically blend better

See [docs/VOICE_GUIDE.md](docs/VOICE_GUIDE.md) for the complete voice list and blending guide.

## How It Works

1. **PEP 723 Dependencies**: The script declares its dependencies in a special header
2. **uv Runner**: When you run with `uv run`, it automatically installs dependencies
3. **Model Auto-Download**: First run downloads Kokoro models to `~/.claude/kokoro-models/`
4. **Voice Processing**: Text is processed and synthesized using the Kokoro ONNX engine
5. **Audio Playback**: Audio plays through your default speakers via PyAudio

## Offline Use

After the initial setup and model download, the hook works completely offline:

```bash
# Skip download check for offline use
--no-download
```

Update your settings.json:
```json
{
  "command": "~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella --no-download"
}
```

## Troubleshooting

### PyAudio Installation Issues

**MacOS:**
```bash
brew install portaudio
```

**Linux (Debian/Ubuntu):**
```bash
sudo apt-get install portaudio19-dev python3-dev
```

**Windows:**
- PyAudio can be challenging on Windows
- The installer will provide instructions
- See [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for prebuilt wheels

### Model Download Fails

If automatic download fails:
1. Check your internet connection
2. Try running the script manually to see errors
3. Download models manually from [Kokoro releases](https://github.com/remsky/Kokoro-FastAPI/releases)
4. Place in `~/.claude/kokoro-models/`

### Audio Not Playing

1. Check your system audio settings
2. Try playing a test sound from another app
3. On Linux, check ALSA/PulseAudio configuration
4. Check permissions for audio device access

See [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for more solutions.

## Project Structure

```
kokoro-claude-hook/
├── README.md                      # This file
├── LICENSE                        # MIT License
├── kokoro_tts_hook.py            # Main PEP 723 script
├── install.sh                     # MacOS/Linux installer
├── install.ps1                    # Windows PowerShell installer
├── install.bat                    # Windows batch wrapper
├── examples/
│   ├── example_settings.json     # Basic configuration
│   ├── advanced_hooks.json       # Event-specific hooks
│   └── custom_voices.py          # Voice blend examples
└── docs/
    ├── VOICE_GUIDE.md            # Complete voice reference
    └── TROUBLESHOOTING.md        # Common issues and solutions
```

## Development

### Running Without Installation

```bash
# Make script executable
chmod +x kokoro_tts_hook.py

# Test with sample input
echo '{"message":"Hello, world!","title":"Test"}' | uv run kokoro_tts_hook.py --voice bf_isabella
```

### Adding Custom Voice Presets

Edit `kokoro_tts_hook.py` and add to the `VOICES` dictionary:

```python
VOICES = {
    "my_custom_voice": "bf_emma(0.6)+af_sarah(0.4)",
    # ... other voices
}
```

## Credits

- **Kokoro TTS**: [Kokoro FastAPI](https://github.com/remsky/Kokoro-FastAPI) - High-quality open-source TTS engine
- **kokoro-onnx**: [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) - ONNX runtime for Kokoro
- **Claude Code**: [Claude Code](https://claude.ai/claude-code) - Anthropic's official CLI for Claude

## License

MIT License - See [LICENSE](LICENSE) file for details.

## Contributing

Contributions welcome! Feel free to:
- Add new voice presets
- Improve installation scripts
- Add platform-specific optimizations
- Fix bugs or issues

## Support

- **Issues**: [GitHub Issues](https://github.com/jschroeder-mips/kokoro-claude-hook/issues)
- **Discussions**: [GitHub Discussions](https://github.com/jschroeder-mips/kokoro-claude-hook/discussions)
- **Claude Code Docs**: [Claude Code Documentation](https://github.com/anthropics/claude-code)

---

Made with ❤️ for the Claude Code community
