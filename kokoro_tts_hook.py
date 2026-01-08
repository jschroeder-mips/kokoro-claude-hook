#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "kokoro-onnx>=0.4.0",
#   "pyaudio>=0.2.11",
#   "numpy>=1.24.0",
#   "soundfile>=0.12.0",
# ]
# ///
"""
Claude Code Notification Hook for Kokoro TTS
Standalone PEP 723 script with voice blending and auto-download capabilities
"""

import json
import sys
import os
import tempfile
import argparse
import wave
import re
import urllib.request
import urllib.error
from pathlib import Path
from typing import Union, Optional

try:
    from kokoro_onnx import Kokoro
    import pyaudio
    import numpy as np
except ImportError as e:
    print(f"Missing required packages: {e}", file=sys.stderr)
    print("This script uses PEP 723 inline dependencies.", file=sys.stderr)
    print("Run with: uv run kokoro_tts_hook.py", file=sys.stderr)
    print("Or install dependencies manually: pip install kokoro-onnx pyaudio numpy soundfile", file=sys.stderr)
    sys.exit(1)

# Configuration
DEFAULT_MODEL_DIR = Path.home() / ".claude" / "kokoro-models"
MODEL_FILE = "kokoro-v1.0.onnx"
VOICES_FILE = "voices-v1.0.bin"
MODEL_PATH = DEFAULT_MODEL_DIR / MODEL_FILE
VOICES_PATH = DEFAULT_MODEL_DIR / VOICES_FILE

# Model download URLs (from kokoro-onnx releases)
MODEL_URLS = {
    "kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"
}

# Expected file sizes (for verification)
EXPECTED_SIZES = {
    "kokoro-v1.0.onnx": 310_000_000,  # ~310 MB
    "voices-v1.0.bin": 26_000_000,     # ~26 MB
}

# Voice presets (example configurations - not user's personal blends)
VOICES = {
    "bf_isabella": "bf_isabella",  # Default - British female, clear and professional
    "am_adam": "am_adam",  # American male, neutral
    "gentle_blend": "bf_emma(0.7)+af_sarah(0.3)",  # Soft, friendly
    "professional": "bm_lewis(0.6)+am_adam(0.4)",  # Authoritative
    "narrator": "bm_george(0.8)+bf_alice(0.2)",  # Storytelling
    "energetic": "af_nova(0.8)+af_sarah(0.2)",  # Upbeat
}

# Audio output configuration
AUDIO_OUTPUT_METHOD = "speakers"  # "speakers" or "file"
AUDIO_OUTPUT_DIR = os.path.expanduser("~/claude_notifications")  # For file output


