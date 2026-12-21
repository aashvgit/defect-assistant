# find_model.py
from google import genai

c = genai.Client()
bad = ("image", "tts", "audio", "live", "embedding", "veo", "imagen", "robotics")
names = [m.name.removeprefix("models/") for m in c.models.list()
         if "generateContent" in (m.supported_actions or [])
         and "flash" in m.name and not any(b in m.name for b in bad)]

for n in names[:8]:
    try:
        r = c.models.generate_content(model=n, contents="Say OK")
        print("WORKS:", n)
    except Exception as e:
        print("fails:", n, "->", str(e)[:60])