import json, os, sys, urllib.request, urllib.error, urllib.parse

KEY = os.environ.get("ELEVENLABS_API_KEY", "")
if not KEY:
    sys.exit("ELEVENLABS_API_KEY secret nahi mila")

TEXTS = {
    "tagline": "सोचो ज़रा, सोच बदलो, दुनिया बदलो",
    "chand_video": (
        "अगर आज रात चाँद अचानक गायब हो जाए… तो क्या होगा?\n\n"
        "सबसे पहले, रातें अँधेरी हो जाएँगी। चाँद की चमक, असल में सूरज की रोशनी है जो उससे टकराकर हम तक आती है।\n\n"
        "फिर समुद्र बदल जाएगा। ज्वार-भाटा चाँद के खिंचाव से आता है। चाँद न हो, तो ज्वार की ऊँचाई लगभग एक-तिहाई रह जाएगी।\n\n"
        "और सबसे बड़ी बात, चाँद धरती के झुकाव को स्थिर रखता है। उसके बिना, लाखों सालों में धरती डगमगाने लगेगी, और मौसम बिगड़ सकते हैं।\n\n"
        "मूंगे जैसे कई समुद्री जीव, अपना जीवन चाँद के हिसाब से चलाते हैं। उनका चक्र बिगड़ जाएगा।\n\n"
        "तो सोचो ज़रा… चाँद सिर्फ़ चमकती गेंद नहीं, धरती का साथी है। सबसे पहले क्या बदलेगा? कमेंट में बताइए।"
    ),
}
BASE = "https://api.elevenlabs.io"
OUT = "voiceovers"
os.makedirs(OUT, exist_ok=True)

def call(method, path, body=None, raw=False):
    req = urllib.request.Request(BASE + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
            return r.status, (data if raw else json.loads(data or b"{}"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf8", "ignore")[:300]

cands = []
q = urllib.parse.urlencode({"language": "hi", "gender": "male", "use_cases": "narrative_story", "page_size": 8})
st, res = call("GET", "/v1/shared-voices?" + q)
print("shared-voices:", st)
if st == 200:
    for v in res.get("voices", []):
        cands.append({"id": v["voice_id"], "name": v.get("name", "voice"), "owner": v.get("public_owner_id"), "shared": True})
st, res = call("GET", "/v1/voices")
print("my voices:", st)
if st == 200:
    for v in res.get("voices", []):
        if (v.get("labels") or {}).get("gender") == "male":
            cands.append({"id": v["voice_id"], "name": v.get("name", "voice"), "owner": None, "shared": False})

made, seen, nvoices = [], set(), 0
for c in cands:
    if nvoices >= 3: break
    if c["id"] in seen: continue
    seen.add(c["id"])
    if c["shared"] and c["owner"]:
        st, res = call("POST", f"/v1/voices/add/{c['owner']}/{c['id']}", {"new_name": c["name"]})
        print("add voice", c["name"], st)
    safe = "".join(ch for ch in c["name"] if ch.isalnum()) or "voice"
    ok = False
    for key, text in TEXTS.items():
        body = {"text": text, "model_id": "eleven_multilingual_v2",
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.15, "speed": 0.95}}
        st, audio = call("POST", f"/v1/text-to-speech/{c['id']}?output_format=mp3_44100_128", body, raw=True)
        print("tts", c["name"], key, st)
        if st == 200:
            path = f"{OUT}/{nvoices + 1}_{safe}_{key}.mp3"
            open(path, "wb").write(audio); ok = True
            made.append({"file": path, "voice": c["name"], "voice_id": c["id"]})
        else:
            print("detail:", audio if isinstance(audio, str) else audio[:200]); break
    if ok: nvoices += 1

json.dump({"results": made}, open(f"{OUT}/voices.json", "w"), ensure_ascii=False, indent=2)
print("files made:", len(made))
if not made: sys.exit(1)
