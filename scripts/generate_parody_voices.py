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


# Real native Hindi (lang=hi) voices discovered from this account + ElevenLabs Voice Library (free=True)
OWNER_1 = "7398804d9eaf2f463899a907587c33a390591775784f87857b6d0e1e4e3e66f6"
OWNER_2 = "f87f057c2250691953ac2e6227859706764bd08c88a055a18c74261957885a51"

# Try adding best distinct native Hindi library voices to account (ignore if already added or quota-limited)
SHARED_TO_ADD = [
    (OWNER_1, "vIdhHAZdn1bGjKe1dFw8", "Rudra HI Host"),
    (OWNER_1, "3AMU7jXQuQa3oRvRqUmb", "Viraj HI Expressive"),
    (OWNER_2, "FmBhnvP58BK0vz65OOj7", "Viraj HI Energetic"),
    (OWNER_1, "3OUAuH7CeDSQhCCijs1Y", "Bunty HI Podcast"),
    (OWNER_1, "mg9npuuaf8WJphS6E0Rt", "Aisha HI Female"),
    (OWNER_1, "7w5JDCUNbeKrn4ySFgfu", "Nikita HI Female"),
    (OWNER_2, "gHu9GtaHOXcSqFTK06ux", "Anjali HI Female"),
    (OWNER_2, "zgqefOY5FPQ3bB7OZTVR", "Niraj HI Deep"),
    (OWNER_1, "9w21nMuk8CWXIME31V1S", "Simran HI Young Female"),
]
for owner, vid, name in SHARED_TO_ADD:
    ast, ares = call("POST", f"/v1/voices/add/{owner}/{vid}", {"new_name": name})
    print(f"add {name} ({vid}): {ast}")

# Preferred native Hindi voice candidates per character (ordered best -> fallback)
# Account ALREADY has: FZkK3TvQ0pjyDmT8fzIW (Bunty Reel King), 7qBNUtXRGP0jPi0H4r8k (Bunty Fun), zT03pEAEi0VHKciJODfn (Raju Natural)
CHAR_VOICE_CANDIDATES = {
    "narrator": [
        ("Bunty - Punchy Reel King (HI)", "FZkK3TvQ0pjyDmT8fzIW"),
        ("Bunty - Fun Podcast Host (HI)", "3OUAuH7CeDSQhCCijs1Y"),
        ("Bunty - Friendly & Fun (HI)", "7qBNUtXRGP0jPi0H4r8k"),
        ("Raju - Clear Natural Warm (HI)", "zT03pEAEi0VHKciJODfn"),
    ],
    "salman": [
        ("Rudra - Intense Deep (HI)", "vIdhHAZdn1bGjKe1dFw8"),
        ("Niraj - Deep Smooth (HI)", "zgqefOY5FPQ3bB7OZTVR"),
        ("Raju - Clear Natural Warm (HI)", "zT03pEAEi0VHKciJODfn"),
        ("Brian - Deep Host (EN fallback)", "nPczCjzI2devNBz1zQrb"),
    ],
    "mc_stan": [
        ("Viraj - Rich Expressive (HI)", "3AMU7jXQuQa3oRvRqUmb"),
        ("Raju - Clear Natural Warm (HI)", "zT03pEAEi0VHKciJODfn"),
        ("Niraj - Deep Smooth (HI)", "zgqefOY5FPQ3bB7OZTVR"),
        ("Bunty - Punchy Reel King (HI)", "FZkK3TvQ0pjyDmT8fzIW"),
    ],
    "yung_dsa": [
        ("Viraj - Energetic Clear (HI)", "FmBhnvP58BK0vz65OOj7"),
        ("Bunty - Friendly & Fun (HI)", "7qBNUtXRGP0jPi0H4r8k"),
        ("Bunty - Punchy Reel King (HI)", "FZkK3TvQ0pjyDmT8fzIW"),
        ("Raju - Clear Natural Warm (HI)", "zT03pEAEi0VHKciJODfn"),
    ],
    "dost": [
        ("Bunty - Fun Podcast Host (HI)", "3OUAuH7CeDSQhCCijs1Y"),
        ("Bunty - Friendly & Fun (HI)", "7qBNUtXRGP0jPi0H4r8k"),
        ("Bunty - Punchy Reel King (HI)", "FZkK3TvQ0pjyDmT8fzIW"),
        ("Viraj - Energetic Clear (HI)", "FmBhnvP58BK0vz65OOj7"),
    ],
    "girlfriend": [
        ("Nikita - Excited Young Female (HI)", "7w5JDCUNbeKrn4ySFgfu"),
        ("Anjali - Cheerful Clear Female (HI)", "gHu9GtaHOXcSqFTK06ux"),
        ("Simran - Young Friendly Female (HI)", "9w21nMuk8CWXIME31V1S"),
        ("Aisha - Warm Female (HI)", "mg9npuuaf8WJphS6E0Rt"),
        ("Jessica - Playful Female (EN fallback)", "cgSgspJ2msm6clMCkdW9"),
    ],
}