def download_with_progress(url: str, filepath: Path, filename: str) -> bool:
    """Download a file with progress indication."""
    try:
        print(f"Downloading {filename}...", file=sys.stderr)

        def report_hook(block_num, block_size, total_size):
            """Show download progress."""
            if total_size > 0:
                downloaded = block_num * block_size
                percent = min(100, (downloaded / total_size) * 100)
                mb_downloaded = downloaded / (1024 * 1024)
                mb_total = total_size / (1024 * 1024)
                print(f"\rProgress: {percent:.1f}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)",
                      end='', file=sys.stderr)

        urllib.request.urlretrieve(url, filepath, reporthook=report_hook)
        print(f"\n{filename} downloaded successfully!", file=sys.stderr)
        return True

    except urllib.error.URLError as e:
        print(f"\nError downloading {filename}: {e}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"\nUnexpected error downloading {filename}: {e}", file=sys.stderr)
        return False


def verify_model_file(filepath: Path, expected_size: int, tolerance: float = 0.1) -> bool:
    """Verify that a model file exists and has approximately the expected size."""
    if not filepath.exists():
        return False

    actual_size = filepath.stat().st_size
    size_diff = abs(actual_size - expected_size) / expected_size

    # Allow 10% tolerance for size differences
    return size_diff <= tolerance


def ensure_models() -> bool:
    """Ensure model files exist, download if missing."""
    DEFAULT_MODEL_DIR.mkdir(parents=True, exist_ok=True)

    models_to_download = []

    # Check if models need to be downloaded
    if not verify_model_file(MODEL_PATH, EXPECTED_SIZES[MODEL_FILE]):
        models_to_download.append((MODEL_FILE, MODEL_URLS[MODEL_FILE], MODEL_PATH))

    if not verify_model_file(VOICES_PATH, EXPECTED_SIZES[VOICES_FILE]):
        models_to_download.append((VOICES_FILE, MODEL_URLS[VOICES_FILE], VOICES_PATH))

    if not models_to_download:
        # Models already present
        return True

    print(f"\nKokoro TTS models not found in {DEFAULT_MODEL_DIR}", file=sys.stderr)
    print("Downloading models (this is a one-time setup)...\n", file=sys.stderr)

    # Download missing models
    for filename, url, filepath in models_to_download:
        if not download_with_progress(url, filepath, filename):
            print(f"\nFailed to download {filename}", file=sys.stderr)
            print(f"Please manually download from: {url}", file=sys.stderr)
            print(f"And place it in: {DEFAULT_MODEL_DIR}", file=sys.stderr)
            return False

        # Verify download
        if not verify_model_file(filepath, EXPECTED_SIZES[filename]):
            print(f"\nWarning: {filename} size doesn't match expected size", file=sys.stderr)
            print(f"Expected: ~{EXPECTED_SIZES[filename] / (1024*1024):.0f} MB", file=sys.stderr)
            print(f"Got: {filepath.stat().st_size / (1024*1024):.1f} MB", file=sys.stderr)
            print("The model may still work, but if you encounter issues, try re-downloading.", file=sys.stderr)

    print("\nModel download complete!\n", file=sys.stderr)
    return True


def parse_voice_blend(kokoro: Kokoro, voice_str: str) -> Union[str, np.ndarray]:
    """
    Parse voice blend string into numpy array using weighted average.

    Supports formats:
    - Single voice: "af_bella"
    - Voice blend: "bf_isabella(1.5)+bm_george(1)+af_bella(0.5)"

    Voice blending uses weighted average to create a new voice characteristic
    by combining multiple voice embeddings.

    Args:
        kokoro: Kokoro instance for accessing voice embeddings
        voice_str: Voice name or blend specification string

    Returns:
        Either original voice name (str) or blended voice embedding (np.ndarray)
    """
    # Check if it's a voice blend (contains +)
    if "+" not in voice_str:
        return voice_str

    # Parse voice blend format: voice1(weight1)+voice2(weight2)+...
    pattern = r'(\w+)\(([\d.]+)\)'
    matches = re.findall(pattern, voice_str)

    if not matches:
        print(f"Warning: Could not parse voice blend: {voice_str}, using as-is", file=sys.stderr)
        return voice_str

    # Weighted average blending
    blend = None
    total_weight = 0.0

    for voice_name, weight_str in matches:
        try:
            weight = float(weight_str)

            # Get voice embedding from voices binary file
            voice_array = kokoro.get_voice_style(voice_name)

            if voice_array is None:
                print(f"Warning: Voice not found: {voice_name}, skipping", file=sys.stderr)
                continue

            # Scale by weight and accumulate
            weighted = voice_array * weight

            if blend is None:
                blend = weighted
            else:
                blend = blend + weighted

            total_weight += weight

        except Exception as e:
            print(f"Warning: Failed to blend voice {voice_name}: {e}", file=sys.stderr)
            continue

    if blend is None:
        print(f"Warning: Voice blend failed, falling back to first voice: {matches[0][0]}", file=sys.stderr)
        return matches[0][0]

    # Normalize by total weight
    if total_weight > 0:
        blend = blend / total_weight

    return blend


def ensure_output_dir():
    """Ensure output directory exists for file-based audio output."""
    if AUDIO_OUTPUT_METHOD == "file":
        Path(AUDIO_OUTPUT_DIR).mkdir(parents=True, exist_ok=True)


def play_to_speakers(audio_samples: np.ndarray, sample_rate: int) -> bool:
    """Play audio samples to speakers using PyAudio."""
    try:
        # Convert float32 to int16 for PyAudio
        audio_int16 = (audio_samples * 32767).astype(np.int16)

        # Open PyAudio stream
        p = pyaudio.PyAudio()
        stream = p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=sample_rate,
            output=True
        )

        # Write audio data
        stream.write(audio_int16.tobytes())

        # Cleanup
        stream.stop_stream()
        stream.close()
        p.terminate()

        return True

    except Exception as e:
        print(f"Error playing to speakers: {e}", file=sys.stderr)
        return False


