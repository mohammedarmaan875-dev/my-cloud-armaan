import json
import os
import sys
import urllib.error
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("ELEVENLABS_API_KEY secret missing")

BASE = "https://api.elevenlabs.io"
OUT = "avengers_parody_voices"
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


# Distinct premade voices (Free API tier safe, no 402 library restrictions)
CHAR_VOICE_CANDIDATES = {
    "doom": [
        ("Brian - Deep Resonant Villain", "nPczCjzI2devNBz1zQrb"),
        ("Daniel - Deep Broadcaster", "onwK4e9ZLuTAKqWW03F9"),
    ],
    "thor": [
        ("Bill - Loud Confident Heavy", "pqHfZKP75CvOlQylNhV4"),
        ("George - Bold Booming", "JBFqnCBsd6RMkjVDRZzb"),
    ],
    "steve": [
        ("Adam - Bold Serious Hero", "pNInz6obpgDQGcFmaJgB"),
        ("George - Bold Mature", "JBFqnCBsd6RMkjVDRZzb"),
    ],
    "deadpool": [
        ("Liam - Fast Playful Sarcastic", "TX3LPaxmHKxFdv7VOQHJ"),
        ("Charlie - Energetic Cheeky", "IKne3meq5aSn9XLyUdCD"),
    ],
}

VOICE_SETTINGS_V2 = {
    "doom":     {"stability": 0.35, "similarity_boost": 0.82, "style": 0.78, "speed": 0.98, "use_speaker_boost": True},
    "thor":     {"stability": 0.28, "similarity_boost": 0.78, "style": 0.80, "speed": 1.06, "use_speaker_boost": True},
    "steve":    {"stability": 0.48, "similarity_boost": 0.80, "style": 0.58, "speed": 1.02, "use_speaker_boost": True},
    "deadpool": {"stability": 0.24, "similarity_boost": 0.76, "style": 0.88, "speed": 1.12, "use_speaker_boost": True},
}

