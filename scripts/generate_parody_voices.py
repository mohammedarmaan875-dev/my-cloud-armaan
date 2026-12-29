import json
import os
import sys
import urllib.error
import urllib.parse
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


# Check account tier & quota without printing secrets
st, user = call("GET", "/v1/user/subscription")
print("subscription status:", st)
if st == 200 and isinstance(user, dict):
    print(
        "tier:", user.get("tier"),
        "used:", user.get("character_count"),
        "limit:", user.get("character_limit"),
    )

# Inspect available premade/account voices
st, my_res = call("GET", "/v1/voices")
print("my voices status:", st)
if st != 200:
    sys.exit(f"Failed to list voices: {st} {my_res}")

all_voices = my_res.get("voices", [])
print(f"Total account voices: {len(all_voices)}")
for v in all_voices:
    labels = v.get("labels") or {}
    print(
        f"  - {v['voice_id']} | {v.get('name')} | cat={v.get('category')} "
        f"| gender={labels.get('gender')} | age={labels.get('age')} | desc={labels.get('description')}"
    )

# Classify male/female voices by labels + fallback descriptions
def get_label(v, k):
    return str((v.get("labels") or {}).get(k, "")).lower()

def get_name(v):
    return str(v.get("name", "")).lower()

# Optionally test if shared Hindi voices can be added/used on this plan
hindi_shared_added = []
if isinstance(user, dict) and str(user.get("tier", "")).lower() != "free":
    q = urllib.parse.urlencode({"language": "hi", "page_size": 12})
    sst, sres = call("GET", "/v1/shared-voices?" + q)
    print("shared-voices hi status:", sst)
    if sst == 200 and isinstance(sres, dict):
        for sv in sres.get("voices", [])[:12]:
            owner = sv.get("public_owner_id")
            vid = sv.get("voice_id")
            if owner and vid:
                ast, _ = call("POST", f"/v1/voices/add/{owner}/{vid}", {"new_name": sv.get("name", "hi_voice")})
                if ast == 200:
                    hindi_shared_added.append(sv)
                    if len(hindi_shared_added) >= 6:
                        break
    if hindi_shared_added:
        st, my_res = call("GET", "/v1/voices")
        if st == 200:
            all_voices = my_res.get("voices", [])

males = [v for v in all_voices if get_label(v, "gender") == "male"]
females = [v for v in all_voices if get_label(v, "gender") == "female"]
if not males:
    males = all_voices[:]
if not females:
    females = all_voices[:]

print(f"Found {len(males)} male voices, {len(females)} female voices")

used_ids = set()

def pick_voice(candidates, preferred_keywords, fallback_pool):
    # First pass: unused voice matching preferred keywords in name/description/age/use_case
    for kw in preferred_keywords:
        for v in candidates:
            vid = v["voice_id"]
            if vid in used_ids:
                continue
            blob = " ".join([
                get_name(v),
                get_label(v, "description"),
                get_label(v, "age"),
                get_label(v, "use_case"),
                get_label(v, "accent"),
                str(v.get("description", "")).lower(),
            ])
            if kw in blob:
                used_ids.add(vid)
                return v
    # Second pass: any unused from candidates
    for v in candidates:
        if v["voice_id"] not in used_ids:
            used_ids.add(v["voice_id"])
            return v
    # Third pass: any unused from fallback pool
    for v in fallback_pool:
        if v["voice_id"] not in used_ids:
            used_ids.add(v["voice_id"])
            return v
    return candidates[0]

# Distinct character-to-voice assignments (no cloning of real people)
char_voices = {
    "salman": pick_voice(
        males,
        ["deep", "authoritative", "confident", "middle aged", "middle-aged", "baritone", "narrator", "host", "george", "brian", "daniel", "callum", "marcus"],
        all_voices,
    ),
    "mc_stan": pick_voice(
        males,
        ["raspy", "gravelly", "intense", "husky", "energetic", "street", "callum", "charlie", "clyde", "harry", "adam"],
        all_voices,
    ),
    "yung_dsa": pick_voice(
        males,
        ["young", "youthful", "casual", "bright", "liam", "will", "chris", "eric", "josh", "sam"],
        all_voices,
    ),
    "narrator": pick_voice(
        males,
        ["conversational", "expressive", "warm", "friendly", "witty", "chris", "will", "eric", "liam", "bill", "roger"],
        all_voices,
    ),
    "dost": pick_voice(
        males,
        ["animated", "quirky", "funny", "excited", "casual", "young", "harry", "charlie", "roger", "bill", "antoni"],
        all_voices,
    ),
    "girlfriend": pick_voice(
        females,
        ["young", "expressive", "sassy", "confident", "jessica", "aria", "sarah", "laura", "rachel", "alice", "matilda", "lily"],
        all_voices,
    ),
}

