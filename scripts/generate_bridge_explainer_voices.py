import json
import os
import sys
import urllib.error
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("Missing ELEVENLABS_API_KEY")

BASE = "https://api.elevenlabs.io"
OUT = "bridge_explainer_voices"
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


sst, sres = call("GET", "/v1/user/subscription")
if sst == 200 and isinstance(sres, dict):
    print(f"Subscription: tier={sres.get('tier')} used={sres.get('character_count')}/{sres.get('character_limit')}")
else:
    print("Subscription check:", sst, str(sres)[:120])

# Exact user-requested ElevenLabs voice settings
USER_STABILITY = 0.38
USER_SIMILARITY = 0.75
USER_STYLE = 0.65

CHAR_VOICES = {
    "narrator": [
        ("Liam - Energetic Young Storyteller", "TX3LPaxmHKxFdv7VOQHJ"),
        ("Will - Warm Natural Storyteller", "bIHbv24MWmeRgasZH58o"),
    ],
    "dost": [
        ("Chris - Cheeky Young Buddy", "iP95p4xoKVk53GoZ742B"),
        ("Charlie - Energetic Kid", "IKne3meq5aSn9XLyUdCD"),
    ],
}

# Tight, punchy ~90s explainer script (ONLY two friends, NO girlfriend!)
LINES = [
    # HOOK
    {
        "id": "01_hook_shout",
        "char": "narrator",
        "mood": "scream",
        "tts_v3": "[screaming] [panicked] ब्रिज टूट गया! ग़लती कहाँ हुई, देखो!",
        "tts_v2": "ब्रिज टूट गया! ग़लती कहाँ हुई, देखो!",
        "sub": "ब्रिज *टूट गया*! ग़लती कहाँ हुई, देखो!",
    },
    {
        "id": "02_hook_start",
        "char": "narrator",
        "mood": "fast",
        "tts_v3": "[excited] चलो शुरू से बनाते हैं, स्टेप बाय स्टेप!",
        "tts_v2": "चलो शुरू से बनाते हैं, स्टेप बाय स्टेप!",
        "sub": "चलो शुरू से बनाते हैं, *स्टेप बाय स्टेप*!",
    },
    # PROBLEM
    {
        "id": "03_prob_dost",
        "char": "dost",
        "mood": "worried",
        "tts_v3": "[nervous] पार कैसे जाएँ, पानी तो बहुत तेज़ है!",
        "tts_v2": "पार कैसे जाएँ, पानी तो बहुत तेज़ है!",
        "sub": "पार कैसे जाएँ, पानी तो *बहुत तेज़* है!",
    },
    {
        "id": "04_prob_nar",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] ब्रिज बनाएँगे! पहले सबसे आसान वाला ट्राय करते हैं।",
        "tts_v2": "ब्रिज बनाएँगे! पहले सबसे आसान वाला ट्राय करते हैं।",
        "sub": "ब्रिज बनाएँगे! पहले *सबसे आसान* ट्राय करते हैं।",
    },
    # LEVEL 1: NORMAL BAMBOO PUL
    {
        "id": "05_l1_build",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] लेवल वन! लंबे बाँस काट के लाए, चार बाँस रस्सी से मज़बूत गाँठ मार के बाँधे, और दोनों किनारे टिका दिए।",
        "tts_v2": "लेवल वन! लंबे बाँस काट के लाए, चार बाँस रस्सी से मज़बूत गाँठ मार के बाँधे, और दोनों किनारे टिका दिए।",
        "sub": "लेवल वन! चार बाँस *रस्सी* से बाँध के किनारे टिकाए।",
    },
    {
        "id": "06_l1_ready",
        "char": "narrator",
        "mood": "fast",
        "tts_v3": "[excited] बाँस हल्का है, जल्दी बन गया! अब टेस्ट करते हैं।",
        "tts_v2": "बाँस हल्का है, जल्दी बन गया! अब टेस्ट करते हैं।",
        "sub": "बाँस हल्का है, जल्दी बन गया! अब *टेस्ट* करते हैं।",
    },
    {
        "id": "07_l1_dost_bend",
        "char": "dost",
        "mood": "worried",
        "tts_v3": "[gasp] [nervous] भाई, ये तो झुक रहा है!",
        "tts_v2": "भाई, ये तो झुक रहा है!",
        "sub": "भाई, ये तो *झुक रहा* है!",
    },
    {
        "id": "08_l1_crack_fail",
        "char": "narrator",
        "mood": "scream",
        "tts_v3": "[screaming] [panicked] अरे बाँस चटक गया! पकड़ भाई!!",
        "tts_v2": "अरे बाँस चटक गया! पकड़ भाई!",
        "sub": "अरे बाँस *चटक गया*! पकड़ भाई!!",
    },
    {
        "id": "09_l1_explain",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] ग़लती ये थी, बाँस पतला है और बीच में सहारा नहीं है। वज़न आते ही टूट गया! अपग्रेड चाहिए, बीच में सहारा दो।",
        "tts_v2": "ग़लती ये थी, बाँस पतला है और बीच में सहारा नहीं है। वज़न आते ही टूट गया! अपग्रेड चाहिए, बीच में सहारा दो।",
        "sub": "ग़लती: बीच में *सहारा* नहीं था! अपग्रेड करो!",
    },
    # LEVEL 2: BEECH ME KHAMBA WALA PUL
    {
        "id": "10_l2_build",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] लेवल टू! नदी के बीच लकड़ी के खंभे हथौड़े से गाड़े, मोटे तख़्ते कील से ठोके, और दोनों साइड रस्सी की रेलिंग बाँधी।",
        "tts_v2": "लेवल टू! नदी के बीच लकड़ी के खंभे हथौड़े से गाड़े, मोटे तख़्ते कील से ठोके, और दोनों साइड रस्सी की रेलिंग बाँधी।",
        "sub": "लेवल टू! बीच में खंभे, *कील* से तख़्ते, रस्सी रेलिंग!",
    },
    {
        "id": "11_l2_ready",
        "char": "narrator",
        "mood": "fast",
        "tts_v3": "[excited] अब बीच में सहारा है, वज़न खंभे पर जाएगा! चलो चल के देखते हैं।",
        "tts_v2": "अब बीच में सहारा है, वज़न खंभे पर जाएगा! चलो चल के देखते हैं।",
        "sub": "अब वज़न *खंभे* पर जाएगा! चलो टेस्ट करें।",
    },
    {
        "id": "12_l2_dost_rain",
        "char": "dost",
        "mood": "scream",
        "tts_v3": "[screaming] [panicked] अरे बारिश बढ़ गई, भाई खंभा हिल रहा है!!",
        "tts_v2": "अरे बारिश बढ़ गई, भाई खंभा हिल रहा है!",
        "sub": "बारिश बढ़ गई! भाई *खंभा* हिल रहा है!!",
    },
    {
        "id": "13_l2_explain",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] ब्रिज मज़बूत था, लेकिन खंभे की नींव कमज़ोर थी! पानी नीचे की मिट्टी बहा ले गया। अपग्रेड चाहिए, नींव पक्की करो!",
        "tts_v2": "ब्रिज मज़बूत था, लेकिन खंभे की नींव कमज़ोर थी! पानी नीचे की मिट्टी बहा ले गया। अपग्रेड चाहिए, नींव पक्की करो!",
        "sub": "ग़लती: खंभे की *नींव* कमज़ोर थी! मिट्टी बह गई!",
    },
    # LEVEL 3: PATTHAR KI NEEV WALA PUL
    {
        "id": "14_l3_build",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] लेवल थ्री! बड़े पत्थर एक पर एक रख के चबूतरा बनाया, उस पर खंभे और कील-रस्सी से चौड़े तख़्ते जोड़े, लकड़ी की रेलिंग लगाई।",
        "tts_v2": "लेवल थ्री! बड़े पत्थर एक पर एक रख के चबूतरा बनाया, उस पर खंभे और कील-रस्सी से चौड़े तख़्ते जोड़े, लकड़ी की रेलिंग लगाई।",
        "sub": "लेवल थ्री! *पत्थर* का चबूतरा, चौड़े तख़्ते और रेलिंग!",
    },
    {
        "id": "15_l3_ready",
        "char": "narrator",
        "mood": "fast",
        "tts_v3": "[excited] अब नींव पत्थर की है! पानी मिट्टी नहीं बहा पाएगा, बारिश में भी मस्त खड़ा है!",
        "tts_v2": "अब नींव पत्थर की है! पानी मिट्टी नहीं बहा पाएगा, बारिश में भी मस्त खड़ा है!",
        "sub": "नींव पक्की! बारिश में भी *खड़ा रहा*!",
    },
    {
        "id": "16_l3_dost_log",
        "char": "dost",
        "mood": "scream",
        "tts_v3": "[screaming] [panicked] ओए बड़ा पेड़ टकराया! भाई तख़्ता निकल गया!!",
        "tts_v2": "ओए बड़ा पेड़ टकराया! भाई तख़्ता निकल गया!",
        "sub": "बड़ा पेड़ टकराया! *तख़्ता* निकल गया!!",
    },
    {
        "id": "17_l3_explain",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] नींव पक्की हो गई, लेकिन हिस्से अलग-अलग जुड़े हैं। टक्कर लगे तो निकल जाते हैं! लास्ट अपग्रेड, पूरा ब्रिज एक जान बनाओ!",
        "tts_v2": "नींव पक्की हो गई, लेकिन हिस्से अलग-अलग जुड़े हैं। टक्कर लगे तो निकल जाते हैं! लास्ट अपग्रेड, पूरा ब्रिज एक जान बनाओ!",
        "sub": "ग़लती: हिस्से *अलग-अलग* थे! पूरा ब्रिज एक जान बनाओ!",
    },
    # LEVEL 4: FINAL MAZBOOT STEEL TRUSS PUL
    {
        "id": "18_l4_build",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] लेवल फ़ोर! पत्थर की नींव पर लोहे के खंभे, और ऊपर ट्रायंगल वाला लोहे का जाला फ्रेम!",
        "tts_v2": "लेवल फ़ोर! पत्थर की नींव पर लोहे के खंभे, और ऊपर ट्रायंगल वाला लोहे का जाला फ्रेम!",
        "sub": "लेवल फ़ोर! लोहे के खंभे और *ट्रायंगल* जाला फ्रेम!",
    },
    {
        "id": "19_l4_triangle",
        "char": "narrator",
        "mood": "explain",
        "tts_v3": "[excited] ये ट्रायंगल डिज़ाइन है! वज़न पूरे ब्रिज में बँट जाता है, एक जगह ज़ोर नहीं पड़ता। ऊपर पक्की सड़क और लोहे की रेलिंग!",
        "tts_v2": "ये ट्रायंगल डिज़ाइन है! वज़न पूरे ब्रिज में बँट जाता है, एक जगह ज़ोर नहीं पड़ता। ऊपर पक्की सड़क और लोहे की रेलिंग!",
        "sub": "*ट्रायंगल* से वज़न पूरे ब्रिज में *बँट* जाता है!",
    },
    {
        "id": "20_l4_tests",
        "char": "narrator",
        "mood": "fast",
        "tts_v3": "[excited] टेस्ट वन: दौड़ के गए, हिला नहीं! टेस्ट टू: बारिश में भी डटा रहा! टेस्ट थ्री: बड़ा पेड़ टकराया... फिर भी नहीं टूटा!",
        "tts_v2": "टेस्ट वन: दौड़ के गए, हिला नहीं! टेस्ट टू: बारिश में भी डटा रहा! टेस्ट थ्री: बड़ा पेड़ टकराया, फिर भी नहीं टूटा!",
        "sub": "दौड़ ✅  बारिश ✅  पेड़ टक्कर ✅ — *नहीं टूटा*!",
    },
    {
        "id": "21_l4_dost_wow",
        "char": "dost",
        "mood": "happy",
        "tts_v3": "[excited] [laughs] वाह भाई! अब तो ट्रक भी जा सकता है!",
        "tts_v2": "वाह भाई! अब तो ट्रक भी जा सकता है!",
        "sub": "वाह भाई! अब तो *ट्रक* भी जा सकता है!",
    },
    {
        "id": "22_l4_nar_laugh",
        "char": "narrator",
        "mood": "happy",
        "tts_v3": "[laughs] [excited] इसी लिए बड़े ब्रिज ऐसे ही बनते हैं!",
        "tts_v2": "इसी लिए बड़े ब्रिज ऐसे ही बनते हैं!",
        "sub": "इसी लिए बड़े ब्रिज *ऐसे ही* बनते हैं!",
    },
    # END CTA
    {
        "id": "23_end_cta",
        "char": "narrator",
        "mood": "cta",
        "tts_v3": "[excited] भाइयों, तुम्हें कौन सा लेवल सबसे सही लगा? कमेंट करो!",
        "tts_v2": "भाइयों, तुम्हें कौन सा लेवल सबसे सही लगा? कमेंट करो!",
        "sub": "तुम्हें कौन सा *लेवल* सही लगा? कमेंट करो!",
    },
]

