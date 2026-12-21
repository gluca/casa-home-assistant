#!/usr/bin/env python3
"""Inverter capanno SRNE (locale) - add-on Home Assistant.

Il dongle Eybond WFBLE.DTU.PlugPro dell'inverter Eco-Worthy/SRNE si collega
(via DNAT sul MikroTik) a questa porta credendo di parlare col cloud.
Dopo l'handshake AT+DTUPN? il canale porta Modbus RTU grezzo.

SOLA LETTURA: questo programma invia esclusivamente richieste Modbus
funzione 03 (read holding registers). Non esiste alcun percorso di
scrittura e non si sottoscrive a nessun topic MQTT di comando.
"""
import json
import os
import socket
import struct
import threading
import time

LISTEN_PORT = 18899
OPTIONS_FILE = "/data/options.json"
PREFIX = "inverter_capanno"
STATE_TOPIC = f"{PREFIX}/stato"
AVAIL_TOPIC = f"{PREFIX}/disponibile"
DISC_PREFIX = "homeassistant"


def log(*a):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- MQTT minimo
class MiniMQTT:
    """Client MQTT 3.1.1 minimo, solo CONNECT/PUBLISH QoS0/PINGREQ."""

    def __init__(self, host, port, user, password, client_id):
        self.host, self.port, self.user, self.password = host, port, user, password
        self.client_id = client_id
        self.sock = None
        self.lock = threading.Lock()
        self.last_tx = 0.0

    @staticmethod
    def _rlen(n):
        out = bytearray()
        while True:
            b = n % 128
            n //= 128
            out.append(b | (0x80 if n else 0))
            if not n:
                return bytes(out)

    @staticmethod
    def _str(s):
        b = s.encode()
        return struct.pack(">H", len(b)) + b

    def connect(self):
        self.close()
        s = socket.create_connection((self.host, self.port), timeout=10)
        flags = 0x02 | 0x04 | 0x20  # clean session, will flag, will retain
        will_qos = 0
        payload = self._str(self.client_id) + self._str(AVAIL_TOPIC) + self._str("offline")
        if self.user:
            flags |= 0x80
            payload += self._str(self.user)
        if self.password:
            flags |= 0x40
            payload += self._str(self.password)
        flags |= will_qos << 3
        var = self._str("MQTT") + bytes([4, flags]) + struct.pack(">H", 60)
        body = var + payload
        s.sendall(bytes([0x10]) + self._rlen(len(body)) + body)
        ack = s.recv(4)
        if len(ack) < 4 or ack[0] != 0x20 or ack[3] != 0:
            s.close()
            raise ConnectionError(f"CONNACK rifiutato: {ack.hex()}")
        s.settimeout(10)
        self.sock = s
        self.last_tx = time.time()
        log("MQTT connesso a", self.host, self.port)

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock = None

    def publish(self, topic, payload, retain=False):
        if isinstance(payload, (dict, list)):
            payload = json.dumps(payload, ensure_ascii=False)
        data = payload.encode() if isinstance(payload, str) else payload
        body = self._str(topic) + data
        pkt = bytes([0x30 | (1 if retain else 0)]) + self._rlen(len(body)) + body
        with self.lock:
            for attempt in (1, 2):
                try:
                    if not self.sock:
                        self.connect()
                    self.sock.sendall(pkt)
                    self.last_tx = time.time()
                    return
                except OSError as e:
                    log("MQTT errore publish:", e)
                    self.close()
                    if attempt == 2:
                        raise

    def keepalive(self):
        with self.lock:
            if self.sock and time.time() - self.last_tx > 30:
                try:
                    self.sock.sendall(b"\xc0\x00")
                    self.last_tx = time.time()
                    self.sock.settimeout(0.2)
                    try:
                        self.sock.recv(16)  # PINGRESP
                    except socket.timeout:
                        pass
                    self.sock.settimeout(10)
                except OSError:
                    self.close()


