import json
import os
import sys
import urllib.error
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("Missing ELEVENLABS_API_KEY")

BASE = "https://api.elevenlabs.io"
OUT = "hp_sample_voice"
os.makedirs(OUT, exist_ok=True)

def call(method, path, body=None, raw=False):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        BASE + path, method=method, data=data,
        headers={
            "xi-api-key": KEY,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg" if raw else "application/json",
            "User-Agent": "Mozilla/5.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            p = r.read()
            return r.status, (p if raw else json.loads(p or b"{}"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")[:400]

# Use expressive eleven_v3 with Eric (youthful boy wizard tone) -> fallback Will -> Chris
CANDIDATES = [
    ("Eric - Youthful", "cjVigY5qzO86Huf0OWal"),
    ("Liam - Young Energetic", "TX3LPaxmHKxFdv7VOQHJ"),
    ("Will - Warm Natural", "bIHbv24MWmeRgasZH58o"),
]

LINES = [
    ("[amazed] हॉगवर्ट्स आ गया... [confused] अब फ़ीस कौन भरेगा?", "eleven_v3"),
    ("हॉगवर्ट्स आ गया... अब फ़ीस कौन भरेगा?", "eleven_multilingual_v2"),
]

for vname, vid in CANDIDATES:
    for text, model_id in LINES:
        settings = (
            {"stability": 0.0, "similarity_boost": 0.78}
            if model_id == "eleven_v3"
            else {"stability": 0.34, "similarity_boost": 0.78, "style": 0.65, "speed": 1.02, "use_speaker_boost": True}
        )
        st, audio = call(
            "POST",
            f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
            {"text": text, "model_id": model_id, "voice_settings": settings},
            raw=True,
        )
        print(f"TTS {vname} / {model_id}: {st}")
        if st == 200 and isinstance(audio, (bytes, bytearray)) and len(audio) > 1000:
            out_path = os.path.join(OUT, "harry_line.mp3")
            with open(out_path, "wb") as f:
                f.write(audio)
            with open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8") as f:
                json.dump({"voice": vname, "voice_id": vid, "model": model_id, "bytes": len(audio), "text": text}, f, ensure_ascii=False, indent=2)
            print("SUCCESS:", len(audio), "bytes")
            sys.exit(0)
        else:
            print("  err:", str(audio)[:200])

sys.exit("All candidates failed")
