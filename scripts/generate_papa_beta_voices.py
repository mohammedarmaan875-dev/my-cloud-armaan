import json
import os
import sys
import urllib.error
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("Missing ELEVENLABS_API_KEY")

BASE = "https://api.elevenlabs.io"
OUT = "papa_beta_voices"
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


# Check subscription info safely (never prints API key)
sst, sres = call("GET", "/v1/user/subscription")
if sst == 200 and isinstance(sres, dict):
    print(
        f"Subscription: tier={sres.get('tier')} "
        f"used={sres.get('character_count')}/{sres.get('character_limit')}"
    )
else:
    print("Subscription check:", sst, str(sres)[:120])

# Distinct, original premade voices compatible with Free API tier (no 402 library error)
CHAR_VOICES = {
    "narrator": [
        ("Liam - Energetic Young Storyteller", "TX3LPaxmHKxFdv7VOQHJ"),
        ("Will - Warm Natural Storyteller", "bIHbv24MWmeRgasZH58o"),
        ("Eric - Youthful Conversational", "cjVigY5qzO86Huf0OWal"),
    ],
    "papa": [
        ("Brian - Deep Resonant Father", "nPczCjzI2devNBz1zQrb"),
        ("George - Bold Mature", "JBFqnCBsd6RMkjVDRZzb"),
        ("Daniel - Deep Serious", "onwK4e9ZLuTAKqWW03F9"),
    ],
    "mummy": [
        ("Matilda - Warm Indian Mom Vibe", "XrExE9yKIg1WjnnlVkGX"),
        ("Sarah - Calm Reassuring", "EXAVITQu4vr4xnSDxMaL"),
        ("Alice - Steady Clear", "Xb7hH8MSUJpSbSDYk0k2"),
    ],
    "bhai": [
        ("Chris - Cheeky Young Buddy", "iP95p4xoKVk53GoZ742B"),
        ("Charlie - Energetic Kid", "IKne3meq5aSn9XLyUdCD"),
        ("Laura - Expressive Playful", "FGY2WhTYpPnrIDTdsKH5"),
    ],
}

# User-requested exact ElevenLabs settings: Stability 38, Similarity 75, Style Exaggeration 65
USER_STABILITY = 0.38
USER_SIMILARITY = 0.75
USER_STYLE = 0.65

# Per-emotion speed tuning for multilingual_v2 fallback
SPEED_BY_MOOD = {
    "happy_fast": 1.12,
    "panic_fast": 1.18,
    "inner_scared": 0.96,
    "angry_low": 1.00,
    "papa_serious": 0.88,
    "papa_casual": 0.98,
    "mummy_calm": 0.96,
    "bhai_laugh": 1.08,
    "cta_fast": 1.10,
}