LINES = [
    # SCENE 1 (0-10s): DOOM'S ENTRY
    {
        "id": "01_doom_entry",
        "char": "doom",
        "tts_v3": "[angry] मैं इस मल्टीवर्स का सबसे ख़तरनाक विलेन हूँ! आज तुम सबकी ज़िंदगी बर्बाद कर दूँगा!",
        "tts_v2": "मैं इस मल्टीवर्स का सबसे ख़तरनाक विलेन हूँ! आज तुम सबकी ज़िंदगी बर्बाद कर दूँगा!",
    },
    {
        "id": "02_thor_mock",
        "char": "thor",
        "tts_v3": "[laughs] भाई पहले अपना चेहरा तो ठीक करवा ले, चुड़ैल के डैमेज्ड हेलमेट!",
        "tts_v2": "भाई पहले अपना चेहरा तो ठीक करवा ले, चुड़ैल के डैमेज्ड हेलमेट!",
    },
    {
        "id": "03_doom_reply_thor",
        "char": "doom",
        "tts_v3": "[furious] साले बिजली के खंभे, तेरा हैमर तेरे दिमाग़ से ज़्यादा इंटेलिजेंट है!",
        "tts_v2": "साले बिजली के खंभे, तेरा हैमर तेरे दिमाग़ से ज़्यादा इंटेलिजेंट है!",
    },
    # SCENE 2 (10-20s): CAPTAIN AMERICA GETS ROASTED
    {
        "id": "04_steve_heroic",
        "char": "steve",
        "tts_v3": "[determined] अवेंजर्स कभी हार नहीं मानते!",
        "tts_v2": "अवेंजर्स कभी हार नहीं मानते!",
    },
    {
        "id": "05_doom_roast_steve",
        "char": "doom",
        "tts_v3": "[sarcastic] तू अस्सी साल आइस में पड़ा रहा और अब मोटिवेशनल स्पीकर बन रहा है, मादरचोद?",
        "tts_v2": "तू अस्सी साल आइस में पड़ा रहा और अब मोटिवेशनल स्पीकर बन रहा है, मादरचोद?",
    },
    {
        "id": "06_thor_laugh",
        "char": "thor",
        "tts_v3": "[laughs loudly] हाहाहाहाहा! अरे भाई, हाहाहाहा!",
        "tts_v2": "हा हा हा हा हा! अरे भाई, हा हा हा!",
    },
    {
        "id": "07_steve_girlfriend",
        "char": "steve",
        "tts_v3": "[embarrassed] कम से कम मेरी गर्लफ्रेंड तो है!",
        "tts_v2": "कम से कम मेरी गर्लफ्रेंड तो है!",
    },
    {
        "id": "08_doom_matrimonial",
        "char": "doom",
        "tts_v3": "[annoyed] अबे साले, मैं विलेन हूँ, मैट्रिमोनियल सर्विस नहीं!",
        "tts_v2": "अबे साले, मैं विलेन हूँ, मैट्रिमोनियल सर्विस नहीं!",
    },
    # SCENE 3 (20-33s): DEADPOOL ENTERS
    {
        "id": "09_deadpool_enter",
        "char": "deadpool",
        "tts_v3": "[excited] हेलो हैंडसम! तुम्हारा फ़ेस देखकर मेरा मास्क भी शर्मा गया!",
        "tts_v2": "हेलो हैंडसम! तुम्हारा फ़ेस देखकर मेरा मास्क भी शर्मा गया!",
    },
    {
        "id": "10_doom_who",
        "char": "doom",
        "tts_v3": "[annoyed] तू कौन है बे?",
        "tts_v2": "तू कौन है बे?",
    },
    {
        "id": "11_deadpool_therapist",
        "char": "deadpool",
        "tts_v3": "[sarcastic] मैं वो हूँ जिसे देखकर थेरेपिस्ट भी रेज़िग्नेशन दे देता है!",
        "tts_v2": "मैं वो हूँ जिसे देखकर थेरेपिस्ट भी रेज़िग्नेशन दे देता है!",
    },
    {
        "id": "12_doom_security",
        "char": "doom",
        "tts_v3": "[shouting] सिक्योरिटी! इस चूतिये को मल्टीवर्स से बाहर फेंको!",
        "tts_v2": "सिक्योरिटी! इस चूतिये को मल्टीवर्स से बाहर फेंको!",
    },
    # SCENE 4 (33-45s): DOOM LOSES HIS MIND
    {
        "id": "13_thor_fight",
        "char": "thor",
        "tts_v3": "[shouting] मैं मारूँगा!",
        "tts_v2": "मैं मारूँगा!",
    },
    {
        "id": "14_steve_fight",
        "char": "steve",
        "tts_v3": "[shouting] मैं शील्ड फेंकूँगा!",
        "tts_v2": "मैं शील्ड फेंकूँगा!",
    },
    {
        "id": "15_deadpool_fight",
        "char": "deadpool",
        "tts_v3": "[laughs] मैं इसकी शादी करवाऊँगा!",
        "tts_v2": "मैं इसकी शादी करवाऊँगा!",
    },
    {
        "id": "16_doom_explode",
        "char": "doom",
        "tts_v3": "[screaming] बीसी! मैं दुनिया ख़त्म करने आया हूँ, तुम्हारा फ़ैमिली ड्रामा देखने नहीं!",
        "tts_v2": "बीसी! मैं दुनिया ख़त्म करने आया हूँ, तुम्हारा फ़ैमिली ड्रामा देखने नहीं!",
    },
    # SCENE 5 (45-55s): FINAL PUNCHLINE
    {
        "id": "17_doom_finally",
        "char": "doom",
        "tts_v3": "[relieved] फ़ाइनली! अब मैं शांति से दुनिया ख़त्म कर सकता हूँ।",
        "tts_v2": "फ़ाइनली! अब मैं शांति से दुनिया ख़त्म कर सकता हूँ।",
    },
    {
        "id": "18_doom_final_scream",
        "char": "doom",
        "tts_v3": "[screaming] माँ चुदाओ तुम सब!",
        "tts_v2": "माँ चुदाओ तुम सब!",
    },
]

# Probe eleven_v3 on premade voice
probe_payload = {
    "text": "[angry] नमस्ते!",
    "model_id": "eleven_v3",
    "voice_settings": {"stability": 0.0, "similarity_boost": 0.80},
}
pst, pres = call("POST", "/v1/text-to-speech/nPczCjzI2devNBz1zQrb?output_format=mp3_44100_128", probe_payload, raw=True)
print("eleven_v3 probe:", pst, f"bytes={len(pres)}" if pst == 200 else str(pres)[:240])
if pst != 200:
    probe_payload["voice_settings"] = {"stability": 0.5, "similarity_boost": 0.80}
    pst, pres = call("POST", "/v1/text-to-speech/nPczCjzI2devNBz1zQrb?output_format=mp3_44100_128", probe_payload, raw=True)
    print("eleven_v3 probe (0.5):", pst, f"bytes={len(pres)}" if pst == 200 else str(pres)[:240])

MODELS = ["eleven_v3", "eleven_multilingual_v2"] if pst == 200 else ["eleven_multilingual_v2", "eleven_flash_v2_5"]
print("Model priority:", MODELS)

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
                        "stability": 0.0 if ch in ("deadpool", "thor") else 0.5,
                        "similarity_boost": 0.80,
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
            if st == 200 and isinstance(audio, (bytes, bytearray)) and len(audio) > 800:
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
                    "tts": line["tts_v3"] if model_id == "eleven_v3" else line["tts_v2"],
                })
                ok = True
                break
            else:
                err_txt = audio if isinstance(audio, str) else f"{len(audio)} bytes"
                print("  err:", err_txt[:240])
        if ok:
            break
    if not ok:
        sys.exit(f"Failed to generate line {line['id']} for {ch}")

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
