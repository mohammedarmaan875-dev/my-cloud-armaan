import json
import os
import sys
import urllib.error
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("Missing ELEVENLABS_API_KEY")

BASE = "https://api.elevenlabs.io"
OUT = "nadi_cross_voices"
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


# Log subscription quota safely (never prints API key)
sst, sres = call("GET", "/v1/user/subscription")
if sst == 200 and isinstance(sres, dict):
    print(
        f"Subscription: tier={sres.get('tier')} "
        f"used={sres.get('character_count')}/{sres.get('character_limit')}"
    )
else:
    print("Subscription check:", sst, str(sres)[:120])

# Exact user-requested ElevenLabs voice settings:
# Stability 38, Similarity 75, Style Exaggeration 65
USER_STABILITY = 0.38
USER_SIMILARITY = 0.75
USER_STYLE = 0.65

CHAR_VOICES = {
    "narrator": [
        ("Liam - Energetic Young Storyteller", "TX3LPaxmHKxFdv7VOQHJ"),
        ("Will - Warm Natural Storyteller", "bIHbv24MWmeRgasZH58o"),
        ("Eric - Youthful Conversational", "cjVigY5qzO86Huf0OWal"),
    ],
    "girlfriend": [
        ("Jessica - Bright Expressive", "cgSgspJ2msm6clMCkdW9"),
        ("Laura - Quirky Sharp", "FGY2WhTYpPnrIDTdsKH5"),
        ("Sarah - Calm Reassuring", "EXAVITQu4vr4xnSDxMaL"),
    ],
    "dost": [
        ("Chris - Cheeky Young Buddy", "iP95p4xoKVk53GoZ742B"),
        ("Charlie - Energetic Kid", "IKne3meq5aSn9XLyUdCD"),
        ("Roger - Casual Comedy", "CwhRBWXzGAHq8TQ4Fs17"),
    ],
}

SPEED_BY_MOOD = {
    "scream": 1.16,
    "fast": 1.14,
    "smug": 1.06,
    "punch": 1.08,
    "gf_happy": 1.10,
    "gf_annoyed": 1.08,
    "dost_laugh": 1.10,
    "cta": 1.15,
}