def mqtt_credentials():
    """Credenziali MQTT dal Supervisor: socket unix (SUPERVISOR_SOCKET) se c'e',
    altrimenti http://supervisor (TCP, deprecato)."""
    import http.client
    token = os.environ.get("SUPERVISOR_TOKEN")
    headers = {"Authorization": f"Bearer {token}"}
    sock_path = os.environ.get("SUPERVISOR_SOCKET")
    if sock_path:
        if sock_path.startswith("unix://"):
            sock_path = sock_path[len("unix://"):]

        class UnixHTTPConnection(http.client.HTTPConnection):
            def connect(self):
                self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                self.sock.settimeout(10)
                self.sock.connect(sock_path)

        c = UnixHTTPConnection("supervisor", timeout=10)
    else:
        c = http.client.HTTPConnection("supervisor", timeout=10)
    c.request("GET", "/services/mqtt", headers=headers)
    r = c.getresponse()
    body = r.read()
    if r.status != 200:
        raise RuntimeError(f"Supervisor /services/mqtt: HTTP {r.status}")
    d = json.loads(body)["data"]
    return d["host"], int(d["port"]), d.get("username"), d.get("password")


# ---------------------------------------------------------------- Modbus (solo FC03)
def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if c & 1 else c >> 1
    return struct.pack("<H", c)


def read_request(slave, start, count):
    # UNICA richiesta che questo programma sa costruire: funzione 03 (lettura).
    p = struct.pack(">BBHH", slave, 0x03, start, count)
    return p + crc16(p)


def s16(v):
    return v - 65536 if v > 32767 else v


MACHINE_STATE = {
    0: "Ritardo accensione", 1: "Standby", 2: "Inizializzazione", 3: "Avvio graduale",
    4: "Da rete", 5: "Da inverter", 6: "Inverter verso rete", 7: "Rete verso inverter",
    8: "Attivazione batteria", 9: "Spento manualmente", 10: "Guasto",
}
CHARGE_STATE = {
    0: "Non in carica", 1: "Carica rapida", 2: "Tensione costante", 4: "Mantenimento",
    5: "Riservato", 6: "Attivazione litio", 8: "Carica completa",
}

# (chiave, nome, unita, device_class, state_class, icona)
SENSORS = [
    ("batteria_soc", "Batteria carica", "%", "battery", "measurement", None),
    ("batteria_tensione", "Batteria tensione", "V", "voltage", "measurement", None),
    ("batteria_corrente", "Batteria corrente (scarica +)", "A", "current", "measurement", None),
    ("batteria_potenza", "Batteria potenza (scarica +)", "W", "power", "measurement", None),
    ("pv_tensione", "Pannelli tensione", "V", "voltage", "measurement", "mdi:solar-panel"),
    ("pv_corrente", "Pannelli corrente", "A", "current", "measurement", "mdi:solar-panel"),
    ("pv_potenza", "Pannelli potenza", "W", "power", "measurement", "mdi:solar-power"),
    ("carica_potenza", "Potenza di carica totale", "W", "power", "measurement", "mdi:battery-charging"),
    ("carica_stato", "Stato carica", None, None, None, "mdi:battery-sync"),
    ("stato", "Modalità", None, None, None, "mdi:state-machine"),
    ("rete_tensione", "Rete tensione", "V", "voltage", "measurement", "mdi:transmission-tower"),
    ("rete_frequenza", "Rete frequenza", "Hz", "frequency", "measurement", None),
    ("rete_corrente_carica", "Rete corrente di carica", "A", "current", "measurement", None),
    ("uscita_tensione", "Uscita tensione", "V", "voltage", "measurement", None),
    ("uscita_frequenza", "Uscita frequenza", "Hz", "frequency", "measurement", None),
    ("carico_potenza", "Carico potenza", "W", "power", "measurement", "mdi:home-lightning-bolt"),
    ("carico_potenza_apparente", "Carico potenza apparente", "VA", "apparent_power", "measurement", None),
    ("carico_percentuale", "Carico percentuale", "%", "power_factor", "measurement", "mdi:gauge"),
    ("temperatura_dcdc", "Temperatura DC-DC", "°C", "temperature", "measurement", None),
    ("temperatura_dcac", "Temperatura DC-AC", "°C", "temperature", "measurement", None),
    ("temperatura_trasformatore", "Temperatura trasformatore", "°C", "temperature", "measurement", None),
    ("pv_energia_oggi", "Pannelli energia oggi", "kWh", "energy", "total_increasing", "mdi:solar-power"),
    ("carico_energia_oggi", "Carico energia oggi", "kWh", "energy", "total_increasing", None),
    ("batteria_ah_carica_oggi", "Batteria Ah caricati oggi", "Ah", None, "total_increasing", "mdi:battery-plus"),
    ("batteria_ah_scarica_oggi", "Batteria Ah scaricati oggi", "Ah", None, "total_increasing", "mdi:battery-minus"),
    ("pv_energia_totale", "Pannelli energia totale", "kWh", "energy", "total_increasing", "mdi:solar-power"),
    ("carico_energia_totale", "Carico energia totale", "kWh", "energy", "total_increasing", None),
    ("rete_carica_ah_oggi", "Rete: Ah caricati in batteria oggi", "Ah", None, "total_increasing", "mdi:transmission-tower-import"),
    ("carico_da_rete_oggi", "Carico alimentato da rete oggi", "kWh", "energy", "total_increasing", "mdi:transmission-tower-export"),
    ("codici_guasto", "Codici guasto", None, None, None, "mdi:alert-circle-outline"),
]