print("Selected character voices:")
for ch, v in char_voices.items():
    print(f"  {ch} -> {v.get('name')} ({v['voice_id']})")

# Per-character voice tuning for natural expressive non-robotic Hindi comedy
voice_settings = {
    "narrator":   {"stability": 0.42, "similarity_boost": 0.72, "style": 0.48, "speed": 1.08, "use_speaker_boost": True},
    "salman":     {"stability": 0.48, "similarity_boost": 0.78, "style": 0.42, "speed": 0.96, "use_speaker_boost": True},
    "mc_stan":    {"stability": 0.35, "similarity_boost": 0.75, "style": 0.55, "speed": 1.04, "use_speaker_boost": True},
    "yung_dsa":   {"stability": 0.45, "similarity_boost": 0.75, "style": 0.45, "speed": 1.06, "use_speaker_boost": True},
    "dost":       {"stability": 0.34, "similarity_boost": 0.70, "style": 0.60, "speed": 1.12, "use_speaker_boost": True},
    "girlfriend": {"stability": 0.38, "similarity_boost": 0.75, "style": 0.58, "speed": 1.05, "use_speaker_boost": True},
}

# Exact dialogues written in Devanagari/Hinglish for crisp natural ElevenLabs Hindi pronunciation
# Note: censored word in line 06 is omitted before TTS and replaced with a crisp 1kHz censor beep in audio mix.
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

# Preferred model order (eleven_multilingual_v2 gives rich natural Hindi acting)
MODELS = ["eleven_multilingual_v2", "eleven_flash_v2_5"]

results = []
for line in LINES:
    ch = line["char"]
    voice = char_voices[ch]
    vid = voice["voice_id"]
    settings = voice_settings[ch]
    ok = False
    for model_id in MODELS:
        body = {
            "text": line["tts"],
            "model_id": model_id,
            "voice_settings": settings,
        }
        st, audio = call("POST", f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", body, raw=True)
        print(f"TTS {line['id']} ({ch}/{voice.get('name')}, {model_id}): {st}")
        if st == 200 and isinstance(audio, (bytes, bytearray)) and len(audio) > 1000:
            path = os.path.join(OUT, f"{line['id']}.mp3")
            with open(path, "wb") as f:
                f.write(audio)
            results.append({
                "id": line["id"],
                "char": ch,
                "voice_name": voice.get("name"),
                "voice_id": vid,
                "model_id": model_id,
                "bytes": len(audio),
                "prepend_beep": line.get("prepend_beep", False),
                "tts": line["tts"],
            })
            ok = True
            break
        else:
            print("  err:", audio if isinstance(audio, str) else len(audio))
    if not ok:
        # Retry once with default first voice in case selected voice is restricted
        fallback_v = males[0] if ch != "girlfriend" else females[0]
        if fallback_v["voice_id"] != vid:
            body = {"text": line["tts"], "model_id": "eleven_multilingual_v2", "voice_settings": settings}
            st, audio = call("POST", f"/v1/text-to-speech/{fallback_v['voice_id']}?output_format=mp3_44100_128", body, raw=True)
            print(f"  RETRY {line['id']} ({fallback_v.get('name')}): {st}")
            if st == 200 and len(audio) > 1000:
                path = os.path.join(OUT, f"{line['id']}.mp3")
                with open(path, "wb") as f:
                    f.write(audio)
                results.append({
                    "id": line["id"],
                    "char": ch,
                    "voice_name": fallback_v.get("name"),
                    "voice_id": fallback_v["voice_id"],
                    "model_id": "eleven_multilingual_v2",
                    "bytes": len(audio),
                    "prepend_beep": line.get("prepend_beep", False),
                    "tts": line["tts"],
                })
                ok = True
    if not ok:
        sys.exit(f"Failed to generate line {line['id']}")

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"voices": {k: {"name": v.get("name"), "id": v["voice_id"]} for k, v in char_voices.items()}, "lines": results}, f, ensure_ascii=False, indent=2)

print(f"SUCCESS: generated {len(results)} / {len(LINES)} lines")
