#!/usr/bin/env python3
# Uso: genera.py mappa.txt overview.json stati.json out.json
import copy, json, re, sys
SETS = ["andrsrxn", "fa6-solid", "ph", "material-symbols", "tabler"]
TITLES = ["Andrés Raxón", "Font Awesome", "Phosphor", "Material Symbols", "Tabler"]
M = {}
for line in open(sys.argv[1]):
    p = line.split()
    if p:
        M[p[0]] = p[1:]
DOMAIN = {"light": "lightbulb", "switch": "toggle-switch", "script": "script", "automation": "robot",
          "climate": "thermostat", "lock": "lock", "fan": "fan", "camera": "cctv", "input_boolean": "toggle-switch",
          "input_number": "numeric", "number": "numeric", "button": "gesture-tap-button", "input_button": "gesture-tap-button",
          "valve": "sprinkler", "weather": "weather-partly-cloudy", "device_tracker": "map-marker", "scene": "script",
          "vacuum": "robot", "water_heater": "thermometer", "calendar": "calendar", "timer": "timer-cog"}
DC = {"cover.garage": "garage", "cover.gate": "gate", "cover.door": "door", "cover": "window-shutter",
      "binary_sensor.door": "door", "binary_sensor.garage_door": "garage", "binary_sensor.window": "window-closed",
      "binary_sensor.opening": "door", "binary_sensor.motion": "motion-sensor", "binary_sensor.occupancy": "motion-sensor",
      "binary_sensor.presence": "motion-sensor", "binary_sensor.moisture": "water", "binary_sensor.connectivity": "wifi",
      "binary_sensor.power": "flash", "sensor.temperature": "thermometer", "sensor.humidity": "humidity",
      "sensor.power": "power", "sensor.energy": "lightning-bolt", "sensor.battery": "battery", "sensor.voltage": "flash",
      "sensor.current": "flash", "sensor.pressure": "gauge", "sensor.atmospheric_pressure": "gauge",
      "sensor.illuminance": "weather-sunny", "sensor.wind_speed": "weather-windy", "sensor.precipitation": "weather-rainy",
      "sensor.precipitation_intensity": "weather-rainy", "sensor.timestamp": "calendar", "sensor.duration": "timer-cog",
      "sensor.moisture": "humidity", "media_player.tv": "television", "media_player.speaker": "speaker", "media_player": "speaker"}
KW = [("lightbulb|lamp|ceiling-light|led", "lightbulb"), ("garage", "garage"), ("gate", "gate"), ("door", "door"),
      ("thermometer|temperature", "thermometer"), ("water-percent|humidity", "humidity"), ("radiator|fire|heat", "radiator"),
      ("flash|lightning|bolt|power", "flash"), ("fan", "fan"), ("sprinkler|water", "sprinkler"), ("tv|television", "television"),
      ("speaker", "speaker"), ("cctv|cam", "cctv"), ("robot", "robot"), ("bed", "bed"), ("sofa", "sofa"),
      ("weather", "weather-partly-cloudy"), ("account|person", "account"), ("beer|keg", "beer"), ("coffee", "coffee"),
      ("air-conditioner|snowflake", "air-conditioner"), ("shower|bath", "shower"), ("flower|leaf|grass|plant|sprout", "flower"),
      ("motion|walk|run", "motion-sensor"), ("bell", "bell"), ("cog|gear", "cog"), ("eye", "eye"), ("wifi|^lan|router|ethernet", "wifi"),
      ("battery", "battery")]
EIDKW = [("wind", "weather-windy"), ("rain|pioggia", "weather-rainy"), ("temperat", "thermometer"),
         ("umidit|humid", "humidity"), ("presenza|motion|movimento", "motion-sensor"), ("backup", "backup-restore"),
         ("power|consumption|potenza|consumo", "flash"), ("lux|solar", "weather-sunny"), ("pressure|pressione", "gauge")]
SKIP_TYPES = {"thermostat", "weather-forecast", "picture-entity", "camera", "gauge", "history-graph",
              "statistics-graph", "sensor", "media-control", "map", "picture-glance"}
unmapped = {}

def from_mdi(icon):
    if not isinstance(icon, str) or not icon.startswith("mdi:"):
        return None
    n = icon[4:]
    if n in M:
        return n
    b = re.sub(r"-(outline|variant|off|on|open|closed)$", "", n)
    if b in M:
        return b
    for pat, c in KW:
        if re.search(pat, n):
            return c
    return None

def for_entity(eid, states):
    a = states.get(eid, {}).get("attributes", {})
    c = from_mdi(a.get("icon"))
    if c:
        return c
    dom = eid.split(".")[0]
    dc = a.get("device_class")
    r = DC.get(f"{dom}.{dc}") or DC.get(dom) or DOMAIN.get(dom)
    if r:
        return r
    for pat, c in EIDKW:
        if re.search(pat, eid):
            return c
    return None

def conv(node, i, states):
    if isinstance(node, list):
        return [conv(x, i, states) for x in node]
    if not isinstance(node, dict):
        return node
    out = {k: conv(v, i, states) for k, v in node.items()}
    if isinstance(out.get("icon"), str):
        c = from_mdi(out["icon"])
        if c:
            out["icon"] = f"{SETS[i]}:{M[c][i]}"
        else:
            unmapped[out["icon"]] = 1
    elif isinstance(out.get("entity"), str):
        eid = out["entity"]
        if (eid.startswith("person.") or out.get("type") in SKIP_TYPES or out.get("show_entity_picture")
                or any(k in out for k in ("condition", "state", "state_not", "above", "below"))):
            return out
        c = for_entity(eid, states)
        if c:
            out["icon"] = f"{SETS[i]}:{M[c][i]}"
        else:
            unmapped[eid] = 1
    return out

ov = json.load(open(sys.argv[2]))
st = json.load(open(sys.argv[3]))
if isinstance(st, list):
    st = {s["entity_id"]: s for s in st}
for s in st.values():  # accetta anche il formato ridotto {entity_id, state, icon, device_class}
    s.setdefault("attributes", {"icon": s.get("icon"), "device_class": s.get("device_class")})
casa = next(v for v in ov["views"] if v.get("path") == "casa")
v0 = copy.deepcopy(casa)
v0.update(title="Attuale (MDI)", path="mdi", icon="mdi:home")
views = [v0]
for i, s in enumerate(SETS):
    v = conv(copy.deepcopy(casa), i, st)
    v.update(title=TITLES[i], path=s, icon=f"{s}:{M['home'][i]}")
    views.append(v)
json.dump({"title": "Prova icone", "views": views}, open(sys.argv[4], "w"), ensure_ascii=False, indent=1)
print("Non mappate:", sorted(unmapped))