# sensori tolti (registro non supportato su questo modello): discovery svuotata
REMOVED = ["rete_carica_kwh_oggi"]


def publish_discovery(mq):
    device = {
        "identifiers": ["inverter_capanno_srne"],
        "name": "Inverter capanno",
        "manufacturer": "Eco-Worthy (SRNE)",
        "model": "All-in-one 24V (dongle WFBLE.DTU.PlugPro)",
        "suggested_area": "Capanno",
    }
    for key, name, unit, dc, sc, icon in SENSORS:
        cfg = {
            "name": name,
            "unique_id": f"{PREFIX}_{key}",
            "object_id": f"{PREFIX}_{key}",
            "state_topic": STATE_TOPIC,
            "value_template": "{{ value_json.%s }}" % key,
            "availability_topic": AVAIL_TOPIC,
            "device": device,
        }
        if unit:
            cfg["unit_of_measurement"] = unit
        if dc:
            cfg["device_class"] = dc
        if sc:
            cfg["state_class"] = sc
        if icon:
            cfg["icon"] = icon
        mq.publish(f"{DISC_PREFIX}/sensor/{PREFIX}/{key}/config", cfg, retain=True)
    bcfg = {
        "name": "Collegamento dongle",
        "unique_id": f"{PREFIX}_collegamento",
        "object_id": f"{PREFIX}_collegamento",
        "state_topic": AVAIL_TOPIC,
        "payload_on": "online",
        "payload_off": "offline",
        "device_class": "connectivity",
        "entity_category": "diagnostic",
        "device": device,
    }
    mq.publish(f"{DISC_PREFIX}/binary_sensor/{PREFIX}/collegamento/config", bcfg, retain=True)
    for key in REMOVED:
        mq.publish(f"{DISC_PREFIX}/sensor/{PREFIX}/{key}/config", "", retain=True)
    log("discovery pubblicata:", len(SENSORS) + 1, "entità")


# ---------------------------------------------------------------- server dongle
class DongleSession:
    def __init__(self, conn, addr, slave):
        self.conn, self.addr, self.slave = conn, addr, slave

    def _flush(self):
        self.conn.settimeout(0.05)
        try:
            while self.conn.recv(1024):
                pass
        except (socket.timeout, BlockingIOError):
            pass
        except OSError:
            raise

    def read(self, start, count, timeout=3.0):
        """Legge registri con FC03. None se eccezione Modbus o risposta non valida."""
        self._flush()
        self.conn.sendall(read_request(self.slave, start, count))
        need = 5 + 2 * count
        buf = b""
        deadline = time.time() + timeout
        while time.time() < deadline:
            self.conn.settimeout(max(0.05, deadline - time.time()))
            try:
                chunk = self.conn.recv(1024)
            except socket.timeout:
                break
            if not chunk:
                raise ConnectionError("dongle disconnesso")
            buf += chunk
            if len(buf) >= 5 and buf[1] == 0x83:
                return None
            if len(buf) >= need:
                break
        if len(buf) < need or buf[0] != self.slave or buf[1] != 3 or buf[2] != 2 * count:
            return None
        if crc16(buf[: 3 + 2 * count]) != buf[3 + 2 * count: need]:
            return None
        return list(struct.unpack(">%dH" % count, buf[3: 3 + 2 * count]))


