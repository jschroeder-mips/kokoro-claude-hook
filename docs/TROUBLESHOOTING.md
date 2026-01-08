# Troubleshooting Guide

Common issues and solutions for the Kokoro TTS Hook.

## Table of Contents

- [Installation Issues](#installation-issues)
- [PyAudio Problems](#pyaudio-problems)
- [Model Download Issues](#model-download-issues)
- [Audio Playback Issues](#audio-playback-issues)
- [Permission Issues](#permission-issues)
- [Performance Issues](#performance-issues)
- [Platform-Specific Issues](#platform-specific-issues)

## Installation Issues

### Python Version Too Old

**Problem**: Installer says Python version is too old.

**Solution**:
1. Check your Python version:
   ```bash
   python3 --version
   ```
2. Install Python 3.11 or later:
   - **MacOS**: `brew install python@3.11` or download from [python.org](https://www.python.org/downloads/)
   - **Linux**: `sudo apt-get install python3.11` (or your distro's package manager)
   - **Windows**: Download installer from [python.org](https://www.python.org/downloads/)

3. Ensure Python 3.11+ is in your PATH

### uv Not Found After Installation

**Problem**: `uv` command not recognized after installation.

**Solution**:
1. **MacOS/Linux**: Source your shell configuration
   ```bash
   source ~/.cargo/env
   # Or restart your terminal
   ```

2. **Windows**: Restart PowerShell or Command Prompt

3. **Check PATH**: Verify uv is in your PATH
   ```bash
   # MacOS/Linux
   echo $PATH | grep .cargo

   # Windows
   $env:PATH
   ```

### Installation Script Permission Denied

**Problem**: Can't run `install.sh` on MacOS/Linux.

**Solution**:
```bash
chmod +x install.sh
./install.sh
```

## PyAudio Problems

### MacOS: PortAudio Not Found

**Problem**: PyAudio installation fails with PortAudio errors.

**Solution**:
1. Install PortAudio via Homebrew:
   ```bash
   brew install portaudio
   ```

2. If Homebrew isn't installed:
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

3. Retry hook installation

### Linux: PyAudio Build Fails

**Problem**: PyAudio fails to compile on Linux.

**Solution**:

**Debian/Ubuntu:**
```bash
sudo apt-get update
sudo apt-get install -y portaudio19-dev python3-dev build-essential
```

**Fedora/RHEL/CentOS:**
```bash
sudo yum install -y portaudio-devel python3-devel gcc
```

**Arch Linux:**
```bash
sudo pacman -S portaudio python python-pip base-devel
```

### Windows: PyAudio Installation Fails

**Problem**: PyAudio won't install on Windows.

**Solutions** (try in order):

**Option 1: Use prebuilt wheels**
1. Download appropriate wheel from [Unofficial Windows Binaries](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio)
2. Choose based on your Python version and system:
   - `PyAudio‑0.2.14‑cp311‑cp311‑win_amd64.whl` (Python 3.11, 64-bit)
   - `PyAudio‑0.2.14‑cp312‑cp312‑win_amd64.whl` (Python 3.12, 64-bit)
3. Install:
   ```powershell
   pip install PyAudio-0.2.14-cp311-cp311-win_amd64.whl
   ```

**Option 2: Install Visual C++ Build Tools**
1. Download [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. Install "Desktop development with C++"
3. Retry: `pip install pyaudio`

**Option 3: Use pipwin**
```powershell
pip install pipwin
pipwin install pyaudio
```

**Option 4: Alternative audio library**
Consider using `sounddevice` instead (modify script accordingly)

## Model Download Issues

### Download Fails or Times Out

**Problem**: Model files won't download.

**Solutions**:

1. **Check internet connection**:
   ```bash
   ping github.com
   ```

2. **Retry with manual download**:
   - Download models manually:
     - [kokoro-v1.0.onnx](https://github.com/remsky/Kokoro-FastAPI/releases/download/v1.0/kokoro-v1.0.onnx) (325 MB)
     - [voices-v1.0.bin](https://github.com/remsky/Kokoro-FastAPI/releases/download/v1.0/voices-v1.0.bin) (28 MB)
   - Place in `~/.claude/kokoro-models/`

3. **Use proxy if needed**:
   ```bash
   export http_proxy="http://your-proxy:port"
   export https_proxy="http://your-proxy:port"
   ```

4. **Check disk space**:
   ```bash
   df -h ~/.claude/kokoro-models/
   ```
   Need at least 400 MB free

### Download Completes But Files Corrupted

**Problem**: Models downloaded but script fails to load them.

**Solution**:
1. Check file sizes:
   ```bash
   ls -lh ~/.claude/kokoro-models/
   ```
   - `kokoro-v1.0.onnx`: ~325 MB
   - `voices-v1.0.bin`: ~28 MB

2. If sizes don't match, delete and re-download:
   ```bash
   rm -rf ~/.claude/kokoro-models/*
   # Run hook again to trigger re-download
   ```

3. Verify checksums (if provided in releases)

## Audio Playback Issues

### No Audio Output

**Problem**: Script runs but no sound plays.

**Solutions**:

1. **Check system audio**:
   - Play audio from another application
   - Check volume levels
   - Verify correct output device is selected

2. **Linux: ALSA/PulseAudio**:
   ```bash
   # Check audio devices
   aplay -l

   # Test audio
   speaker-test -t wav -c 2

   # Install PulseAudio if needed
   sudo apt-get install pulseaudio
   ```

3. **Check for error messages**:
   ```bash
   echo '{"message":"test","title":"Test"}' | ~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella 2>&1
   ```

4. **Try file output mode** (edit kokoro_tts_hook.py):
   ```python
   AUDIO_OUTPUT_METHOD = "file"  # Change from "speakers"
   AUDIO_OUTPUT_DIR = "~/claude_notifications"
   ```

### Audio Stutters or Cuts Out

**Problem**: Audio plays but stutters or cuts out.

**Solutions**:

1. **Increase chunk size** (edit kokoro_tts_hook.py):
   ```python
   chunk_size = 2048  # Increase from 1024
   ```

2. **Check CPU usage**: Close resource-intensive apps

3. **Linux: Adjust buffer settings**:
   ```bash
   # Edit /etc/pulse/daemon.conf
   default-fragments = 8
   default-fragment-size-msec = 10
   ```

### Wrong Audio Device

**Problem**: Audio plays on wrong output device.

**Solutions**:

1. **Set default device in system settings**

2. **PyAudio: List devices**:
   ```python
   import pyaudio
   p = pyaudio.PyAudio()
   for i in range(p.get_device_count()):
       print(p.get_device_info_by_index(i))
   ```

3. **Modify script to use specific device**: Edit `play_to_speakers()` function

## Permission Issues

### Permission Denied on Hook Script

**Problem**: Can't execute hook script.

**Solution**:
```bash
chmod +x ~/.claude/hooks/utils/tts/kokoro_tts_hook.py
```

### Can't Write to ~/.claude Directory

**Problem**: Permission errors writing to Claude config directory.

**Solution**:
```bash
# Check ownership
ls -ld ~/.claude

# Fix permissions if needed
chmod 755 ~/.claude
chmod -R 755 ~/.claude/hooks
```

### Audio Device Access Denied

**Problem**: No permission to access audio device.

**Linux Solution**:
```bash
# Add user to audio group
sudo usermod -a -G audio $USER

# Log out and back in, or:
newgrp audio
```

## Performance Issues

### Slow First Run

**Problem**: First notification takes a long time.

**Explanation**: This is normal! First run:
- Downloads models (~353 MB)
- Loads ONNX runtime
- Initializes audio system

Subsequent runs are much faster (1-2 seconds).

### High CPU Usage

**Problem**: CPU usage spikes when TTS plays.

**Solutions**:

1. **This is expected**: ONNX inference uses CPU
2. **Consider GPU acceleration** (advanced):
   - Edit dependencies to include `onnxruntime-gpu`
   - Modify script to enable GPU provider

3. **Reduce notification frequency**: Only use TTS for important events

### Memory Usage High

**Problem**: Script uses significant memory.

**Explanation**: Models are loaded into RAM (~400 MB). This is normal for local inference.

**If memory is critical**: Consider using a remote TTS API instead

## Platform-Specific Issues

### MacOS: Gatekeeper Blocks Script

**Problem**: MacOS prevents script execution.

**Solution**:
```bash
# Remove quarantine attribute
xattr -d com.apple.quarantine ~/.claude/hooks/utils/tts/kokoro_tts_hook.py

# Or: System Settings > Privacy & Security > Allow anyway
```

### MacOS: Microphone Permission Prompt

**Problem**: MacOS asks for microphone permission (we only need output!)

**Explanation**: PyAudio requests audio device access, which triggers the prompt. This is a macOS behavior.

**Solution**: Grant permission (it won't actually use the microphone)

### Linux: PulseAudio Issues

**Problem**: Complex PulseAudio errors.

**Solutions**:

1. **Restart PulseAudio**:
   ```bash
   pulseaudio -k
   pulseaudio --start
   ```

2. **Check PulseAudio status**:
   ```bash
   systemctl --user status pulseaudio
   ```

3. **Use ALSA directly** (modify script to use ALSA instead of PulseAudio)

### Windows: PowerShell Execution Policy

**Problem**: Can't run install.ps1 due to execution policy.

**Solution**:
```powershell
# Run installer with bypass
powershell -ExecutionPolicy Bypass -File install.ps1

# Or permanently change policy (admin required):
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Windows: Long Path Issues

**Problem**: Paths too long for Windows.

**Solution**:
1. Enable long paths:
   ```powershell
   # Run as Administrator
   New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
   ```

2. Or use shorter paths in configuration

## Claude Code Integration Issues

### Hook Not Firing

**Problem**: TTS doesn't play when Claude Code shows notifications.

**Solutions**:

1. **Check settings.json syntax**:
   ```bash
   # Validate JSON
   python3 -m json.tool ~/.claude/settings.json
   ```

2. **Verify hook path**:
   ```bash
   ls -l ~/.claude/hooks/utils/tts/kokoro_tts_hook.py
   ```

3. **Test hook manually**:
   ```bash
   echo '{"message":"test","title":"Test"}' | ~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella
   ```

4. **Check Claude Code logs** for hook errors

### Hook Fires But Claude Code Hangs

**Problem**: Claude Code becomes unresponsive when hook runs.

**Solutions**:

1. **Ensure hook returns quickly**: Check that audio playback is non-blocking

2. **Check hook output**: Hook should return:
   ```json
   {"continue": true, "suppressOutput": true}
   ```

3. **Add timeout to Claude Code hook config** (if supported)

### Wrong Voice Used

**Problem**: Different voice plays than configured.

**Solutions**:

1. **Check command in settings.json**: Verify `--voice` parameter
2. **Check for typos**: Voice names are case-sensitive
3. **Test voice explicitly**:
   ```bash
   ~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella < test.json
   ```

## Debugging Tips

### Enable Verbose Output

Run hook with Python directly to see all output:
```bash
python3 ~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella < test.json
```

### Check Dependencies

```bash
# Verify uv installation
uv --version

# Check Python packages (if using pip)
pip list | grep -E "kokoro|pyaudio|numpy|soundfile"
```

### Test Components Separately

**Test PyAudio**:
```python
import pyaudio
p = pyaudio.PyAudio()
print(f"PyAudio version: {pyaudio.__version__}")
print(f"Devices: {p.get_device_count()}")
```

**Test kokoro-onnx**:
```python
from kokoro_onnx import Kokoro
k = Kokoro("~/.claude/kokoro-models/kokoro-v1.0.onnx", "~/.claude/kokoro-models/voices-v1.0.bin")
print("Kokoro loaded successfully!")
```

### Create Test JSON File

```bash
cat > test.json << 'EOF'
{
  "message": "This is a test notification",
  "title": "Test"
}
EOF

cat test.json | ~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella
```

## Getting Help

If you're still experiencing issues:

1. **Check existing issues**: [GitHub Issues](https://github.com/yourusername/kokoro-claude-hook/issues)
2. **Create a new issue**: Include:
   - Operating system and version
   - Python version (`python3 --version`)
   - Error messages (full output)
   - Steps to reproduce
3. **Discussions**: [GitHub Discussions](https://github.com/yourusername/kokoro-claude-hook/discussions)

## Useful Commands Reference

```bash
# Check Python version
python3 --version

# Check uv installation
uv --version

# List audio devices (Linux)
aplay -l

# Test audio playback (Linux)
speaker-test -t wav -c 2

# Verify hook is executable
ls -l ~/.claude/hooks/utils/tts/kokoro_tts_hook.py

# Manual model download (if auto-download fails)
curl -L -o ~/.claude/kokoro-models/kokoro-v1.0.onnx https://github.com/remsky/Kokoro-FastAPI/releases/download/v1.0/kokoro-v1.0.onnx
curl -L -o ~/.claude/kokoro-models/voices-v1.0.bin https://github.com/remsky/Kokoro-FastAPI/releases/download/v1.0/voices-v1.0.bin

# Test hook manually
echo '{"message":"test","title":"Test"}' | ~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella

# Validate settings.json
python3 -m json.tool ~/.claude/settings.json

# Check disk space
df -h ~/.claude

# View Claude Code logs (if available)
tail -f ~/.claude/logs/*.log
```

---

Still having issues? Don't hesitate to ask for help in the GitHub repository!
