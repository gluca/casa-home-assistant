#!/usr/bin/env python3
# Applica un set (default andrsrxn) a una plancia intera, riusando mappa e regole di genera.py.
# Uso: applica.py mappa.txt stati.json zip_iconify in.json out.json [set]
import json, re, sys, zipfile
src = open(__file__.replace("applica.py", "genera.py")).read().split("ov = json.load")[0]
sys.argv = [sys.argv[0], sys.argv[1]] + sys.argv[2:]
g = {"__name__": "genera"}
exec(src, g)
mappa, stati, zpath, fin, fout = sys.argv[1:6]
SET = sys.argv[6] if len(sys.argv) > 6 else "andrsrxn"
i = g["SETS"].index(SET)
zf = zipfile.ZipFile(zpath)
d = json.load(zf.open(f"icon-sets-master/json/{SET}.json"))
names = set(d["icons"]) | set(d.get("aliases", {}))
from_mdi_orig = g["from_mdi"]
direct = {}
def from_mdi(icon):
    c = from_mdi_orig(icon)
    if c:
        return c
    if isinstance(icon, str) and icon.startswith("mdi:"):
        n = icon[4:]
        for cand in (n, re.sub(r"-(outline|variant)$", "", n)):
            if cand in names:  # stesso nome nel set: concetto temporaneo
                g["M"].setdefault("=" + cand, [cand] * len(g["SETS"]))
                direct[icon] = cand
                return "=" + cand
    return None
g["from_mdi"] = from_mdi
st = json.load(open(stati))
if isinstance(st, list):
    st = {s["entity_id"]: s for s in st}
for s in st.values():
    s.setdefault("attributes", {"icon": s.get("icon"), "device_class": s.get("device_class")})
cfg = json.load(open(fin))
if "views" in cfg:
    cfg["views"] = [g["conv"](v, i, st) for v in cfg["views"]]
json.dump(cfg, open(fout, "w"), ensure_ascii=False, indent=1)
print(fin, "| stesso nome:", direct, "| non mappate:", sorted(g["unmapped"]))
