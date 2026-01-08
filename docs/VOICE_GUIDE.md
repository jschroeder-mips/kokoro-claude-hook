# Voice Guide - Kokoro TTS Hook

Complete reference for all 54 available voices and voice blending techniques.

## Table of Contents

- [Available Voices](#available-voices)
- [Voice Naming Convention](#voice-naming-convention)
- [Voice Blending](#voice-blending)
- [Blending Tips](#blending-tips)
- [Example Blends](#example-blends)
- [Language-Specific Notes](#language-specific-notes)

## Available Voices

### American English (20 voices)

**Female Voices:**
- `af_heart` - Warm, friendly
- `af_alloy` - Neutral, professional
- `af_aoede` - Soft, gentle
- `af_bella` - Clear, articulate
- `af_jessica` - Energetic, bright
- `af_kore` - Calm, soothing
- `af_nicole` - Professional, news-anchor style
- `af_nova` - Dynamic, expressive
- `af_river` - Natural, conversational
- `af_sarah` - Friendly, approachable
- `af_sky` - Light, airy

**Male Voices:**
- `am_adam` - Neutral, versatile
- `am_echo` - Deep, resonant
- `am_eric` - Clear, professional
- `am_fenrir` - Strong, authoritative
- `am_liam` - Friendly, casual
- `am_michael` - Mature, reliable
- `am_onyx` - Deep, dramatic
- `am_puck` - Playful, energetic
- `am_santa` - Warm, jolly

### British English (8 voices)

**Female Voices:**
- `bf_alice` - Gentle, refined
- `bf_emma` - Professional, clear
- `bf_isabella` - Articulate, authoritative
- `bf_lily` - Light, pleasant

**Male Voices:**
- `bm_daniel` - Calm, reassuring
- `bm_fable` - Narrative, storytelling
- `bm_george` - Deep, authoritative
- `bm_lewis` - Professional, news-style

### Japanese (5 voices)

**Female Voices:**
- `jf_alpha` - Standard female
- `jf_gongitsune` - Character voice
- `jf_nezumi` - Character voice
- `jf_tebukuro` - Character voice

**Male Voices:**
- `jm_kumo` - Standard male

### Mandarin Chinese (8 voices)

**Female Voices:**
- `zf_xiaobei` - Young female
- `zf_xiaoni` - Gentle female
- `zf_xiaoxiao` - Bright female
- `zf_xiaoyi` - Professional female

**Male Voices:**
- `zm_yunjian` - Young male
- `zm_yunxi` - Gentle male
- `zm_yunxia` - Mature male
- `zm_yunyang` - Professional male

### Spanish (3 voices)

**Female Voices:**
- `ef_dora` - Standard female

**Male Voices:**
- `em_alex` - Standard male
- `em_santa` - Warm male

### French (1 voice)

**Female Voices:**
- `ff_siwis` - Standard female

### Hindi (4 voices)

**Female Voices:**
- `hf_alpha` - Standard female
- `hf_beta` - Alternative female

**Male Voices:**
- `hm_omega` - Standard male
- `hm_psi` - Alternative male

### Italian (2 voices)

**Female Voices:**
- `if_sara` - Standard female

**Male Voices:**
- `im_nicola` - Standard male

### Brazilian Portuguese (3 voices)

**Female Voices:**
- `pf_dora` - Standard female

**Male Voices:**
- `pm_alex` - Standard male
- `pm_santa` - Warm male

## Voice Naming Convention

Voice names follow this pattern:
```
<language><gender>_<name>
```

**Language Prefixes:**
- `af` / `am` - American English (female/male)
- `bf` / `bm` - British English (female/male)
- `jf` / `jm` - Japanese (female/male)
- `zf` / `zm` - Mandarin Chinese (female/male)
- `ef` / `em` - Spanish (female/male)
- `ff` / `fm` - French (female/male)
- `hf` / `hm` - Hindi (female/male)
- `if` / `im` - Italian (female/male)
- `pf` / `pm` - Portuguese (female/male)

## Voice Blending

Voice blending creates custom voice characteristics by combining multiple voice embeddings using weighted averaging.

### Basic Syntax

```
"voice1(weight1)+voice2(weight2)+voice3(weight3)"
```

### How Blending Works

1. Each voice has a unique embedding (numeric representation)
2. Embeddings are multiplied by their weights
3. Weighted embeddings are summed
4. Result is normalized by total weight

Mathematical representation:
```
blend = (voice1*w1 + voice2*w2 + voice3*w3) / (w1 + w2 + w3)
```

### Weight Guidelines

| Weight Range | Effect | Use Case |
|--------------|--------|----------|
| 0.1 - 0.3 | Subtle influence | Add slight characteristics |
| 0.4 - 0.6 | Moderate influence | Balanced blend component |
| 0.7 - 1.0 | Strong influence | Primary voice characteristic |
| 1.1 - 2.0 | Dominant influence | Emphasize specific traits |

### Examples

**Equal Blend** (balanced 50/50):
```
"bf_emma(1.0)+af_sarah(1.0)"
```

**Weighted Blend** (70/30):
```
"bf_emma(0.7)+af_sarah(0.3)"
```

**Multi-Voice Blend**:
```
"bf_isabella(1.5)+bm_george(1.0)+af_bella(0.5)"
```

## Blending Tips

### Best Practices

1. **Same Language First**: Blend voices from the same language/accent
   - ✅ Good: `bf_emma(0.7)+bf_isabella(0.3)`
   - ⚠️ Okay: `bf_emma(0.7)+af_sarah(0.3)`
   - ❌ Poor: `bf_emma(0.7)+jf_alpha(0.3)`

2. **Start Small**: Begin with 2-3 voices
   - Too many voices can create muddy characteristics
   - Test each addition to hear the effect

3. **Same Gender**: Voices of the same gender typically blend better
   - ✅ Good: `af_bella(0.6)+af_sarah(0.4)`
   - ⚠️ Okay: `af_bella(0.5)+am_adam(0.5)` (can create interesting effects)

4. **Test Incrementally**: Adjust weights gradually
   ```
   Start:  "bf_emma(1.0)+af_sarah(0.5)"
   Adjust: "bf_emma(0.8)+af_sarah(0.5)"
   Refine: "bf_emma(0.7)+af_sarah(0.3)"
   ```

5. **Consider Purpose**: Match blend to use case
   - Professional: Clear, articulate voices
   - Friendly: Warm, approachable voices
   - Narrator: Expressive, storytelling voices

### Common Blend Types

**Professional & Clear:**
```
"bf_isabella(0.8)+af_nicole(0.2)"
"bm_lewis(0.7)+am_adam(0.3)"
```

**Friendly & Approachable:**
```
"af_bella(0.6)+bf_emma(0.4)"
"am_adam(0.5)+am_liam(0.5)"
```

**Authoritative:**
```
"bm_george(0.8)+am_onyx(0.2)"
"bf_isabella(0.7)+af_nicole(0.3)"
```

**Calm & Soothing:**
```
"bf_emma(0.8)+af_aoede(0.2)"
"bm_daniel(0.7)+am_eric(0.3)"
```

**Energetic:**
```
"af_nova(0.7)+af_sarah(0.3)"
"am_puck(0.6)+am_echo(0.4)"
```

## Example Blends

### Storytelling / Narrator

**Classic Narrator** (British, authoritative):
```
"bm_george(0.8)+bf_alice(0.2)"
```

**Dramatic Storyteller** (expressive):
```
"am_onyx(0.6)+bm_fable(0.4)"
```

**Gentle Narrator** (soothing):
```
"bf_emma(0.7)+af_aoede(0.3)"
```

### Professional / Business

**News Anchor Female**:
```
"af_nicole(0.7)+bf_isabella(0.3)"
```

**News Anchor Male**:
```
"bm_lewis(0.6)+am_michael(0.4)"
```

**Corporate Professional**:
```
"am_adam(0.7)+bm_lewis(0.3)"
```

### Technical / Educational

**Clear Instructor Female**:
```
"bf_isabella(0.8)+af_alloy(0.2)"
```

**Clear Instructor Male**:
```
"am_adam(0.7)+bm_lewis(0.3)"
```

### Character / Creative

**Playful Character**:
```
"af_sky(0.6)+af_nova(0.4)"
```

**Mysterious Character**:
```
"am_onyx(0.8)+bm_fable(0.2)"
```

**Warm Host**:
```
"af_sarah(0.6)+af_bella(0.4)"
```

## Language-Specific Notes

### English (American vs British)

- **American English**: Generally more casual, varied intonation
- **British English**: More formal, precise articulation
- **Mixing**: Can create interesting mid-Atlantic accents
  - `bf_emma(0.5)+af_sarah(0.5)` - Neutral, international sound

### Japanese

- Japanese voices work best with Japanese text
- Blending Japanese voices can create character variations
- Mix with caution when using with English text

### Chinese (Mandarin)

- Mandarin voices optimized for tonal pronunciation
- Blend within language for consistent tone accuracy
- Use with Mandarin text for best results

### Multi-Language Blends

Generally not recommended, but can work for:
- Creating unique character voices
- International/multicultural contexts
- Experimental effects

**Example** (use cautiously):
```
"af_bella(0.8)+jf_alpha(0.2)"  # Slight exotic quality
```

## Creating Your Own Presets

To add custom voice presets to the hook:

1. Edit `kokoro_tts_hook.py`
2. Add to the `VOICES` dictionary:

```python
VOICES = {
    "bf_isabella": "bf_isabella",
    "my_narrator": "bm_george(0.8)+bf_alice(0.2)",
    "my_friendly": "af_bella(0.6)+bf_emma(0.4)",
    # ... your custom blends
}
```

3. Use in command line:
```bash
--voice my_narrator
```

Or use directly without editing the script:
```bash
--voice "bm_george(0.8)+bf_alice(0.2)"
```

## Testing Voices

To test different voices and blends:

```bash
# Test single voice
echo '{"message":"Testing voice","title":"Test"}' | uv run kokoro_tts_hook.py --voice bf_isabella

# Test blend
echo '{"message":"Testing voice blend","title":"Test"}' | uv run kokoro_tts_hook.py --voice "bf_emma(0.7)+af_sarah(0.3)"
```

## Voice Selection Flowchart

```
Purpose: Notifications
├── Professional/Business
│   ├── Female: bf_isabella, af_nicole
│   └── Male: bm_lewis, am_adam
├── Friendly/Casual
│   ├── Female: af_bella, bf_emma
│   └── Male: am_adam, am_liam
├── Narrator/Storytelling
│   ├── Female: bf_emma, af_aoede
│   └── Male: bm_george, bm_fable
└── Energetic/Upbeat
    ├── Female: af_nova, af_sarah
    └── Male: am_puck, am_echo
```

## Further Resources

- See `examples/custom_voices.py` for more blend examples
- Test voices with the hook's test command
- Experiment! The best blend depends on your personal preference

---

**Pro Tip**: Keep a notebook of your favorite blends with notes on their characteristics. What sounds professional to one person might sound different to another!
