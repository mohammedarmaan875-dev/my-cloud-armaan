import json
import os
import sys
import urllib.error
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("Missing ELEVENLABS_API_KEY")

BASE = "https://api.elevenlabs.io"
OUT = "bird_interview_voices"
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


# Distinct premade voices compatible with ElevenLabs API (no library 402 error)
CHAR_VOICES = {
    "interviewer": [
        ("Brian - Deep Bossy", "nPczCjzI2devNBz1zQrb"),
        ("George - Bold Mature", "JBFqnCBsd6RMkjVDRZzb"),
    ],
    "narrator": [
        ("Liam - Energetic Young Storyteller", "TX3LPaxmHKxFdv7VOQHJ"),
        ("Will - Warm Natural Storyteller", "bIHbv24MWmeRgasZH58o"),
    ],
    "pigeon": [
        ("Bill - Round Friendly", "pqHfZKP75CvOlQylNhV4"),
        ("Roger - Casual Comedy", "CwhRBWXzGAHq8TQ4Fs17"),
    ],
    "parrot": [
        ("Laura - Quirky Sharp", "FGY2WhTYpPnrIDTdsKH5"),
        ("Bella - Bright Expressive", "hpp4J3VqNfWAUOO0d1Us"),
    ],
    "owl": [
        ("River - Calm Sleepy", "SAz9YHcvj6GT2YYXdXww"),
        ("Will - Warm Slow", "bIHbv24MWmeRgasZH58o"),
    ],
    "murgi": [
        ("Jessica - High Nervous", "cgSgspJ2msm6clMCkdW9"),
        ("Sarah - Clear Light", "EXAVITQu4vr4xnSDxMaL"),
    ],
    "penguin": [
        ("Charlie - Innocent Cute", "IKne3meq5aSn9XLyUdCD"),
        ("Chris - Cheeky Young", "iP95p4xoKVk53GoZ742B"),
    ],
    "baaz": [
        ("Daniel - Deep Heroic", "onwK4e9ZLuTAKqWW03F9"),
        ("Callum - Dramatic Baritone", "N2lVS1w4EtoT3dr4eOWO"),
    ],
}

# Exact user-requested voice settings for Narrator/Interviewer:
# Stability 38, Similarity 75, Style Exaggeration 65
USER_STABILITY = 0.38
USER_SIMILARITY = 0.75
USER_STYLE = 0.65

CHAR_SETTINGS_V3 = {
    "interviewer": {"stability": USER_STABILITY, "similarity_boost": USER_SIMILARITY, "style": USER_STYLE},
    "narrator":    {"stability": USER_STABILITY, "similarity_boost": USER_SIMILARITY, "style": USER_STYLE},
    "pigeon":      {"stability": 0.35, "similarity_boost": 0.75, "style": 0.65},
    "parrot":      {"stability": 0.30, "similarity_boost": 0.75, "style": 0.75},
    "owl":         {"stability": 0.45, "similarity_boost": 0.75, "style": 0.60},
    "murgi":       {"stability": 0.28, "similarity_boost": 0.75, "style": 0.75},
    "penguin":     {"stability": 0.32, "similarity_boost": 0.78, "style": 0.70},
    "baaz":        {"stability": 0.48, "similarity_boost": 0.80, "style": 0.68},
}

