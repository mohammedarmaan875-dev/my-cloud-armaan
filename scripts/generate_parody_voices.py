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


# Smoothest, most natural premade voices available on Free API tier (no 402 library restriction)
# Chosen for warmth, natural cadence, and distinct personalities across all 6 characters.
CHAR_VOICE_CANDIDATES = {
    "narrator": [
        ("Will - Warm Natural Storyteller", "bIHbv24MWmeRgasZH58o"),
        ("Chris - Charming Conversational", "iP95p4xoKVk53GoZ742B"),
        ("Roger - Laid-Back Casual", "CwhRBWXzGAHq8TQ4Fs17"),
    ],
    "salman": [
        ("Brian - Deep Resonant Host", "nPczCjzI2devNBz1zQrb"),
        ("George - Warm Bold Storyteller", "JBFqnCBsd6RMkjVDRZzb"),
        ("Daniel - Deep Broadcaster", "onwK4e9ZLuTAKqWW03F9"),
    ],
    "mc_stan": [
        ("Adam - Bold Dominant Rap", "pNInz6obpgDQGcFmaJgB"),
        ("Bill - Confident Heavy", "pqHfZKP75CvOlQylNhV4"),
        ("Charlie - Energetic Confident", "IKne3meq5aSn9XLyUdCD"),
    ],
    "yung_dsa": [
        ("Eric - Smooth Youthful", "cjVigY5qzO86Huf0OWal"),
        ("Liam - Young Energetic", "TX3LPaxmHKxFdv7VOQHJ"),
        ("Will - Relaxed Optimist", "bIHbv24MWmeRgasZH58o"),
    ],
    "dost": [
        ("Chris - Expressive Funny Buddy", "iP95p4xoKVk53GoZ742B"),
        ("Roger - Casual Comedy", "CwhRBWXzGAHq8TQ4Fs17"),
        ("Charlie - Energetic", "IKne3meq5aSn9XLyUdCD"),
    ],
    "girlfriend": [
        ("Laura - Quirky Expressive Sassy", "FGY2WhTYpPnrIDTdsKH5"),
        ("Bella - Bright Warm Expressive", "hpp4J3VqNfWAUOO0d1Us"),
        ("Sarah - Confident Reassuring", "EXAVITQu4vr4xnSDxMaL"),
    ],
}

# Expressive non-robotic settings for multilingual_v2 fallback
VOICE_SETTINGS_V2 = {
    "narrator":   {"stability": 0.32, "similarity_boost": 0.78, "style": 0.70, "speed": 1.07, "use_speaker_boost": True},
    "salman":     {"stability": 0.40, "similarity_boost": 0.80, "style": 0.62, "speed": 0.96, "use_speaker_boost": True},
    "mc_stan":    {"stability": 0.28, "similarity_boost": 0.78, "style": 0.76, "speed": 1.03, "use_speaker_boost": True},
    "yung_dsa":   {"stability": 0.34, "similarity_boost": 0.78, "style": 0.66, "speed": 1.06, "use_speaker_boost": True},
    "dost":       {"stability": 0.26, "similarity_boost": 0.74, "style": 0.80, "speed": 1.11, "use_speaker_boost": True},
    "girlfriend": {"stability": 0.32, "similarity_boost": 0.78, "style": 0.74, "speed": 1.04, "use_speaker_boost": True},
}

