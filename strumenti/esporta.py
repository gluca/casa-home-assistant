#!/usr/bin/env python3
"""Esporta da Home Assistant automazioni, script, plance e inventario in file YAML/Markdown leggibili.

Uso:  HA_URL=https://gandalf.magalotti.net HA_TOKEN=... python3 strumenti/esporta.py
Richiede: pip install websockets pyyaml
Il token NON va mai salvato nel repository.
"""
import asyncio, json, os, re, ssl, csv, datetime, pathlib
import websockets, yaml

URL = os.environ.get("HA_URL", "https://gandalf.magalotti.net").rstrip("/")
TOKEN = os.environ["HA_TOKEN"]
ROOT = pathlib.Path(__file__).resolve().parent.parent

# Raggruppamento per tema: cambia liberamente, serve solo a ordinare le cartelle.
TEMI = {
    "garage-cancelli-porte": ["disattiva_garage", "disattiva_carraio", "apro_garage", "chiudi_garage",
        "alza_serranda_con_nfc", "accendi_led_garage", "apri_pedonale", "apri_porta_di_casa", "apri_casa_da_etichetta",
        "garage_chiudi_serranda_se_nessuno_nel_box"],
    "luci": ["luci_esterne_accese", "luce_scale_automatica", "luce_studio_off_automatica", "luce_retro_da_interruttore",
        "luce_salotto_da_ingresso", "controlla_scale_da_pulsante", "commuta_luce_tavolo", "commuta_camminamento",
        "spegni_albero_di_natale", "nuova_automazione", "dimmer_pergola"],
    "presenza": ["spegne_tutte_le_luci_se_nessuno_in_casa", "qualcuno_in_casa",
        "sicurezza_salottocam_spenta_se_c_e_qualcuno_in_casa",
        "presenza_orologio_di_gianluca_in_casa_solo_se_indossato"],
    "clima-e-aria": ["umidita_bagno_mansarda_apri", "spegni_aspiratore_dopo_2_ore", "spegni_aspiratore",
        "riscaldamento_automatico", "accendi_antizanzare",
        "clima_riscaldamento_soggiorno_con_pompa_di_calore", "clima_override_manuale_riscaldamento"],
    "sistema": ["assenza_rete_elettrica", "aggiorna_dns_cloudflare", "forza_meter_on"],
}

class Dumper(yaml.SafeDumper):
    pass
def _str(d, s):
    return d.represent_scalar("tag:yaml.org,2002:str", s, style="|" if "\n" in s else None)
Dumper.add_representer(str, _str)
def to_yaml(o):
    return yaml.dump(o, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=120)

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

async def fetch():
    ca = os.path.expanduser("~/.ccr/ca-bundle.crt")
    kw = {"max_size": None}
    if os.path.exists(ca):
        kw["ssl"] = ssl.create_default_context(cafile=ca)
    ws_url = URL.replace("https://", "wss://").replace("http://", "ws://") + "/api/websocket"
    data = {}
    async with websockets.connect(ws_url, **kw) as ws:
        await ws.recv()
        await ws.send(json.dumps({"type": "auth", "access_token": TOKEN}))
        assert json.loads(await ws.recv())["type"] == "auth_ok", "token non valido"
        n = 0
        async def call(msg):
            nonlocal n
            n += 1
            msg["id"] = n
            await ws.send(json.dumps(msg))
            while True:
                r = json.loads(await ws.recv())
                if r.get("id") == n:
                    return r.get("result") if r.get("success") else None
        for key, msg in {
            "states": {"type": "get_states"}, "areas": {"type": "config/area_registry/list"},
            "floors": {"type": "config/floor_registry/list"}, "devices": {"type": "config/device_registry/list"},
            "entities": {"type": "config/entity_registry/list"}, "entries": {"type": "config_entries/get"},
            "dashboards": {"type": "lovelace/dashboards/list"},
        }.items():
            data[key] = await call(msg)
        data["lovelace"] = {"lovelace": await call({"type": "lovelace/config", "url_path": None})}
        for d in data["dashboards"]:
            data["lovelace"][d["url_path"]] = await call({"type": "lovelace/config", "url_path": d["url_path"]})
        data["autocfg"] = {}
        for s in data["states"]:
            dom, oid = s["entity_id"].split(".", 1)
            if dom == "automation" and s["attributes"].get("id"):
                data["autocfg"][s["entity_id"]] = await call({"type": "automation/config", "entity_id": s["entity_id"]})
            elif dom == "script":
                data["autocfg"][s["entity_id"]] = await call({"type": "script/config", "entity_id": s["entity_id"]})
    return data