def poll_once(sess):
    d = {}
    dc = sess.read(0x100, 4)
    if dc is None:
        return None
    soc, vb, ib = dc[0], dc[1] / 10, s16(dc[2]) / 10
    d.update(batteria_soc=soc, batteria_tensione=vb, batteria_corrente=ib,
             batteria_potenza=round(vb * ib))
    time.sleep(0.3)
    pv = sess.read(0x107, 5)
    if pv:
        d.update(pv_tensione=pv[0] / 10, pv_corrente=pv[1] / 10, pv_potenza=pv[2],
                 carica_stato=CHARGE_STATE.get(pv[4], f"Codice {pv[4]}"))
    time.sleep(0.3)
    cp = sess.read(0x10E, 1)
    if cp:
        d["carica_potenza"] = cp[0]
    time.sleep(0.3)
    inv = sess.read(0x210, 0x13)
    if inv:
        d.update(
            stato=MACHINE_STATE.get(inv[0], f"Codice {inv[0]}"),
            rete_tensione=inv[3] / 10, rete_frequenza=inv[5] / 100,
            uscita_tensione=inv[6] / 10, uscita_frequenza=inv[8] / 100,
            carico_potenza=inv[0xB], carico_potenza_apparente=inv[0xC],
            rete_corrente_carica=inv[0xE] / 10, carico_percentuale=inv[0xF],
            temperatura_dcdc=s16(inv[0x10]) / 10, temperatura_dcac=s16(inv[0x11]) / 10,
            temperatura_trasformatore=s16(inv[0x12]) / 10,
        )
    time.sleep(0.3)
    flt = sess.read(0x204, 4)
    if flt is not None:
        codes = [str(c) for c in flt if c]
        d["codici_guasto"] = ", ".join(codes) if codes else "Nessuno"
    time.sleep(0.3)
    day = sess.read(0xF02D, 4)
    if day:
        d.update(batteria_ah_carica_oggi=day[0], batteria_ah_scarica_oggi=day[1],
                 pv_energia_oggi=day[2] / 10, carico_energia_oggi=day[3] / 10)
    time.sleep(0.3)
    line = sess.read(0xF03C, 2)
    if line:
        d.update(rete_carica_ah_oggi=line[0], carico_da_rete_oggi=line[1] / 10)
    time.sleep(0.3)
    tot = sess.read(0xF038, 4)
    if tot:
        pv_tot = ((tot[0] << 16) | tot[1]) / 10
        load_tot = ((tot[2] << 16) | tot[3]) / 10
        # salvaguardia: alcune versioni usano l'ordine opposto delle word
        if pv_tot > 1e6:
            pv_tot = ((tot[1] << 16) | tot[0]) / 10
            load_tot = ((tot[3] << 16) | tot[2]) / 10
        d.update(pv_energia_totale=pv_tot, carico_energia_totale=load_tot)
    return d


# ultimo valore valido di ogni sensore: se un blocco di lettura fallisce si
# ripubblica il valore precedente invece di lasciare il sensore vuoto.
LAST = {}

# contatori di energia (total_increasing): una lettura sbagliata che li porta
# a un valore piu' basso (es. 0) farebbe contare a HA un "azzeramento" e poi
# di nuovo tutto il totale. Un calo si accetta solo se confermato da 3 letture
# consecutive (vale anche per l'azzeramento di mezzanotte dei contatori giornalieri).
COUNTERS = ("pv_energia_totale", "carico_energia_totale", "pv_energia_oggi",
            "carico_energia_oggi", "batteria_ah_carica_oggi", "batteria_ah_scarica_oggi",
            "rete_carica_ah_oggi", "carico_da_rete_oggi")
_drop_seen = {}


