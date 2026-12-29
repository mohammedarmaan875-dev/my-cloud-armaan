import json
import os
import sys
import urllib.error
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("ELEVENLABS_API_KEY secret missing")

BASE = "https://api.elevenlabs.io"
OUT = "parody_voices"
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


# Direct premade voice IDs (works even when API key lacks voices_read permission)
CHAR_VOICE_CANDIDATES = {
    "salman": [
        ("Brian", "nPczCjzI2devNBz1zQrb"),
        ("George", "JBFqnCBsd6RMkjVDRZzb"),
        ("Adam", "pNInz6obpgDQGcFmaJgB"),
        ("Daniel", "onwK4e9ZLuTAKqWW03F9"),
    ],
    "mc_stan": [
        ("Callum", "N2lVS1w4EtoT3dr4eOWO"),
        ("Harry", "SOYHLrjzK2X1ezoPC6cr"),
        ("Charlie", "IKne3meq5aSn9XLyUdCD"),
        ("Adam", "pNInz6obpgDQGcFmaJgB"),
    ],
    "yung_dsa": [
        ("Liam", "TX3LPaxmHKxFdv7VOQHJ"),
        ("Will", "bIHbv24MWmeRgasZH58o"),
        ("Eric", "cjVigY5qzO86Huf0OWal"),
    ],
    "narrator": [
        ("Chris", "iP95p4xoKVk53GoZ742B"),
        ("Roger", "CwhRBWXzGAHq8TQ4Fs17"),
        ("Bill", "pqHfZKP75CvOlQylNhV4"),
    ],
    "dost": [
        ("Charlie", "IKne3meq5aSn9XLyUdCD"),
        ("Harry", "SOYHLrjzK2X1ezoPC6cr"),
        ("Roger", "CwhRBWXzGAHq8TQ4Fs17"),
        ("Eric", "cjVigY5qzO86Huf0OWal"),
    ],
    "girlfriend": [
        ("Jessica", "cgSgspJ2msm6clMCkdW9"),
        ("Laura", "FGY2WhTYpPnrIDTdsKH5"),
        ("Sarah", "EXAVITQu4vr4xnSDxMaL"),
        ("Lily", "pFZP5JQG7iQjIQuC4Bku"),
    ],
}

# Optional discovery if voices_read is available; dynamically choose 6 distinct voices from account!
st, my_res = call("GET", "/v1/voices")
print("optional /v1/voices status:", st)
if st == 200 and isinstance(my_res, dict):
    voices = my_res.get("voices", [])
    print(f"Discovered {len(voices)} account voices")
    for v in voices:
        labels = v.get("labels") or {}
        print(f"  - {v['voice_id']} | {v.get('name')} | {labels.get('gender')} | {labels.get('age')} | {labels.get('description')}")

    if voices:
        def _lbl(v, k):
            return str((v.get("labels") or {}).get(k, "")).lower()

        def _blob(v):
            return " ".join([
                str(v.get("name", "")).lower(),
                _lbl(v, "description"),
                _lbl(v, "age"),
                _lbl(v, "use_case"),
                _lbl(v, "accent"),
                str(v.get("description", "")).lower(),
            ])

        males = [v for v in voices if _lbl(v, "gender") == "male"] or voices[:]
        females = [v for v in voices if _lbl(v, "gender") == "female"] or voices[:]
        used = set()

        def _pick(pool, kws):
            for kw in kws:
                for v in pool:
                    if v["voice_id"] not in used and kw in _blob(v):
                        used.add(v["voice_id"])
                        return (v.get("name", "voice"), v["voice_id"])
            for v in pool:
                if v["voice_id"] not in used:
                    used.add(v["voice_id"])
                    return (v.get("name", "voice"), v["voice_id"])
            for v in voices:
                if v["voice_id"] not in used:
                    used.add(v["voice_id"])
                    return (v.get("name", "voice"), v["voice_id"])
            return (pool[0].get("name", "voice"), pool[0]["voice_id"])

        dyn = {
            "salman":     _pick(males, ["deep", "baritone", "authoritative", "middle", "broadcaster", "narrator", "brian", "george", "adam", "daniel"]),
            "mc_stan":    _pick(males, ["raspy", "gravelly", "husky", "intense", "street", "callum", "harry", "charlie"]),
            "yung_dsa":   _pick(males, ["young", "youthful", "energetic", "bright", "casual", "liam", "will", "eric"]),
            "narrator":   _pick(males, ["conversational", "warm", "friendly", "storyteller", "chris", "roger", "bill"]),
            "dost":       _pick(males, ["quirky", "funny", "animated", "excited", "casual", "young", "charlie", "harry", "roger"]),
            "girlfriend": _pick(females, ["playful", "young", "expressive", "bright", "jessica", "laura", "sarah", "lily", "alice"]),
        }
        print("Dynamically mapped character voices:", {k: v[0] for k, v in dyn.items()})
        for ch, pair in dyn.items():
            # Put dynamically discovered account voice first, followed by fallback list
            existing = [p for p in CHAR_VOICE_CANDIDATES[ch] if p[1] != pair[1]]
            CHAR_VOICE_CANDIDATES[ch] = [pair] + existing

