import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
if not KEY:
    sys.exit("Missing ELEVENLABS_API_KEY")

BASE = "https://api.elevenlabs.io"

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
        with urllib.request.urlopen(req, timeout=120) as r:
            p = r.read()
            return r.status, (p if raw else json.loads(p or b"{}"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")[:500]

st, sub = call("GET", "/v1/user/subscription")
print("SUB:", st, json.dumps({
    "tier": sub.get("tier"),
    "char_count": sub.get("character_count"),
    "char_limit": sub.get("character_limit"),
    "voice_slots_used": sub.get("voice_slots_used"),
    "voice_limit": sub.get("voice_limit"),
} if isinstance(sub, dict) else sub))

st, models = call("GET", "/v1/models")
print("MODELS:", st)
if st == 200 and isinstance(models, list):
    for m in models:
        langs = [l.get("language_id") for l in (m.get("languages") or [])]
        print(f"  model: {m.get('model_id')} | can_tts={m.get('can_do_text_to_speech')} | has_hi={'hi' in langs} | style={m.get('can_use_style')}")

st, mv = call("GET", "/v1/voices")
print("MY VOICES:", st)
if st == 200 and isinstance(mv, dict):
    for v in mv.get("voices", []):
        l = v.get("labels") or {}
        print(f"  my: {v['voice_id']} | {v.get('name')} | cat={v.get('category')} | lang={l.get('language')} | accent={l.get('accent')} | gender={l.get('gender')} | age={l.get('age')} | desc={l.get('description')}")

for gender in ("male", "female"):
    q = urllib.parse.urlencode({"language": "hi", "gender": gender, "page_size": 15, "sort": "usage_character_count_1y"})
    st, sv = call("GET", "/v1/shared-voices?" + q)
    print(f"SHARED HI {gender}:", st)
    if st == 200 and isinstance(sv, dict):
        for v in sv.get("voices", [])[:15]:
            print(f"  hi_{gender}: {v.get('voice_id')} | owner={v.get('public_owner_id')} | {v.get('name')} | accent={v.get('accent')} | age={v.get('age')} | use={v.get('use_case')} | free={v.get('free_users_allowed')} | desc={str(v.get('descriptive') or v.get('description',''))[:80]}")
    else:
        print("  err:", sv)