# Natural spoken Devanagari Hindi with expressive emotion cues for eleven_v3 (non-robotic!)
# Line 06 omits censored word before TTS; crisp 1kHz censor beep is prepended during audio mix.
LINES = [
    {
        "id": "01_narrator_hook",
        "char": "narrator",
        "tts_v3": "[excited] सलमान ने बस एक लाइन बोली... और एमसी स्टैन की ट्रॉफी, सीधे टॉयलेट तक पहुँच गई!",
        "tts_v2": "सलमान ने बस एक लाइन बोली... और एमसी स्टैन की ट्रॉफी, सीधे टॉयलेट तक पहुँच गई!",
    },
    {
        "id": "02_salman_comment",
        "char": "salman",
        "tts_v3": "[chuckles] यंग डीएसए! तुमने तो एमसी स्टैन की... वाट लगा दी!",
        "tts_v2": "यंग डीएसए! तुमने तो एमसी स्टैन की... वाट लगा दी!",
    },
    {
        "id": "03_stan_reply",
        "char": "mc_stan",
        "tts_v3": "[sarcastic] भाई, मेरा नाम लिया... तभी तो तेरा घर चल रहा है, समझा क्या?",
        "tts_v2": "भाई! मेरा नाम लिया... तभी तो तेरा घर चल रहा है, समझा क्या?",
    },
    {
        "id": "04_dost_stop",
        "char": "dost",
        "tts_v3": "[panicked] अबे स्टैन रुक साला! ट्रॉफी फ़्लश मत कर दे यार, ये फ़ैन के वोट से मिली थी!",
        "tts_v2": "अबे स्टैन रुक साला! ट्रॉफी फ़्लश मत कर दे यार, ये फ़ैन के वोट से मिली थी!",
    },
    {
        "id": "05_dsa_laxmi",
        "char": "yung_dsa",
        "tts_v3": "[confident] लक्ष्मी ची रिस्पेक्ट! ट्रॉफी कंधे पर रहती है... टॉयलेट में नहीं!",
        "tts_v2": "लक्ष्मी ची रिस्पेक्ट! ट्रॉफी कंधे पर रहती है... टॉयलेट में नहीं!",
    },
    {
        "id": "06_dost_beep_after",
        "char": "dost",
        "tts_v3": "[laughs] ये रैप बीफ़ है, या बाथरूम का झगड़ा है?",
        "tts_v2": "ये रैप बीफ़ है... या बाथरूम का झगड़ा है?",
        "prepend_beep": True,
    },
    {
        "id": "07_stan_sadhu",
        "char": "mc_stan",
        "tts_v3": "[confident] साधु को जादू मत सिखाओ! स्टैन का नाम लेरा, फिर चलरा घर तेरा!",
        "tts_v2": "साधु को जादू मत सिखाओ! स्टैन का नाम लेरा... फिर चलरा घर तेरा!",
    },
    {
        "id": "08_gf_izzat",
        "char": "girlfriend",
        "tts_v3": "[annoyed] तुम सब ट्रॉफी के लिए लड़ रहे हो... मेरी इज़्ज़त के लिए कब लड़ोगे?",
        "tts_v2": "तुम सब ट्रॉफी के लिए लड़ रहे हो... मेरी इज़्ज़त के लिए कब लड़ोगे?",
    },
    {
        "id": "09_narrator_sofa",
        "char": "narrator",
        "tts_v3": "[nervous] जान, ट्रॉफी की इज़्ज़त बाहर होती है... घर पर तो मेरी इज़्ज़त सोफ़े पर सोने से बची है!",
        "tts_v2": "जान, ट्रॉफी की इज़्ज़त बाहर होती है... घर पर तो मेरी इज़्ज़त सोफ़े पर सोने से बची है!",
    },
    {
        "id": "10_dsa_respect",
        "char": "yung_dsa",
        "tts_v3": "[proud] मैं रिस्पेक्ट देता हूँ, इसलिए जीता हूँ!",
        "tts_v2": "मैं रिस्पेक्ट देता हूँ... इसलिए जीता हूँ!",
    },
    {
        "id": "11_stan_trending",
        "char": "mc_stan",
        "tts_v3": "[chuckles] और मैं रिस्पेक्ट टॉयलेट में डाल के भी... ट्रेंडिंग हूँ!",
        "tts_v2": "और मैं रिस्पेक्ट टॉयलेट में डाल के भी... ट्रेंडिंग हूँ!",
    },
    {
        "id": "12_narrator_outro",
        "char": "narrator",
        "tts_v3": "[excited] तुम किस साइड हो, एमसी स्टैन या यंग डीएसए? कमेंट में लड़ो! [laughs] पॉपकॉर्न साढ़े छह सौ का गया, बैंक ज़ीरो पॉइंट ज़ीरो ज़ीरो!",
        "tts_v2": "तुम किस साइड हो, एमसी स्टैन या यंग डीएसए? कमेंट में लड़ो! पॉपकॉर्न साढ़े छह सौ का गया... और बैंक, ज़ीरो पॉइंट ज़ीरो ज़ीरो!",
    },
]

# Probe whether eleven_v3 works on premade voice (Will)
probe_payload = {
    "text": "[excited] नमस्ते!",
    "model_id": "eleven_v3",
    "voice_settings": {"stability": 0.0, "similarity_boost": 0.78},
}
pst, pres = call("POST", "/v1/text-to-speech/bIHbv24MWmeRgasZH58o?output_format=mp3_44100_128", probe_payload, raw=True)
print("eleven_v3 premade probe:", pst, f"bytes={len(pres)}" if pst == 200 else str(pres)[:260])

# Also test eleven_v3 with stability=0.5 in case 0.0 isn't accepted on some endpoints
if pst != 200:
    probe_payload["voice_settings"] = {"stability": 0.5, "similarity_boost": 0.78}
    pst, pres = call("POST", "/v1/text-to-speech/bIHbv24MWmeRgasZH58o?output_format=mp3_44100_128", probe_payload, raw=True)
    print("eleven_v3 premade probe (0.5):", pst, f"bytes={len(pres)}" if pst == 200 else str(pres)[:260])

MODELS = ["eleven_v3", "eleven_multilingual_v2"] if pst == 200 else ["eleven_multilingual_v2", "eleven_flash_v2_5"]
print("Selected model priority:", MODELS)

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
                    "voice_settings": {
                        "stability": 0.0 if ch in ("dost", "mc_stan", "narrator", "girlfriend") else 0.5,
                        "similarity_boost": 0.78,
                    },
                }
            else:
                payload = {
                    "text": line["tts_v2"],
                    "model_id": model_id,
                    "voice_settings": VOICE_SETTINGS_V2[ch],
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
                    "tts": line["tts_v3"] if model_id == "eleven_v3" else line["tts_v2"],
                })
                ok = True
                break
            else:
                err_txt = audio if isinstance(audio, str) else f"{len(audio)} bytes"
                print("  err:", err_txt[:220])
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
print("LOCKED VOICES:", json.dumps({k: v[0] for k, v in locked_voices.items()}, ensure_ascii=False))