# Expressive non-robotic settings (lower stability = much more natural pitch & emotion!)
VOICE_SETTINGS_V2 = {
    "narrator":   {"stability": 0.34, "similarity_boost": 0.78, "style": 0.65, "speed": 1.08, "use_speaker_boost": True},
    "salman":     {"stability": 0.42, "similarity_boost": 0.80, "style": 0.58, "speed": 0.98, "use_speaker_boost": True},
    "mc_stan":    {"stability": 0.30, "similarity_boost": 0.78, "style": 0.72, "speed": 1.04, "use_speaker_boost": True},
    "yung_dsa":   {"stability": 0.36, "similarity_boost": 0.78, "style": 0.62, "speed": 1.06, "use_speaker_boost": True},
    "dost":       {"stability": 0.28, "similarity_boost": 0.74, "style": 0.76, "speed": 1.12, "use_speaker_boost": True},
    "girlfriend": {"stability": 0.34, "similarity_boost": 0.78, "style": 0.68, "speed": 1.04, "use_speaker_boost": True},
}

# Dialogue lines: `tts_v3` includes natural emotional tags supported by eleven_v3;
# `tts_v2` is clean punctuated Devanagari Hindi (NO tags) for eleven_multilingual_v2.
# Line 06 omits the censored swear word before TTS; a crisp 1kHz censor beep is prepended in the audio mix.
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
        "tts_v3": "[chuckles] यंग डीएसए, तुमने तो एमसी स्टैन की... वाट लगा दी!",
        "tts_v2": "यंग डीएसए! तुमने तो एमसी स्टैन की... वाट लगा दी!",
    },
    {
        "id": "03_stan_reply",
        "char": "mc_stan",
        "tts_v3": "[sarcastic] भाई, मेरा नाम लिया, तभी तो तेरा घर चल रहा है... समझा क्या?",
        "tts_v2": "भाई! मेरा नाम लिया, तभी तो तेरा घर चल रहा है... समझा क्या?",
    },
    {
        "id": "04_dost_stop",
        "char": "dost",
        "tts_v3": "[panicked] अबे स्टैन रुक साला! ट्रॉफी फ़्लश मत कर दे यार, ये फ़ैन के वोट से मिली थी!",
        "tts_v2": "अबे स्टैन रुक साला! ट्रॉफी फ़्लश मत कर दे यार! ये फ़ैन के वोट से मिली थी!",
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

# Probe whether eleven_v3 accepts Hindi voices on this account
USE_V3 = False
probe_payload = {
    "text": "टेस्ट",
    "model_id": "eleven_v3",
    "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
}
pst, pres = call("POST", "/v1/text-to-speech/FZkK3TvQ0pjyDmT8fzIW?output_format=mp3_44100_128", probe_payload, raw=True)
print("eleven_v3 probe status:", pst, f"bytes={len(pres)}" if pst == 200 else str(pres)[:200])
if pst == 200 and isinstance(pres, (bytes, bytearray)) and len(pres) > 500:
    USE_V3 = True

MODELS = ["eleven_v3", "eleven_multilingual_v2"] if USE_V3 else ["eleven_multilingual_v2", "eleven_flash_v2_5"]
print("Using model priority:", MODELS)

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
                        "stability": 0.0 if ch in ("dost", "mc_stan") else 0.5,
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
                # If free tier blocks this library voice with 402, skip right to next candidate
                if st == 402:
                    break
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
print("LOCKED REAL HINDI VOICES:", json.dumps({k: v[0] for k, v in locked_voices.items()}, ensure_ascii=False))