# Full original story script in natural Devanagari Hindi for authentic Indian cadence
LINES = [
    {
        "id": "01_s1_game_happy",
        "scene": 1,
        "char": "narrator",
        "mood": "happy_fast",
        "tts_v3": "[excited] भाइयों, उस दिन मैं एकदम मस्त गेम खेल रहा था... [laughs] लाइफ़ एकदम सेट थी!",
        "tts_v2": "भाइयों, उस दिन मैं एकदम मस्त गेम खेल रहा था... लाइफ़ एकदम सेट थी!",
    },
    {
        "id": "02_s1_papa_call",
        "scene": 1,
        "char": "papa",
        "mood": "papa_serious",
        "tts_v3": "[serious] बेटा... ज़रा इधर आना।",
        "tts_v2": "बेटा... ज़रा इधर आना।",
    },
    {
        "id": "03_s1_inner_khatam",
        "scene": 1,
        "char": "narrator",
        "mood": "inner_scared",
        "inner": True,
        "tts_v3": "[gasp] [whispering] [nervous] ख़त्म... आज तो गया मैं।",
        "tts_v2": "ख़त्म... आज तो गया मैं।",
    },
    {
        "id": "04_s2_flashback_fast",
        "scene": 2,
        "char": "narrator",
        "mood": "panic_fast",
        "tts_v3": "[panicked] दिमाग़ में सब घूमने लगा! कल रात दो बजे तक फ़ोन चलाया था, [gasp] रिपोर्ट कार्ड छुपाया था, भाई की चॉकलेट खाई थी!",
        "tts_v2": "दिमाग़ में सब घूमने लगा! कल रात दो बजे तक फ़ोन चलाया था, रिपोर्ट कार्ड छुपाया था, भाई की चॉकलेट खाई थी!",
    },
    {
        "id": "05_s2_zindagi_film",
        "scene": 2,
        "char": "narrator",
        "mood": "panic_fast",
        "tts_v3": "[nervous] एक पल में... पूरी ज़िंदगी की फ़िल्म चल गई मेरे आगे!",
        "tts_v2": "एक पल में पूरी ज़िंदगी की फ़िल्म चल गई मेरे आगे!",
    },
    {
        "id": "06_s2_bhai_laugh",
        "scene": 2,
        "char": "bhai",
        "mood": "bhai_laugh",
        "tts_v3": "[laughs] भैया, आज तो पिटोगे!",
        "tts_v2": "हा हा! भैया, आज तो पिटोगे!",
    },
    {
        "id": "07_s2_narrator_angry",
        "scene": 2,
        "char": "narrator",
        "mood": "angry_low",
        "tts_v3": "[angry] [whispering] तू चुप रह! तेरी वजह से ही होगा सब!",
        "tts_v2": "तू चुप रह! तेरी वजह से ही होगा सब!",
    },
    {
        "id": "08_s3_inner_faansi",
        "scene": 3,
        "char": "narrator",
        "mood": "inner_scared",
        "inner": True,
        "tts_v3": "[sighs] [whispering] हर क़दम पर लग रहा था... जैसे फाँसी पर जा रहा हूँ।",
        "tts_v2": "हर क़दम पर लग रहा था जैसे फाँसी पर जा रहा हूँ।",
    },
    {
        "id": "09_s3_corridor",
        "scene": 3,
        "char": "narrator",
        "mood": "inner_scared",
        "inner": True,
        "tts_v3": "[nervous] [whispering] घर का गलियारा... अचानक तीन किलोमीटर लंबा लग रहा था!",
        "tts_v2": "घर का गलियारा अचानक तीन किलोमीटर लंबा लग रहा था!",
    },
    {
        "id": "10_s3_mummy",
        "scene": 3,
        "char": "mummy",
        "mood": "mummy_calm",
        "tts_v3": "[calm] जा बेटा, पापा बुला रहे हैं।",
        "tts_v2": "जा बेटा, पापा बुला रहे हैं।",
    },
    {
        "id": "11_s3_inner_mummy",
        "scene": 3,
        "char": "narrator",
        "mood": "inner_scared",
        "inner": True,
        "tts_v3": "[whispering] [nervous] मम्मी... आप तो बचा लो कम से कम।",
        "tts_v2": "मम्मी... आप तो बचा लो कम से कम।",
    },
    {
        "id": "12_s4_papa_beta",
        "scene": 4,
        "char": "papa",
        "mood": "papa_serious",
        "tts_v3": "[serious] बेटा...",
        "tts_v2": "बेटा...",
    },
    {
        "id": "13_s4_narrator_confess",
        "scene": 4,
        "char": "narrator",
        "mood": "inner_scared",
        "tts_v3": "[gasp] [nervous] जी... जी पापा, ग़लती हो गई... आगे से नहीं होगा!",
        "tts_v2": "जी... जी पापा, ग़लती हो गई, आगे से नहीं होगा!",
    },
    {
        "id": "14_s4_papa_confused",
        "scene": 4,
        "char": "papa",
        "mood": "papa_casual",
        "tts_v3": "[confused] ग़लती? कौन सी ग़लती?",
        "tts_v2": "ग़लती? कौन सी ग़लती?",
    },
    {
        "id": "15_s5_papa_wifi",
        "scene": 5,
        "char": "papa",
        "mood": "papa_casual",
        "tts_v3": "[casual] ये फ़ोन में वाईफ़ाई नहीं चल रहा... ठीक कर दे।",
        "tts_v2": "ये फ़ोन में वाईफ़ाई नहीं चल रहा... ठीक कर दे।",
    },
    {
        "id": "16_s5_inner_bas",
        "scene": 5,
        "char": "narrator",
        "mood": "inner_scared",
        "inner": True,
        "tts_v3": "[sighs] [whispering] बस?... इतना डर इसके लिए था?",
        "tts_v2": "बस? इतना डर इसके लिए था?",
    },
    {
        "id": "17_s5_bhai_laugh_loud",
        "scene": 5,
        "char": "bhai",
        "mood": "bhai_laugh",
        "tts_v3": "[laughs] हा हा हा हा! [giggles] हा हा हा!",
        "tts_v2": "हा हा हा हा हा हा!",
    },
    {
        "id": "18_s5_bhai_number",
        "scene": 5,
        "char": "narrator",
        "mood": "happy_fast",
        "tts_v3": "[sighs] [sarcastic] छोटा भाई तो अलग ही मज़े ले रहा था... एक दिन तेरा भी नंबर आएगा!",
        "tts_v2": "छोटा भाई तो अलग ही मज़े ले रहा था... एक दिन तेरा भी नंबर आएगा!",
    },
    {
        "id": "19_s6_cta",
        "scene": 6,
        "char": "narrator",
        "mood": "cta_fast",
        "tts_v3": "[excited] भाइयों, पापा का बेटा इधर आना सुन के किसका दिल रुकता है? कमेंट करो!",
        "tts_v2": "भाइयों, पापा का बेटा इधर आना सुन के किसका दिल रुकता है? कमेंट करो!",
    },
]