LINES = [
    # Scene 1: Hook + Pigeon
    {
        "id": "01_s1_int_intro",
        "scene": 1,
        "char": "interviewer",
        "tts_v3": "[serious] आज हम बर्ड्स को पंख देंगे। पहला कैंडिडेट... अंदर आओ!",
        "tts_v2": "आज हम बर्ड्स को पंख देंगे। पहला कैंडिडेट अंदर आओ!",
        "sub": "आज हम बर्ड्स को पंख देंगे। पहला कैंडिडेट अंदर आओ!",
    },
    {
        "id": "02_s1_int_q1",
        "scene": 1,
        "char": "interviewer",
        "tts_v3": "[curious] तुम्हें कितनी लंबी उड़ान चाहिए?",
        "tts_v2": "तुम्हें कितनी लंबी उड़ान चाहिए?",
        "sub": "तुम्हें कितनी लंबी उड़ान चाहिए?",
    },
    {
        "id": "03_s1_pigeon",
        "scene": 1,
        "char": "pigeon",
        "tts_v3": "[proud] सर बस... एक बड़ी बिल्डिंग तक। उससे ज़्यादा नहीं।",
        "tts_v2": "सर बस... एक बड़ी बिल्डिंग तक। उससे ज़्यादा नहीं।",
        "sub": "सर बस... एक बड़ी बिल्डिंग तक। उससे ज़्यादा नहीं।",
    },
    {
        "id": "04_s1_int_sel1",
        "scene": 1,
        "char": "interviewer",
        "tts_v3": "[pleased] बहुत बढ़िया! सिलेक्टेड।",
        "tts_v2": "बहुत बढ़िया, सिलेक्टेड।",
        "sub": "बहुत बढ़िया, सिलेक्टेड!",
    },
    # Scene 2: Parrot
    {
        "id": "05_s2_int_q2",
        "scene": 2,
        "char": "interviewer",
        "tts_v3": "[curious] तुम्हें कितनी लंबी उड़ान चाहिए?",
        "tts_v2": "तुम्हें कितनी लंबी उड़ान चाहिए?",
        "sub": "तुम्हें कितनी लंबी उड़ान चाहिए?",
    },
    {
        "id": "06_s2_parrot",
        "scene": 2,
        "char": "parrot",
        "tts_v3": "[excited] बिल्डिंग तक! बिल्डिंग तक! जितना पिजन को... उतना मुझे!",
        "tts_v2": "बिल्डिंग तक, बिल्डिंग तक! जितना पिजन को, उतना मुझे!",
        "sub": "बिल्डिंग तक, बिल्डिंग तक! जितना पिजन को, उतना मुझे!",
    },
    {
        "id": "07_s2_int_sel2",
        "scene": 2,
        "char": "interviewer",
        "tts_v3": "[sarcastic] कॉपी करना तो तुम्हें आता ही है। सिलेक्टेड।",
        "tts_v2": "कॉपी करना तो तुम्हें आता ही है। सिलेक्टेड।",
        "sub": "कॉपी करना तो तुम्हें आता ही है। सिलेक्टेड!",
    },
    # Scene 3: Owl
    {
        "id": "08_s3_int_q3",
        "scene": 3,
        "char": "interviewer",
        "tts_v3": "[curious] तुम्हें कितनी लंबी उड़ान चाहिए?",
        "tts_v2": "तुम्हें कितनी लंबी उड़ान चाहिए?",
        "sub": "तुम्हें कितनी लंबी उड़ान चाहिए?",
    },
    {
        "id": "09_s3_owl",
        "scene": 3,
        "char": "owl",
        "tts_v3": "[sighs] [sleepy] सर... दिन में मत उड़ाना... रात वाली शिफ़्ट दे दो। पेड़ तक ही काफ़ी है...",
        "tts_v2": "सर, दिन में मत उड़ाना, रात वाली शिफ़्ट दे दो। पेड़ तक ही काफ़ी है।",
        "sub": "सर दिन में मत उड़ाना, रात वाली शिफ़्ट दे दो। पेड़ तक ही काफ़ी है।",
    },
    {
        "id": "10_s3_int_sel3",
        "scene": 3,
        "char": "interviewer",
        "tts_v3": "[amused] नाइट शिफ़्ट वाला मिल गया। सिलेक्टेड।",
        "tts_v2": "नाइट शिफ़्ट वाला मिल गया। सिलेक्टेड।",
        "sub": "नाइट शिफ़्ट वाला मिल गया। सिलेक्टेड!",
    },
    # Scene 4: Murgi
    {
        "id": "11_s4_int_q4",
        "scene": 4,
        "char": "interviewer",
        "tts_v3": "[curious] तुम्हें कितनी लंबी उड़ान चाहिए?",
        "tts_v2": "तुम्हें कितनी लंबी उड़ान चाहिए?",
        "sub": "तुम्हें कितनी लंबी उड़ान चाहिए?",
    },
    {
        "id": "12_s4_murgi",
        "scene": 4,
        "char": "murgi",
        "tts_v3": "[nervous] सर... बस दीवार तक उड़ा दो! उससे ऊपर गई तो... गिर जाऊँगी!",
        "tts_v2": "सर बस दीवार तक उड़ा दो, उससे ऊपर गई तो गिर जाऊँगी!",
        "sub": "सर बस दीवार तक उड़ा दो, उससे ऊपर गई तो गिर जाऊँगी!",
    },
    {
        "id": "13_s4_int_sel4",
        "scene": 4,
        "char": "interviewer",
        "tts_v3": "[laughs] इतना कम? सिलेक्टेड!",
        "tts_v2": "इतना कम? सिलेक्टेड!",
        "sub": "इतना कम? सिलेक्टेड!",
    },
    # Scene 5: Penguin (FUNNIEST)
    {
        "id": "14_s5_int_q5",
        "scene": 5,
        "char": "interviewer",
        "tts_v3": "[confused] तुम तो उड़ ही नहीं सकते... तुम क्यों आए हो?",
        "tts_v2": "तुम तो उड़ ही नहीं सकते, तुम क्यों आए हो?",
        "sub": "तुम तो उड़ ही नहीं सकते, तुम क्यों आए हो?",
    },
    {
        "id": "15_s5_penguin",
        "scene": 5,
        "char": "penguin",
        "tts_v3": "[cheerful] सर, पंख मिल जाए तो फ़ोटो अच्छी आएगी। उड़ान नहीं चाहिए!",
        "tts_v2": "सर, पंख मिल जाए तो फ़ोटो अच्छी आएगी। उड़ान नहीं चाहिए।",
        "sub": "सर पंख मिल जाए तो फ़ोटो अच्छी आएगी। उड़ान नहीं चाहिए!",
    },
    {
        "id": "16_s5_int_laugh",
        "scene": 5,
        "char": "interviewer",
        "tts_v3": "[laughs] हा हा हा हा! [chuckles] हा हा हा!",
        "tts_v2": "हा हा हा हा हा हा!",
        "sub": "हा हा हा हा!",
    },
    # Scene 6: Baaz Eagle (TWIST)
    {
        "id": "17_s6_int_q6",
        "scene": 6,
        "char": "interviewer",
        "tts_v3": "[curious] तुम्हें कितनी लंबी उड़ान चाहिए?",
        "tts_v2": "तुम्हें कितनी लंबी उड़ान चाहिए?",
        "sub": "तुम्हें कितनी लंबी उड़ान चाहिए?",
    },
    {
        "id": "18_s6_baaz_sky",
        "scene": 6,
        "char": "baaz",
        "tts_v3": "[serious] पूरा आसमान।",
        "tts_v2": "पूरा आसमान।",
        "sub": "पूरा आसमान।",
    },
    {
        "id": "19_s6_int_shock",
        "scene": 6,
        "char": "interviewer",
        "tts_v3": "[surprised] पूरा आसमान?! बाक़ी सब तो बिल्डिंग तक माँग रहे हैं!",
        "tts_v2": "पूरा आसमान? बाक़ी सब तो बिल्डिंग तक माँग रहे हैं!",
        "sub": "पूरा आसमान? बाक़ी सब तो बिल्डिंग तक माँग रहे हैं!",
    },
    {
        "id": "20_s6_baaz_punch",
        "scene": 6,
        "char": "baaz",
        "tts_v3": "[serious] सर, माँगना ही है तो बड़ा माँगो। पंख छोटे माँगोगे... तो उड़ान भी छोटी मिलेगी।",
        "tts_v2": "सर, माँगना ही है तो बड़ा माँगो। पंख छोटे माँगोगे तो उड़ान भी छोटी मिलेगी।",
        "sub": "सर, माँगना ही है तो बड़ा माँगो। पंख छोटे माँगोगे तो उड़ान भी छोटी मिलेगी।",
    },
    # Scene 7: End Punch
    {
        "id": "21_s7_int_cond1",
        "scene": 7,
        "char": "interviewer",
        "tts_v3": "[serious] ठीक है... सबको पंख मिलेंगे। लेकिन एक शर्त है।",
        "tts_v2": "ठीक है, सबको पंख मिलेंगे। लेकिन एक शर्त है।",
        "sub": "ठीक है, सबको पंख मिलेंगे। लेकिन एक शर्त है!",
    },
    {
        "id": "22_s7_int_cond2",
        "scene": 7,
        "char": "interviewer",
        "tts_v3": "[serious] उड़ने से पहले मैनेजर से परमिशन लेनी पड़ेगी... और संडे को भी आना पड़ेगा!",
        "tts_v2": "उड़ने से पहले मैनेजर से परमिशन लेनी पड़ेगी, और संडे को भी आना पड़ेगा!",
        "sub": "उड़ने से पहले मैनेजर से परमिशन लेनी पड़ेगी, और संडे को भी आना पड़ेगा!",
    },
    {
        "id": "23_s7_penguin_end",
        "scene": 7,
        "char": "penguin",
        "tts_v3": "[whispering] सर... मैं तो पहले ही नहीं उड़ता था। मैं बच गया।",
        "tts_v2": "सर मैं तो पहले ही नहीं उड़ता था, मैं बच गया।",
        "sub": "सर मैं तो पहले ही नहीं उड़ता था, मैं बच गया!",
    },
    {
        "id": "24_s7_narrator_cta",
        "scene": 7,
        "char": "narrator",
        "tts_v3": "[excited] तुम कौन से बर्ड हो... बिल्डिंग वाले, या आसमान वाले? कमेंट करो!",
        "tts_v2": "तुम कौन से बर्ड हो, बिल्डिंग वाले या आसमान वाले? कमेंट करो!",
        "sub": "तुम कौन से बर्ड हो, बिल्डिंग वाले या आसमान वाले? कमेंट करो!",
    },
]