def save_to_file(audio_samples: np.ndarray, sample_rate: int) -> bool:
    """Save audio to WAV file."""
    try:
        ensure_output_dir()

        # Create filename based on timestamp
        import time
        timestamp = int(time.time())
        filename = f"claude_notification_{timestamp}.wav"
        filepath = os.path.join(AUDIO_OUTPUT_DIR, filename)

        # Save using soundfile
        import soundfile as sf
        sf.write(filepath, audio_samples, sample_rate, format='WAV', subtype='PCM_16')

        print(f"Audio saved to: {filepath}", file=sys.stderr)
        return True

    except Exception as e:
        print(f"Error saving to file: {e}", file=sys.stderr)
        return False


def clean_notification_text(text: str) -> str:
    """Clean and prepare notification text for TTS."""
    # Remove markdown formatting
    text = re.sub(r'[*_`]', '', text)

    # Limit length to avoid very long TTS
    max_length = 200
    if len(text) > max_length:
        text = text[:max_length] + "..."

    # Replace common abbreviations for better pronunciation
    replacements = {
        "Claude Code": "Claude Code",
        "TTS": "text to speech",
        "API": "A P I",
        "JSON": "jay-son",
        "HTTP": "H T T P",
        "URL": "U R L",
        "CLI": "C L I",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text.strip()


def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="Kokoro TTS notification hook for Claude Code (PEP 723 standalone)"
    )
    parser.add_argument(
        "--voice",
        choices=list(VOICES.keys()),
        default="bf_isabella",
        help=f"Voice preset to use (default: bf_isabella). Available: {', '.join(VOICES.keys())}"
    )
    parser.add_argument(
        "--no-download",
        action="store_true",
        help="Skip model auto-download check (for offline use)"
    )
    args = parser.parse_args()

    # Ensure model files are present (unless --no-download)
    if not args.no_download:
        if not ensure_models():
            print("Failed to ensure model files are present", file=sys.stderr)
            sys.exit(1)

    # Verify models exist
    if not MODEL_PATH.exists() or not VOICES_PATH.exists():
        print(f"Error: Model files not found in {DEFAULT_MODEL_DIR}", file=sys.stderr)
        print(f"Expected files:", file=sys.stderr)
        print(f"  - {MODEL_PATH}", file=sys.stderr)
        print(f"  - {VOICES_PATH}", file=sys.stderr)
        sys.exit(1)

    try:
        # Read JSON input from stdin
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON input: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading input: {e}", file=sys.stderr)
        sys.exit(1)

    # Extract notification message
    message = input_data.get("message", "")
    title = input_data.get("title", "Claude Code")

    if not message:
        print("No message in notification", file=sys.stderr)
        sys.exit(1)

    # Prepare TTS text
    if title and title != "Claude Code":
        tts_text = f"{title}: {message}"
    else:
        tts_text = message

    tts_text = clean_notification_text(tts_text)

    # Get selected voice blend
    selected_voice = VOICES[args.voice]

    # Initialize Kokoro TTS
    try:
        kokoro = Kokoro(str(MODEL_PATH), str(VOICES_PATH))
    except Exception as e:
        print(f"Error initializing Kokoro: {e}", file=sys.stderr)
        sys.exit(1)

    # Parse voice (blend if needed)
    voice_input = parse_voice_blend(kokoro, selected_voice)

    # Generate audio
    try:
        samples, sample_rate = kokoro.create(
            text=tts_text,
            voice=voice_input,
            speed=1.0,
            lang="en-us"
        )
    except Exception as e:
        print(f"Error generating TTS: {e}", file=sys.stderr)
        sys.exit(1)

    # Play or save audio
    success = False
    if AUDIO_OUTPUT_METHOD == "speakers":
        success = play_to_speakers(samples, sample_rate)
    elif AUDIO_OUTPUT_METHOD == "file":
        success = save_to_file(samples, sample_rate)
    else:
        print(f"Invalid audio output method: {AUDIO_OUTPUT_METHOD}", file=sys.stderr)
        sys.exit(1)

    if success:
        # Return JSON output to indicate success
        output = {
            "continue": True,
            "suppressOutput": True  # Don't show this in transcript
        }
        print(json.dumps(output))
        sys.exit(0)
    else:
        print("Failed to generate TTS", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