# Probe eleven_v3 with exact user settings first, then with stability=0.0 (Creative)
v3_settings = None
probe_id = CHAR_VOICES["narrator"][0][1]
for label, cand_settings in [
    ("v3_exact_user", {"stability": USER_STABILITY, "similarity_boost": USER_SIMILARITY, "style": USER_STYLE}),
    ("v3_creative_0", {"stability": 0.0, "similarity_boost": USER_SIMILARITY}),
]:
    pst, pres = call(
        "POST",
        f"/v1/text-to-speech/{probe_id}?output_format=mp3_44100_128",
        {"text": "[excited] हम्म!", "model_id": "eleven_v3", "voice_settings": cand_settings},
        raw=True,
    )
    print(f"Probe {label}: {pst}", f"bytes={len(pres)}" if pst == 200 else str(pres)[:200])
    if pst == 200 and isinstance(pres, (bytes, bytearray)) and len(pres) > 500:
        v3_settings = cand_settings
        break

locked_voices = {}
manifest = []

for line in LINES:
    ch = line["char"]
    cands = [locked_voices[ch]] if ch in locked_voices else CHAR_VOICES[ch]
    ok = False
    for vname, vid in cands:
        attempts = []
        if v3_settings is not None:
            attempts.append(("eleven_v3", line["tts_v3"], v3_settings))
        # Exact user-requested settings on multilingual_v2 fallback
        attempts.append((
            "eleven_multilingual_v2",
            line["tts_v2"],
            {
                "stability": USER_STABILITY,
                "similarity_boost": USER_SIMILARITY,
                "style": USER_STYLE,
                "speed": SPEED_BY_MOOD.get(line["mood"], 1.0),
                "use_speaker_boost": True,
            },
        ))
        for model_id, text, settings in attempts:
            st, audio = call(
                "POST",
                f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                {"text": text, "model_id": model_id, "voice_settings": settings},
                raw=True,
            )
            print(f"TTS {line['id']} ({ch}/{vname}, {model_id}): {st}")
            if st == 200 and isinstance(audio, (bytes, bytearray)) and len(audio) > 800:
                locked_voices[ch] = (vname, vid)
                out_path = os.path.join(OUT, f"{line['id']}.mp3")
                with open(out_path, "wb") as f:
                    f.write(audio)
                manifest.append({
                    "id": line["id"],
                    "scene": line["scene"],
                    "char": ch,
                    "mood": line["mood"],
                    "inner": bool(line.get("inner", False)),
                    "voice_name": vname,
                    "voice_id": vid,
                    "model_id": model_id,
                    "settings": settings,
                    "bytes": len(audio),
                    "text": text,
                })
                ok = True
                break
            else:
                print("  err:", str(audio)[:200])
        if ok:
            break
    if not ok:
        sys.exit(f"Failed to generate line {line['id']}")

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"locked_voices": locked_voices, "lines": manifest}, f, ensure_ascii=False, indent=2)

print(f"SUCCESS: generated {len(manifest)}/{len(LINES)} lines")
print("LOCKED:", json.dumps({k: v[0] for k, v in locked_voices.items()}))
