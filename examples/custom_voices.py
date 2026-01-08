"""
Custom Voice Blend Examples for Kokoro TTS Hook

This file shows example voice blend configurations that you can use
or adapt for your own custom voices.

To use a custom blend, you can:
1. Add it to the VOICES dictionary in kokoro_tts_hook.py
2. Or use it directly in the command line: --voice "bf_emma(0.7)+af_sarah(0.3)"
"""

# Example voice blend configurations
# Format: "voice1(weight1)+voice2(weight2)+..."

EXAMPLE_VOICES = {
    # Friendly and approachable voices
    "friendly_female": "af_bella(0.6)+bf_emma(0.4)",
    "friendly_male": "am_adam(0.5)+bm_daniel(0.5)",

    # Professional and authoritative
    "authoritative_male": "am_adam(0.7)+bm_lewis(0.3)",
    "authoritative_female": "bf_isabella(0.6)+af_nicole(0.4)",

    # Energetic and upbeat
    "energetic_female": "af_sarah(0.8)+bf_lily(0.2)",
    "energetic_male": "am_echo(0.7)+am_liam(0.3)",

    # Calm and soothing
    "calm_female": "bf_emma(0.8)+af_aoede(0.2)",
    "calm_male": "bm_daniel(0.7)+am_eric(0.3)",

    # Narrator / storytelling voices
    "storyteller_female": "bf_isabella(0.5)+af_bella(0.3)+bf_emma(0.2)",
    "storyteller_male": "bm_george(0.6)+am_adam(0.3)+bm_fable(0.1)",

    # Dramatic and expressive
    "dramatic_female": "af_nova(0.6)+bf_lily(0.4)",
    "dramatic_male": "am_onyx(0.7)+bm_fable(0.3)",

    # News anchor style
    "news_female": "af_nicole(0.7)+bf_isabella(0.3)",
    "news_male": "bm_lewis(0.6)+am_michael(0.4)",

    # Warm and welcoming
    "warm_female": "af_bella(0.5)+bf_emma(0.3)+af_sarah(0.2)",
    "warm_male": "am_adam(0.5)+bm_daniel(0.3)+am_liam(0.2)",

    # Clear and articulate (for technical content)
    "technical_female": "bf_isabella(0.8)+af_nicole(0.2)",
    "technical_male": "am_adam(0.7)+bm_lewis(0.3)",

    # Playful and fun
    "playful_female": "af_sky(0.6)+af_nova(0.4)",
    "playful_male": "am_puck(0.7)+am_echo(0.3)",
}

# Voice weight guidelines:
# - Weights typically range from 0.1 to 2.0
# - Higher weights emphasize that voice's characteristics more
# - Equal weights (e.g., 1.0 + 1.0) create balanced blends
# - Unequal weights (e.g., 0.8 + 0.2) favor the dominant voice
# - You can blend 2-5 voices (more voices = less distinct characteristics)

# Tips for creating natural-sounding blends:
# 1. Start with voices from the same language/accent for best results
# 2. Test with 2-3 voices before adding more
# 3. Use higher weights (0.5-1.0) for primary characteristics
# 4. Use lower weights (0.1-0.4) for subtle influences
# 5. Voices of the same gender typically blend better together
# 6. Experiment! Different combinations can create unique personalities

# Available voices by category:
AVAILABLE_VOICES = {
    "american_female": [
        "af_heart", "af_alloy", "af_aoede", "af_bella", "af_jessica",
        "af_kore", "af_nicole", "af_nova", "af_river", "af_sarah", "af_sky"
    ],
    "american_male": [
        "am_adam", "am_echo", "am_eric", "am_fenrir", "am_liam",
        "am_michael", "am_onyx", "am_puck", "am_santa"
    ],
    "british_female": [
        "bf_alice", "bf_emma", "bf_isabella", "bf_lily"
    ],
    "british_male": [
        "bm_daniel", "bm_fable", "bm_george", "bm_lewis"
    ],
    "japanese": [
        "jf_alpha", "jf_gongitsune", "jf_nezumi", "jf_tebukuro", "jm_kumo"
    ],
    "chinese": [
        "zf_xiaobei", "zf_xiaoni", "zf_xiaoxiao", "zf_xiaoyi",
        "zm_yunjian", "zm_yunxi", "zm_yunxia", "zm_yunyang"
    ],
    "spanish": [
        "ef_dora", "em_alex", "em_santa"
    ],
    "french": [
        "ff_siwis"
    ],
    "hindi": [
        "hf_alpha", "hf_beta", "hm_omega", "hm_psi"
    ],
    "italian": [
        "if_sara", "im_nicola"
    ],
    "portuguese": [
        "pf_dora", "pm_alex", "pm_santa"
    ]
}

# Example usage in settings.json:
SETTINGS_EXAMPLES = {
    "simple_hook": {
        "type": "notification",
        "matcher": "",
        "command": "~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice bf_isabella"
    },
    "custom_blend_inline": {
        "type": "notification",
        "matcher": "",
        "command": '~/.claude/hooks/utils/tts/kokoro_tts_hook.py --voice "af_bella(0.6)+bf_emma(0.4)"'
    },
    "event_specific": {
        "permission_prompt": "professional",
        "idle_prompt": "gentle_blend",
        "default": "bf_isabella"
    }
}

if __name__ == "__main__":
    print("Custom Voice Blend Examples for Kokoro TTS")
    print("=" * 50)
    print()
    print("Available example blends:")
    for name, blend in EXAMPLE_VOICES.items():
        print(f"  {name:30s} -> {blend}")
    print()
    print("To use these blends, add them to the VOICES dictionary in kokoro_tts_hook.py")
    print("or use them directly in the --voice parameter.")