# Probe eleven_v3 with exact user settings
use_v3 = False
probe_id = CHAR_VOICES["interviewer"][0][1]
pst, pres = call(
    "POST",
    f"/v1/text-to-speech/{probe_id}?output_format=mp3_44100_128",
    {
        "text": "[serious] हम्म!",
        "model_id": "eleven_v3",
        "voice_settings": CHAR_SETTINGS_V3["interviewer"],
    },
    raw=True,
)
print(f"Probe eleven_v3: {pst}", f"bytes={len(pres)}" if pst == 200 else str(pres)[:200])
if pst == 200 and isinstance(pres, (bytes, bytearray)) and len(pres) > 500:
    use_v3 = True

locked_voices = {}
manifest = []

for line in LINES:
    ch = line["char"]
    cands = [locked_voices[ch]] if ch in locked_voices else CHAR_VOICES[ch]
    ok = False
    for vname, vid in cands:
        attempts = []
        if use_v3:
            attempts.append(("eleven_v3", line["tts_v3"], CHAR_SETTINGS_V3[ch]))
        attempts.append((
            "eleven_multilingual_v2",
            line["tts_v2"],
            {
                "stability": CHAR_SETTINGS_V3[ch]["stability"],
                "similarity_boost": CHAR_SETTINGS_V3[ch]["similarity_boost"],
                "style": CHAR_SETTINGS_V3[ch]["style"],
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
                    "voice_name": vname,
                    "voice_id": vid,
                    "model_id": model_id,
                    "settings": settings,
                    "bytes": len(audio),
                    "sub": line["sub"],
                    "text": text,
                })
                ok = True
                break
            else:
                print("  err:", str(audio)[:220])
        if ok:
            break
    if not ok:
        sys.exit(f"Failed to generate line {line['id']}")

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"locked_voices": locked_voices, "lines": manifest}, f, ensure_ascii=False, indent=2)

print(f"SUCCESS: generated {len(manifest)}/{len(LINES)} lines")
print("LOCKED:", json.dumps({k: v[0] for k, v in locked_voices.items()}, ensure_ascii=False))