def main():
    d = asyncio.run(fetch())
    areas = {a["area_id"]: a["name"] for a in d["areas"]}
    devs = {x["id"]: x for x in d["devices"]}
    ent_by_uid = {e["id"]: e for e in d["entities"]}
    states = {s["entity_id"]: s for s in d["states"]}
    entries = {e["entry_id"]: e for e in d["entries"]}
    def devname(x): return x.get("name_by_user") or x.get("name") or "?"
    def ename(eid):
        s = states.get(eid)
        return s["attributes"].get("friendly_name", eid) if s else eid

    # --- automazioni e script
    tema_of = {oid: t for t, l in TEMI.items() for oid in l}
    for sub in ("automazioni", "script", "plance"):
        p = ROOT / sub
        if p.exists():
            for f in p.rglob("*.yaml"): f.unlink()
    for eid, cfg in sorted(d["autocfg"].items()):
        if not cfg: continue
        cfg = cfg.get("config", cfg)
        dom, oid = eid.split(".", 1)
        s = states[eid]; a = s["attributes"]
        txt = json.dumps(cfg)
        legenda = []
        for did in sorted(set(re.findall(r'"device_id": "([0-9a-f]{32})"', txt))):
            legenda.append(f"#   dispositivo {did} = {devname(devs[did]) if did in devs else 'NON ESISTE PIÙ'}")
        for uid in sorted(set(re.findall(r'"entity_id": "([0-9a-f]{32})"', txt))):
            e = ent_by_uid.get(uid)
            legenda.append(f"#   entità {uid} = {e['entity_id'] + ' (' + ename(e['entity_id']) + ')' if e else 'NON ESISTE PIÙ'}")
        head = [f"# {a.get('friendly_name', oid)}", f"# Entità: {eid}"]
        if legenda:
            head += ["# Legenda degli ID usati sotto:"] + legenda
        if dom == "automation":
            path = ROOT / "automazioni" / tema_of.get(oid, "altro") / f"{oid}.yaml"
        else:
            path = ROOT / "script" / f"{oid}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(head) + "\n\n" + to_yaml(cfg))

    # --- plance
    titles = {x["url_path"]: x["title"] for x in d["dashboards"]}
    titles["lovelace"] = "Panoramica (predefinita)"
    (ROOT / "plance").mkdir(exist_ok=True)
    for url, cfg in d["lovelace"].items():
        if not cfg: continue
        (ROOT / "plance" / f"{slug(url)}.yaml").write_text(f"# Plancia: {titles.get(url, url)}  (/{url})\n\n" + to_yaml(cfg))

    # --- inventario dispositivi
    inv = ROOT / "inventario"; inv.mkdir(exist_ok=True)
    with open(inv / "dispositivi.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nome", "area", "produttore", "modello", "integrazione", "disabilitato"])
        for x in sorted(d["devices"], key=lambda x: (areas.get(x.get("area_id"), "~"), devname(x).lower())):
            if x.get("entry_type") == "service": continue
            integ = ",".join(sorted({entries[c]["domain"] for c in x.get("config_entries", []) if c in entries}))
            w.writerow([devname(x), areas.get(x.get("area_id"), ""), x.get("manufacturer") or "", x.get("model") or "",
                        integ, "sì" if x.get("disabled_by") else ""])
    with open(inv / "integrazioni.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["integrazione", "nome", "stato", "disabilitata"])
        for e in sorted(d["entries"], key=lambda e: (e["domain"], e["title"])):
            w.writerow([e["domain"], e["title"], e["state"], "sì" if e.get("disabled_by") else ""])
    print("Esportazione completata:", datetime.datetime.now().isoformat(timespec="minutes"))

if __name__ == "__main__":
    main()
