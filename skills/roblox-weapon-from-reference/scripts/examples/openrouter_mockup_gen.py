# Concept mockups via OpenRouter (google/gemini-3-pro-image). Key from env OPENROUTER_API_KEY only.
# Usage: python3 openrouter_mockup_gen.py <style_ref.png> <out_dir> [GunCode ...]
# style_ref = a render of a weapon already in your game, so the mockup matches your style.
import base64, json, os, sys, urllib.request
REF = sys.argv[1]
OUTDIR = sys.argv[2]
os.makedirs(OUTDIR, exist_ok=True)
COMMON = ("Concept design sheet for ONE game weapon: a LOW-POLY speargun for a bright, chunky Roblox underwater game. "
          "Two views of the SAME gun on one sheet: on top a clean orthographic LEFT SIDE VIEW with the muzzle pointing RIGHT, "
          "below it a 3/4 front perspective view. Low-poly faceted shapes with small bevels, flat solid colours, no textures, "
          "no decals, no scratches, no text or labels, no hands, no background scene: plain light grey studio background with a "
          "soft floor shadow. Every real part where a real weapon has it: pistol grip with trigger and trigger guard under the "
          "receiver, a magazine that seats into the body, a barrel concentric with the bore, the loaded spear/projectile sitting "
          "in the bore with its tip just past the muzzle. Nothing floating. Match the low-poly toy-like style, proportions and "
          "rendering of the reference speargun image (first image), but this is a NEW, bigger, more premium legendary weapon. ")
GUNS = {
 "Solarflare": "The gun: SOLARFLARE, a heavy plasma-ray MINIGUN. Rear: a boxy charcoal reactor housing with, on top, a "
   "horizontal glass cylinder showing a white-hot glowing plasma core ringed by two glowing orange rings, gold clamp bands. "
   "Middle: receiver with burnt-orange side panels, five thin heat-sink fins on top, a big charcoal carry handle with gold "
   "bolts. Front: a six-barrel rotating cluster (six thin barrels around a central emitter tube, three clamp rings), the last "
   "part of each barrel glowing orange, a vented shroud over the rear half of the cluster with orange glow in the vents, a "
   "front vertical grip under the shroud. A chunky plasma CELL magazine with an orange glowing window on the left side. "
   "A glowing orange plasma slug with a white-hot core sits in the central emitter. Colours: charcoal, gunmetal, burnt "
   "orange, brass/gold trim; glow: white-hot, plasma orange, red.",
 "TempestRail": "The gun: TEMPEST RAIL, a long sleek storm RAILGUN. Two parallel silver rails (top and bottom) run the "
   "front half with a narrow gap between them; their inner faces glow electric cyan. Four navy capacitor coil rings with gold "
   "edges clamp the rails. Navy angular receiver with silver trim; on top-rear a glowing cyan storm-orb inside a small gold "
   "cage with a violet glowing ring around it. Low short optic on top with a cyan lens. Navy-and-silver skeleton stock with "
   "a cheek pad. A capacitor battery magazine inserted from below in front of the grip with three violet glowing charge bars. "
   "Forked silver prongs at the front tip of each rail. A long slim silver spear with a cyan glowing three-blade head rides "
   "in the rail gap, tip just past the rail tips. Colours: navy, silver steel, gold accents; glow: cyan, violet.",
 "Krakenhook": "The gun: KRAKENHOOK, an organic-mechanical abyssal tentacle launcher shaped like a squid's mantle. Tapered "
   "deep-purple mantle body with a plum underside, ridged armour plates along the top, three glowing teal bioluminescent "
   "spots per side. At the muzzle, FOUR curling tentacle claws (top, bottom, left, right) around the bore, each three "
   "tapered segments curling slightly inward, suction cups on the inner faces, bone-white claw tips; they frame the bore "
   "without blocking it. Under the barrel in front of the trigger a translucent plum ink-sac bulb with a glowing magenta core. "
   "A coiled-tentacle DRUM magazine on the right side with a teal glowing rim. Grip wrapped in three ridged plum rings, dark "
   "trigger and guard, a short organic stock ending in a fin. A barbed hook spear (dark shaft, three teal glowing barbs) "
   "sits in the bore, tip just past the claw roots. Colours: deep purple, plum, bone-white trim; glow: teal, magenta.",
}
def b64(p): return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()
key = os.environ["OPENROUTER_API_KEY"]
which = sys.argv[3:] or list(GUNS)
for code in which:
    out = os.path.join(OUTDIR, f"{code}_mockup.png")
    body = {"model": "google/gemini-3-pro-image", "modalities": ["image", "text"],
            "image_config": {"aspect_ratio": "16:9", "image_size": "2K"},
            "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": b64(REF)}},
                {"type": "text", "text": COMMON + GUNS[code]}]}]}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=240))
    except urllib.error.HTTPError as e:
        print(code, "HTTP", e.code, e.read()[:300]); continue
    imgs = r["choices"][0]["message"].get("images") or []
    if not imgs: print(code, "no image:", str(r)[:300]); continue
    url = imgs[0]["image_url"]["url"]
    open(out, "wb").write(base64.b64decode(url.split(",", 1)[1]))
    print(code, "->", out, "cost", r.get("usage", {}).get("cost"))