def guard_counters(data):
    for k in COUNTERS:
        if k not in data or k not in LAST:
            continue
        new, old = data[k], LAST[k]
        if new >= old:
            _drop_seen.pop(k, None)
            continue
        n = _drop_seen.get(k, (None, 0))
        n = (new, n[1] + 1) if n[0] == new else (new, 1)
        _drop_seen[k] = n
        if n[1] < 3:
            log(f"{k}: calo sospetto {old} -> {new} ignorato ({n[1]}/3)")
            data[k] = old
        else:
            log(f"{k}: calo {old} -> {new} confermato")
            _drop_seen.pop(k, None)
    # i totali non possono valere 0 se prima erano > 0
    return data


def merge_last(data):
    data = guard_counters(dict(data))
    LAST.update({k: v for k, v in data.items() if v is not None})
    return dict(LAST)


def main():
    opts = {"poll_seconds": 10, "slave_id": 1}
    try:
        with open(OPTIONS_FILE) as f:
            opts.update(json.load(f))
    except OSError:
        pass
    host, port, user, pw = mqtt_credentials()
    mq = MiniMQTT(host, port, user, pw, "inverter-capanno-srne")
    while True:
        try:
            mq.connect()
            break
        except OSError as e:
            log("MQTT non raggiungibile, riprovo:", e)
            time.sleep(10)
    publish_discovery(mq)
    mq.publish(AVAIL_TOPIC, "offline", retain=True)

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", LISTEN_PORT))
    srv.listen(4)
    srv.settimeout(5)
    log("in ascolto su", LISTEN_PORT, "- solo lettura FC03, slave", opts["slave_id"])

    # il dongle chiude e riapre la connessione ogni 1-2 minuti: la disponibilita'
    # va a "offline" solo se resta scollegato piu' di OFFLINE_AFTER secondi.
    OFFLINE_AFTER = 180
    lost_since = None
    online_published = False
    spare = None  # seconda connessione valida del dongle (es. porta 38899), tenuta aperta

    def handshake(c):
        try:
            c.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            c.settimeout(5)
            c.sendall(b"AT+DTUPN?\r\n")
            return c.recv(256).decode(errors="ignore").strip()
        except OSError:
            return ""

    def close(c):
        try:
            c.close()
        except OSError:
            pass

    while True:
        mq.keepalive()
        if lost_since and online_published and time.time() - lost_since > OFFLINE_AFTER:
            mq.publish(AVAIL_TOPIC, "offline", retain=True)
            online_published = False
            log("dongle assente da piu' di", OFFLINE_AFTER, "s: entita' non disponibili")
        if spare:
            conn, addr = spare
            spare = None
            log("uso la connessione di riserva da", addr)
        else:
            try:
                conn, addr = srv.accept()
            except socket.timeout:
                continue
            reply = handshake(conn)
            if not reply:
                log("connessione senza handshake da", addr, ": chiusa")
                close(conn)
                continue
            log("dongle collegato da", addr, "->", reply)
        sess = DongleSession(conn, addr, int(opts["slave_id"]))
        failures = 0
        try:
            while True:
                data = poll_once(sess)
                if data is None:
                    failures += 1
                    if failures >= 3 and spare:
                        log("letture fallite: passo alla connessione di riserva")
                        break
                    if failures >= 6:
                        log("6 letture fallite, chiudo la sessione")
                        break
                else:
                    if not online_published:
                        mq.publish(AVAIL_TOPIC, "online", retain=True)
                        online_published = True
                    lost_since = None
                    failures = 0
                    mq.publish(STATE_TOPIC, merge_last(data))
                mq.keepalive()
                time.sleep(int(opts["poll_seconds"]))
                # nuove connessioni: senza handshake si chiudono; se valide si tengono
                # aperte come riserva (il dongle ne mantiene due, 18899 e 38899:
                # chiuderne una lo fa solo riconnettere di continuo).
                srv.settimeout(0.01)
                try:
                    newc, newa = srv.accept()
                except socket.timeout:
                    newc = None
                finally:
                    srv.settimeout(5)
                if newc:
                    if handshake(newc):
                        if spare:
                            close(spare[0])
                        spare = (newc, newa)
                        log("connessione di riserva dal dongle", newa)
                    else:
                        close(newc)
        except (OSError, ConnectionError) as e:
            log("sessione terminata:", e)
        finally:
            close(conn)
            lost_since = lost_since or time.time()

if __name__ == "__main__":
    main()