# Probe eleven_v3 with exact user settings
v3_settings = None
probe_id = CHAR_VOICES["narrator"][0][1]
for label, cand in [
    ("v3_exact_user", {"stability": USER_STABILITY, "similarity_boost": USER_SIMILARITY, "style": USER_STYLE}),
    ("v3_no_style", {"stability": USER_STABILITY, "similarity_boost": USER_SIMILARITY}),
]:
    pst, pres = call(
        "POST",
        f"/v1/text-to-speech/{probe_id}?output_format=mp3_44100_128",
        {"text": "[excited] चलो!", "model_id": "eleven_v3", "voice_settings": cand},
        raw=True,
    )
    print(f"Probe {label}: {pst}", f"bytes={len(pres)}" if pst == 200 else str(pres)[:160])
    if pst == 200 and isinstance(pres, (bytes, bytearray)) and len(pres) > 500:
        v3_settings = cand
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
        attempts.append((
            "eleven_multilingual_v2",
            line["tts_v2"],
            {
                "stability": USER_STABILITY,
                "similarity_boost": USER_SIMILARITY,
                "style": USER_STYLE,
                "speed": 1.12,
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
                with open(os.path.join(OUT, f"{line['id']}.mp3"), "wb") as f:
                    f.write(audio)
                manifest.append({
                    "id": line["id"],
                    "char": ch,
                    "mood": line["mood"],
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
                print("  err:", str(audio)[:200])
        if ok:
            break
    if not ok:
        sys.exit(f"Failed to generate line {line['id']}")

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"locked_voices": locked_voices, "lines": manifest}, f, ensure_ascii=False, indent=2)

print(f"SUCCESS: generated {len(manifest)}/{len(LINES)} lines")
print("LOCKED:", json.dumps({k: v[0] for k, v in locked_voices.items()}))