VOICE_SETTINGS = {
    "narrator":   {"stability": 0.40, "similarity_boost": 0.72, "style": 0.50, "speed": 1.10, "use_speaker_boost": True},
    "salman":     {"stability": 0.48, "similarity_boost": 0.78, "style": 0.45, "speed": 0.96, "use_speaker_boost": True},
    "mc_stan":    {"stability": 0.34, "similarity_boost": 0.76, "style": 0.58, "speed": 1.05, "use_speaker_boost": True},
    "yung_dsa":   {"stability": 0.44, "similarity_boost": 0.75, "style": 0.48, "speed": 1.07, "use_speaker_boost": True},
    "dost":       {"stability": 0.32, "similarity_boost": 0.70, "style": 0.62, "speed": 1.12, "use_speaker_boost": True},
    "girlfriend": {"stability": 0.38, "similarity_boost": 0.75, "style": 0.58, "speed": 1.05, "use_speaker_boost": True},
}

# Exact dialogues written in Devanagari/Hinglish for crisp natural ElevenLabs Hindi pronunciation
# Censored word in line 06 is omitted before TTS and replaced with a crisp 1kHz censor beep during audio mix.
LINES = [
    {
        "id": "01_narrator_hook",
        "char": "narrator",
        "tts": "सलमान ने एक लाइन बोली, और एमसी स्टैन की ट्रॉफी... टॉयलेट तक पहुँच गई!",
    },
    {
        "id": "02_salman_comment",
        "char": "salman",
        "tts": "यंग डीएसए, तुमने तो एमसी स्टैन की वाट लगा दी!",
    },
    {
        "id": "03_stan_reply",
        "char": "mc_stan",
        "tts": "भाई, मेरा नाम लिया, तभी तो तेरा घर चल रहा है... समझा क्या?",
    },
    {
        "id": "04_dost_stop",
        "char": "dost",
        "tts": "अबे स्टैन रुक साला! ट्रॉफी फ़्लश मत कर दे, ये फ़ैन के वोट से मिली थी!",
    },
    {
        "id": "05_dsa_laxmi",
        "char": "yung_dsa",
        "tts": "लक्ष्मी ची रिस्पेक्ट! ट्रॉफी कंधे पर रहती है, टॉयलेट में नहीं!",
    },
    {
        "id": "06_dost_beep_after",
        "char": "dost",
        "tts": "ये रैप बीफ़ है, या बाथरूम का झगड़ा है?",
        "prepend_beep": True,
    },
    {
        "id": "07_stan_sadhu",
        "char": "mc_stan",
        "tts": "साधु को जादू मत सिखाओ! स्टैन का नाम लेरा, फिर चलरा घर तेरा!",
    },
    {
        "id": "08_gf_izzat",
        "char": "girlfriend",
        "tts": "तुम सब ट्रॉफी के लिए लड़ रहे हो... मेरी इज़्ज़त के लिए कब लड़ोगे?",
    },
    {
        "id": "09_narrator_sofa",
        "char": "narrator",
        "tts": "जान, ट्रॉफी की इज़्ज़त बाहर होती है, घर पर तो मेरी इज़्ज़त सोफ़े पर सोने से बची है!",
    },
    {
        "id": "10_dsa_respect",
        "char": "yung_dsa",
        "tts": "मैं रिस्पेक्ट देता हूँ, इसलिए जीता हूँ!",
    },
    {
        "id": "11_stan_trending",
        "char": "mc_stan",
        "tts": "और मैं रिस्पेक्ट टॉयलेट में डाल के भी ट्रेंडिंग हूँ!",
    },
    {
        "id": "12_narrator_outro",
        "char": "narrator",
        "tts": "तुम किस साइड हो, एमसी स्टैन या यंग डीएसए? कमेंट में लड़ो! पॉपकॉर्न साढ़े छह सौ का गया, बैंक ज़ीरो पॉइंट ज़ीरो ज़ीरो!",
    },
]

MODELS = ["eleven_multilingual_v2", "eleven_flash_v2_5", "eleven_v3"]

# Keep consistent voice per character across multiple lines once chosen
locked_voices = {}
results = []

for line in LINES:
    ch = line["char"]
    settings = VOICE_SETTINGS[ch]
    candidates = [locked_voices[ch]] if ch in locked_voices else CHAR_VOICE_CANDIDATES[ch]
    ok = False
    for vname, vid in candidates:
        for model_id in MODELS:
            # eleven_v3 may not accept all voice_settings keys on older versions; keep clean payload
            if model_id == "eleven_v3":
                payload = {
                    "text": line["tts"],
                    "model_id": model_id,
                    "voice_settings": {
                        "stability": settings["stability"],
                        "similarity_boost": settings["similarity_boost"],
                    },
                }
            else:
                payload = {
                    "text": line["tts"],
                    "model_id": model_id,
                    "voice_settings": settings,
                }
            st, audio = call(
                "POST",
                f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                payload,
                raw=True,
            )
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
                    "prepend_beep": line.get("prepend_beep", False),
                    "tts": line["tts"],
                })
                ok = True
                break
            else:
                err_txt = audio if isinstance(audio, str) else f"{len(audio)} bytes"
                print("  err:", err_txt)
                # If key itself is missing TTS permission or quota exhausted, fail fast
                if st == 401 and "missing_permissions" in err_txt and "text_to_speech" in err_txt:
                    sys.exit(f"API key missing text_to_speech permission: {err_txt}")
                if st == 401 and "quota_exceeded" in err_txt:
                    sys.exit(f"ElevenLabs quota exceeded: {err_txt}")
        if ok:
            break
    if not ok:
        sys.exit(f"Failed to generate line {line['id']} for character {ch}")

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(
        {
            "voices": {k: {"name": v[0], "id": v[1]} for k, v in locked_voices.items()},
            "lines": results,
        },
        f,
        ensure_ascii=False,
        indent=2,
    )

print(f"SUCCESS: generated {len(results)} / {len(LINES)} lines")
print("Locked voices:", {k: v[0] for k, v in locked_voices.items()})