# Full 85-second Level Upgrade story: "Nadi Cross Kaise Kare"
LINES = [
    # Scene 1: STRONG HOOK
    {
        "id": "01_s1_hang_scream",
        "scene": 1,
        "char": "narrator",
        "mood": "scream",
        "pause_before": 0.0,
        "tts_v3": "[screaming] [panicked] भाइयों! मैं नदी में गिरने वाला हूँ, नीचे मगरमच्छ खड़ा है!",
        "tts_v2": "भाइयों! मैं नदी में गिरने वाला हूँ, नीचे मगरमच्छ खड़ा है!",
        "sub": "भाइयों! मैं नदी में गिरने वाला हूँ, नीचे *मगरमच्छ* खड़ा है!",
    },
    {
        "id": "02_s1_ruko",
        "scene": 1,
        "char": "narrator",
        "mood": "fast",
        "pause_before": 0.30,
        "tts_v3": "[excited] रुको! शुरू से बताता हूँ हुआ क्या था।",
        "tts_v2": "रुको! शुरू से बताता हूँ हुआ क्या था।",
        "sub": "रुको! शुरू से बताता हूँ *हुआ क्या था*।",
    },
    # Scene 2: PROBLEM
    {
        "id": "03_s2_gf_call",
        "scene": 2,
        "char": "girlfriend",
        "mood": "gf_happy",
        "pause_before": 0.10,
        "tts_v3": "[excited] [happy] जल्दी आओ, मैं वेट कर रही हूँ!",
        "tts_v2": "जल्दी आओ, मैं वेट कर रही हूँ!",
        "sub": "जल्दी आओ, मैं *वेट* कर रही हूँ!",
    },
    {
        "id": "04_s2_narrator_goal",
        "scene": 2,
        "char": "narrator",
        "mood": "fast",
        "pause_before": 0.10,
        "tts_v3": "[excited] गर्लफ्रेंड दूसरी तरफ़ है, नदी बीच में है। पार तो करना ही पड़ेगा!",
        "tts_v2": "गर्लफ्रेंड दूसरी तरफ़ है, नदी बीच में है। पार तो करना ही पड़ेगा!",
        "sub": "गर्लफ्रेंड दूसरी तरफ़ है, *पार* तो करना ही पड़ेगा!",
    },
    {
        "id": "05_s2_dost_laugh",
        "scene": 2,
        "char": "dost",
        "mood": "dost_laugh",
        "pause_before": 0.10,
        "tts_v3": "[laughs] भाई, तैर के जा ना!",
        "tts_v2": "भाई, तैर के जा ना!",
        "sub": "भाई, *तैर* के जा ना!",
    },
    {
        "id": "06_s2_narrator_reply",
        "scene": 2,
        "char": "narrator",
        "mood": "punch",
        "pause_before": 0.30,
        "tts_v3": "[sarcastic] नीचे मगरमच्छ है... तू जा पहले!",
        "tts_v2": "नीचे मगरमच्छ है... तू जा पहले!",
        "sub": "नीचे मगरमच्छ है... *तू जा पहले*!",
    },
    # Scene 3: LEVEL 1 - BAMBOO BRIDGE
    {
        "id": "07_s3_l1_build",
        "scene": 3,
        "char": "narrator",
        "mood": "fast",
        "pause_before": 0.15,
        "tts_v3": "[excited] लेवल वन! मैंने फटाफट बाँस बाँध के पुल बनाया, और धीरे-धीरे चल पड़ा।",
        "tts_v2": "लेवल वन! मैंने फटाफट बाँस बाँध के पुल बनाया, और धीरे-धीरे चल पड़ा।",
        "sub": "लेवल वन! फटाफट *बाँस* बाँध के पुल बनाया!",
    },
    {
        "id": "08_s3_l1_smug",
        "scene": 3,
        "char": "narrator",
        "mood": "smug",
        "pause_before": 0.10,
        "tts_v3": "[laughs] [excited] वाह भाई, मैं तो सिविल इंजीनियर बन गया!",
        "tts_v2": "वाह भाई, मैं तो सिविल इंजीनियर बन गया!",
        "sub": "वाह भाई, मैं तो *इंजीनियर* बन गया!",
    },
    {
        "id": "09_s3_l1_fail",
        "scene": 3,
        "char": "narrator",
        "mood": "scream",
        "pause_before": 0.30,
        "tts_v3": "[screaming] [panicked] अरे बाँस टूट गया! मम्मी बचाओ!!",
        "tts_v2": "अरे बाँस टूट गया! मम्मी बचाओ!",
        "sub": "अरे बाँस *टूट गया*! मम्मी बचाओ!!",
    },
    {
        "id": "10_s3_l1_dost",
        "scene": 3,
        "char": "dost",
        "mood": "dost_laugh",
        "pause_before": 0.15,
        "tts_v3": "[laughs] हा हा! पुल कम, झूला ज़्यादा था!",
        "tts_v2": "हा हा! पुल कम, झूला ज़्यादा था!",
        "sub": "हा हा! पुल कम, *झूला* ज़्यादा था!",
    },
    # Scene 4: LEVEL 2 - ROPE ZIPLINE
    {
        "id": "11_s4_l2_build",
        "scene": 4,
        "char": "narrator",
        "mood": "fast",
        "pause_before": 0.15,
        "tts_v3": "[excited] लेवल टू! पेड़ से पेड़ रस्सी बाँधी... अब हवा में उड़ूँगा!",
        "tts_v2": "लेवल टू! पेड़ से पेड़ रस्सी बाँधी, अब हवा में उड़ूँगा!",
        "sub": "लेवल टू! रस्सी बाँधी, अब *हवा* में उड़ूँगा!",
    },
    {
        "id": "12_s4_l2_slide",
        "scene": 4,
        "char": "narrator",
        "mood": "fast",
        "pause_before": 0.10,
        "tts_v3": "[excited] यू-हू! देखो मेरी स्पीड... [gasp] अरे नीचे तो देखो!",
        "tts_v2": "यू-हू! देखो मेरी स्पीड! अरे नीचे तो देखो!",
        "sub": "यू-हू! देखो स्पीड... अरे *नीचे* तो देखो!",
    },
    {
        "id": "13_s4_l2_fail",
        "scene": 4,
        "char": "narrator",
        "mood": "scream",
        "pause_before": 0.30,
        "tts_v3": "[screaming] [panicked] अरे रस्सी ढीली हो गई! दाँत छू गए भाई!!",
        "tts_v2": "अरे रस्सी ढीली हो गई! दाँत छू गए भाई!",
        "sub": "रस्सी ढीली! *दाँत* छू गए भाई!!",
    },
    {
        "id": "14_s4_l2_delivery",
        "scene": 4,
        "char": "narrator",
        "mood": "punch",
        "pause_before": 0.25,
        "tts_v3": "[nervous] मगरमच्छ को लगा फ़्री डिलीवरी आ गई!",
        "tts_v2": "मगरमच्छ को लगा फ़्री डिलीवरी आ गई!",
        "sub": "मगरमच्छ को लगा *फ़्री डिलीवरी* आ गई!",
    },
    # Scene 5: LEVEL 3 - TYRE & WOOD RAFT
    {
        "id": "15_s5_l3_build",
        "scene": 5,
        "char": "narrator",
        "mood": "fast",
        "pause_before": 0.15,
        "tts_v3": "[excited] लेवल थ्री! टायर और तख़्ते जोड़ के बनाई जुगाड़ नाव!",
        "tts_v2": "लेवल थ्री! टायर और तख़्ते जोड़ के बनाई जुगाड़ नाव!",
        "sub": "लेवल थ्री! टायर से बनाई *जुगाड़ नाव*!",
    },
    {
        "id": "16_s5_l3_wave",
        "scene": 5,
        "char": "narrator",
        "mood": "smug",
        "pause_before": 0.10,
        "tts_v3": "[excited] अब कोई नहीं रोक सकता... मैं आ रहा हूँ!",
        "tts_v2": "अब कोई नहीं रोक सकता, मैं आ रहा हूँ!",
        "sub": "अब कोई नहीं रोक सकता, मैं *आ रहा हूँ*!",
    },
    {
        "id": "17_s5_l3_fail",
        "scene": 5,
        "char": "narrator",
        "mood": "scream",
        "pause_before": 0.30,
        "tts_v3": "[screaming] [panicked] ओए! इसने तो नाव में ही छेद कर दिया! भागो!!",
        "tts_v2": "ओए! इसने तो नाव में ही छेद कर दिया! भागो!",
        "sub": "ओए! नाव में *छेद* कर दिया! भागो!!",
    },
    {
        "id": "18_s5_l3_gf",
        "scene": 5,
        "char": "girlfriend",
        "mood": "gf_annoyed",
        "pause_before": 0.15,
        "tts_v3": "[sighs] [annoyed] एक घंटा हो गया, शाम होने वाली है!",
        "tts_v2": "एक घंटा हो गया, शाम होने वाली है!",
        "sub": "एक घंटा हो गया, *शाम* होने वाली है!",
    },
    # Scene 6: LEVEL 4 - GENIUS SUSPENSION BRIDGE + TWIST
    {
        "id": "19_s6_l4_build",
        "scene": 6,
        "char": "narrator",
        "mood": "fast",
        "pause_before": 0.15,
        "tts_v3": "[excited] लेवल फ़ोर! दिमाग़ लगाया! ऊँचे खंभे, पक्की लकड़ी और स्टील के तार!",
        "tts_v2": "लेवल फ़ोर! दिमाग़ लगाया! ऊँचे खंभे, पक्की लकड़ी और स्टील के तार!",
        "sub": "लेवल फ़ोर! *दिमाग़* लगाया, पक्का ब्रिज बनाया!",
    },
    {
        "id": "20_s6_l4_walk",
        "scene": 6,
        "char": "narrator",
        "mood": "smug",
        "pause_before": 0.10,
        "tts_v3": "[excited] [laughs] ये देखो! ना टूटता है, ना झूलता है... मगरमच्छ देखते रह गए!",
        "tts_v2": "ये देखो! ना टूटता है, ना झूलता है, मगरमच्छ देखते रह गए!",
        "sub": "ये देखो! *मगरमच्छ* बस देखते रह गए!",
    },
    {
        "id": "21_s6_l4_pass",
        "scene": 6,
        "char": "narrator",
        "mood": "fast",
        "pause_before": 0.30,
        "tts_v3": "[excited] फ़ाइनली पहुँच गया! लेवल फ़ोर... पास!",
        "tts_v2": "फ़ाइनली पहुँच गया! लेवल फ़ोर पास!",
        "sub": "फ़ाइनली पहुँच गया! लेवल फ़ोर *पास*!",
    },
    {
        "id": "22_s6_twist_gf",
        "scene": 6,
        "char": "girlfriend",
        "mood": "gf_happy",
        "pause_before": 0.25,
        "tts_v3": "[excited] अरे वाह! अब एक काम करो... मेरा बैग उधर रह गया, ले आओ!",
        "tts_v2": "अरे वाह! अब एक काम करो, मेरा बैग उधर रह गया, ले आओ!",
        "sub": "अरे वाह! मेरा *बैग* उधर रह गया, ले आओ!",
    },
    {
        "id": "23_s6_twist_dost",
        "scene": 6,
        "char": "dost",
        "mood": "dost_laugh",
        "pause_before": 0.15,
        "tts_v3": "[laughs] हा हा हा! ले भाई, फिर से आ जा!",
        "tts_v2": "हा हा हा! ले भाई, फिर से आ जा!",
        "sub": "हा हा हा! फिर से *आ जा*!",
    },
    {
        "id": "24_s6_cta",
        "scene": 6,
        "char": "narrator",
        "mood": "cta",
        "pause_before": 0.30,
        "tts_v3": "[screaming] [excited] लाइक करो वर्ना मगरमच्छ को खिला दूँगा! अगला लेवल कौन सा हो, कमेंट करो!",
        "tts_v2": "लाइक करो वर्ना मगरमच्छ को खिला दूँगा! अगला लेवल कौन सा हो, कमेंट करो!",
        "sub": "लाइक करो वर्ना *मगरमच्छ*! अगला लेवल *कमेंट* करो!",
    },
]

# Probe eleven_v3 with exact user settings first
v3_settings = None
probe_id = CHAR_VOICES["narrator"][0][1]
for label, cand_settings in [
    ("v3_exact_user", {"stability": USER_STABILITY, "similarity_boost": USER_SIMILARITY, "style": USER_STYLE}),
    ("v3_exact_no_style", {"stability": USER_STABILITY, "similarity_boost": USER_SIMILARITY}),
    ("v3_creative_0", {"stability": 0.0, "similarity_boost": USER_SIMILARITY}),
]:
    pst, pres = call(
        "POST",
        f"/v1/text-to-speech/{probe_id}?output_format=mp3_44100_128",
        {"text": "[excited] अरे!", "model_id": "eleven_v3", "voice_settings": cand_settings},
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
        attempts.append((
            "eleven_multilingual_v2",
            line["tts_v2"],
            {
                "stability": USER_STABILITY,
                "similarity_boost": USER_SIMILARITY,
                "style": USER_STYLE,
                "speed": SPEED_BY_MOOD.get(line["mood"], 1.1),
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
                    "pause_before": line["pause_before"],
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
