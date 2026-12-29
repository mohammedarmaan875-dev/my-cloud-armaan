import json
import os
import sys
import urllib.error
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("ELEVENLABS_API_KEY secret missing")

BASE = "https://api.elevenlabs.io"
OUT = "jhooth_pakdo_ep1_voices"
os.makedirs(OUT, exist_ok=True)


def call(method, path, body=None, raw=False):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        BASE + path,
        method=method,
        data=data,
        headers={
            "xi-api-key": KEY,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg" if raw else "application/json",
            "User-Agent": "Mozilla/5.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            payload = r.read()
            return r.status, (payload if raw else json.loads(payload or b"{}"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")[:500]


# Expressive distinct premade voices proven to work on this account with eleven_v3
CHAR_VOICE_CANDIDATES = {
    "narrator": [
        ("Will - Warm Natural Storyteller", "bIHbv24MWmeRgasZH58o"),
        ("Liam - Young Energetic", "TX3LPaxmHKxFdv7VOQHJ"),
    ],
    "dost": [
        ("Chris - Expressive Funny Buddy", "iP95p4xoKVk53GoZ742B"),
        ("Roger - Casual Comedy", "CwhRBWXzGAHq8TQ4Fs17"),
    ],
    "girlfriend": [
        ("Laura - Quirky Expressive Sassy", "FGY2WhTYpPnrIDTdsKH5"),
        ("Bella - Bright Warm Expressive", "hpp4J3VqNfWAUOO0d1Us"),
    ],
}

VOICE_SETTINGS_V2 = {
    "narrator":   {"stability": 0.30, "similarity_boost": 0.78, "style": 0.72, "speed": 1.06, "use_speaker_boost": True},
    "dost":       {"stability": 0.28, "similarity_boost": 0.76, "style": 0.78, "speed": 1.05, "use_speaker_boost": True},
    "girlfriend": {"stability": 0.30, "similarity_boost": 0.78, "style": 0.75, "speed": 1.04, "use_speaker_boost": True},
}

# Exact Jhooth Pakdo Episode 1 script in natural spoken Hindi (Devanagari) with eleven_v3 emotion cues
LINES = [
    {
        "id": "01_hook",
        "char": "narrator",
        "tts_v3": "[excited] तीन बात बोलूँगा, एक झूठ है! पकड़ लिया... तो तुम जीनियस!",
        "tts_v2": "तीन बात बोलूँगा, एक झूठ है! पकड़ लिया... तो तुम जीनियस!",
        "subtitle": "3 बात बोलूँगा, 1 झूठ है। पकड़ लिया तो तुम जीनियस!",
    },
    {
        "id": "02_baat1_honey",
        "char": "narrator",
        "tts_v3": "[curious] शहद कभी ख़राब नहीं होता... हज़ार साल पुराना शहद भी खा सकते हो!",
        "tts_v2": "शहद कभी ख़राब नहीं होता... हज़ार साल पुराना शहद भी खा सकते हो!",
        "subtitle": "शहद कभी ख़राब नहीं होता, हज़ार साल पुराना शहद भी खा सकते हो।",
    },
    {
        "id": "03_baat2_goldfish",
        "char": "narrator",
        "tts_v3": "[playful] गोल्डफ़िश की याद सिर्फ़ तीन सेकंड की होती है... इसीलिए वो गोल-गोल घूमती है!",
        "tts_v2": "गोल्डफ़िश की याद सिर्फ़ तीन सेकंड की होती है... इसीलिए वो गोल-गोल घूमती है!",
        "subtitle": "Goldfish की याद सिर्फ़ 3 सेकंड की होती है, इसीलिए वो गोल-गोल घूमती है।",
    },
    {
        "id": "04_baat3_octopus",
        "char": "narrator",
        "tts_v3": "[amazed] ऑक्टोपस के... तीन दिल होते हैं!",
        "tts_v2": "ऑक्टोपस के तीन दिल होते हैं!",
        "subtitle": "Octopus के 3 दिल होते हैं।",
    },
    {
        "id": "05_dost_confused",
        "char": "dost",
        "tts_v3": "[confused] भाई, तीनों सच लग रहे हैं... झूठ कौन सा है?",
        "tts_v2": "भाई, तीनों सच लग रहे हैं... झूठ कौन सा है?",
        "subtitle": "भाई, तीनों सच लग रहे हैं, झूठ कौन सा है?",
    },
    {
        "id": "06_gf_party",
        "char": "girlfriend",
        "tts_v3": "[teasing] जो ग़लत जवाब देगा... वो पार्टी देगा!",
        "tts_v2": "जो ग़लत जवाब देगा... वो पार्टी देगा!",
        "subtitle": "जो ग़लत जवाब देगा, वो पार्टी देगा!",
    },
    {
        "id": "07_end_cta",
        "char": "narrator",
        "tts_v3": "[excited] जवाब कमेंट में लिखो... एक, दो, या तीन! सही जवाब... कल वाली वीडियो में मिलेगा!",
        "tts_v2": "जवाब कमेंट में लिखो, एक, दो या तीन! सही जवाब कल वाली वीडियो में मिलेगा!",
        "subtitle": "जवाब कमेंट में लिखो: 1, 2 या 3। सही जवाब कल वाली वीडियो में मिलेगा!",
    },
]

# Optional natural laugh voice clip (plus ElevenLabs sound-generation attempts if available on plan)
LAUGH_CLIP = {
    "id": "sfx_laugh_gf",
    "char": "girlfriend",
    "tts_v3": "[laughs] हा हा हा! [giggles]",
    "tts_v2": "हा हा हा!",
}

# Check eleven_v3 availability quickly
pst, pres = call(
    "POST",
    "/v1/text-to-speech/bIHbv24MWmeRgasZH58o?output_format=mp3_44100_128",
    {"text": "[excited] नमस्ते!", "model_id": "eleven_v3", "voice_settings": {"stability": 0.0, "similarity_boost": 0.78}},
    raw=True,
)
print("eleven_v3 probe:", pst, f"bytes={len(pres)}" if pst == 200 else str(pres)[:240])
MODELS = ["eleven_v3", "eleven_multilingual_v2"] if pst == 200 else ["eleven_multilingual_v2"]

locked_voices = {}
results = []

for line in LINES:
    ch = line["char"]
    candidates = [locked_voices[ch]] if ch in locked_voices else CHAR_VOICE_CANDIDATES[ch]
    ok = False
    for vname, vid in candidates:
        for model_id in MODELS:
            if model_id == "eleven_v3":
                payload = {
                    "text": line["tts_v3"],
                    "model_id": "eleven_v3",
                    "voice_settings": {"stability": 0.0, "similarity_boost": 0.78},
                }
            else:
                payload = {
                    "text": line["tts_v2"],
                    "model_id": model_id,
                    "voice_settings": VOICE_SETTINGS_V2[ch],
                }
            st, audio = call("POST", f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", payload, raw=True)
            print(f"TTS {line['id']} ({ch}/{vname}, {model_id}): {st}")
            if st == 200 and isinstance(audio, (bytes, bytearray)) and len(audio) > 1000:
                locked_voices[ch] = (vname, vid)
                path = os.path.join(OUT, f"{line['id']}.mp3")
                with open(path, "wb") as f:
                    f.write(audio)
                results.append({
                    "id": line["id"],
                    "char": ch,
                    "voice_name": vname,
                    "voice_id": vid,
                    "model_id": model_id,
                    "bytes": len(audio),
                    "subtitle": line["subtitle"],
                    "tts": line["tts_v3"] if model_id == "eleven_v3" else line["tts_v2"],
                })
                ok = True
                break
            else:
                print("  err:", str(audio)[:220])
        if ok:
            break
    if not ok:
        sys.exit(f"Failed line {line['id']}")

# Try generating natural laugh SFX via ElevenLabs TTS acting tag
gf_name, gf_id = locked_voices["girlfriend"]
st, laudio = call(
    "POST",
    f"/v1/text-to-speech/{gf_id}?output_format=mp3_44100_128",
    {"text": LAUGH_CLIP["tts_v3"], "model_id": MODELS[0], "voice_settings": {"stability": 0.0, "similarity_boost": 0.78}},
    raw=True,
)
print("TTS sfx_laugh_gf:", st, len(laudio) if st == 200 else str(laudio)[:200])
if st == 200 and isinstance(laudio, (bytes, bytearray)) and len(laudio) > 800:
    with open(os.path.join(OUT, "sfx_laugh_gf.mp3"), "wb") as f:
        f.write(laudio)

# Try ElevenLabs sound-generation for Dong / Clock tick / Funny laugh (optional best-effort)
sfx_prompts = [
    ("el_sfx_dong.mp3", "Deep resonant dramatic game show brass gong dong bell hit, clean, short decay", 1.8),
    ("el_sfx_tick.mp3", "Crisp mechanical clock ticking tick tock tick tock game show countdown timer", 4.5),
    ("el_sfx_laugh.mp3", "Playful cartoon mischievous chuckling laughter trio, short funny", 1.8),
]
for fname, prompt, dur in sfx_prompts:
    st, data = call(
        "POST",
        "/v1/sound-generation",
        {"text": prompt, "duration_seconds": dur, "prompt_influence": 0.5},
        raw=True,
    )
    print(f"SFX {fname}: {st}", f"bytes={len(data)}" if st == 200 else str(data)[:180])
    if st == 200 and isinstance(data, (bytes, bytearray)) and len(data) > 1000:
        with open(os.path.join(OUT, fname), "wb") as f:
            f.write(data)

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"voices": {k: {"name": v[0], "id": v[1]} for k, v in locked_voices.items()}, "lines": results}, f, ensure_ascii=False, indent=2)

print(f"SUCCESS: generated {len(results)}/{len(LINES)} lines")
print("LOCKED:", json.dumps({k: v[0] for k, v in locked_voices.items()}, ensure_ascii=False))
