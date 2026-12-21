# Inverter capanno SRNE (locale) – add-on Home Assistant

Legge in locale l'inverter all-in-one **Eco-Worthy 24V** del capanno (è un **SRNE HF**, protocollo *SRNE Modbus V1.96*, slave 1)
attraverso il suo dongle Wi-Fi/BLE **WFBLE.DTU.PlugPro** (Eybond, app SmartESS), senza cloud.

**Solo lettura**: l'add-on invia esclusivamente richieste Modbus funzione 03. Non c'è codice di scrittura
e non si sottoscrive a topic di comando.

## Come funziona
1. Il dongle (192.168.69.21, MAC CE:34:5F:AC:F5:20) apre una connessione TCP verso il cloud
   `8.218.202.213:18899` (e prova `www.eybond.com:38899`).
2. Il MikroTik la reindirizza (DNAT + masquerade) all'add-on su `192.168.69.98:18899` – vedi `regole-mikrotik.rsc`.
   Un filtro forward con tcp-reset impedisce al dongle di restare agganciato alla vecchia connessione cloud.
3. L'add-on manda `AT+DTUPN?\r\n`, il dongle risponde `AT+DTUPN:<PN>` e da lì il canale porta **Modbus RTU grezzo**
   (stesso trasporto di [Local-Cloud-Bridge](https://github.com/samuelolteanu/Local-Cloud-Bridge-for-Anenji-Easun-MPP-Solar-Inverters), ma con la mappa registri SRNE).
4. Ogni ~10 s legge i registri e pubblica su MQTT (`inverter_capanno/stato`) con discovery: dispositivo
   "Inverter capanno", area Capanno, 29 entità `sensor.capanno_inverter_capanno_*`.
5. Se un blocco di lettura fallisce, ogni sensore mantiene l'ultimo valore valido (dalla 0.1.3).
6. Il dongle tiene due connessioni (18899 e 38899): l'add-on ne usa una e tiene l'altra aperta come riserva (dalla 0.1.4; chiuderla lo faceva riconnettere ogni 13 s). La disponibilità
   va a `offline` solo dopo 180 s senza dongle.

MQTT: credenziali dal Supervisor (`services: mqtt:need`, broker add-on Mosquitto) lette dal socket unix `SUPERVISOR_SOCKET` (dalla 0.1.5: la chiamata TCP a http://supervisor è deprecata). Nessun segreto nel codice.

## Registri letti (FC03, indirizzi esadecimali)
| Blocco | Contenuto |
|---|---|
| 0x0100 ×4 | SOC %, tensione batteria (0,1 V), corrente batteria (0,1 A, + = scarica), temperatura batteria |
| 0x0107 ×5 | PV tensione (0,1 V), corrente (0,1 A), potenza (W), –, stato carica (0x010B) |
| 0x010E ×1 | potenza di carica totale (W) |
| 0x0210 ×19 | stato macchina, rete V/Hz, uscita V/Hz, carico W/VA/%, corrente carica da rete, temperature DC-DC/DC-AC/trasformatore |
| 0x0204 ×4 | codici guasto correnti |
| 0xF02D ×4 | Ah caricati/scaricati oggi, PV kWh oggi, carico kWh oggi (0,1 kWh) |
| 0xF03C ×2 | Ah caricati in batteria da rete oggi, kWh del carico presi da rete oggi |
| 0xF038 ×4 | PV kWh totale, carico kWh totale (32 bit, 0,1 kWh) |

Nota: leggere 0x0100 ×18 in un colpo dà eccezione "illegal data address" su questo modello: usare i blocchi sopra.
Il significato di 0x010B (stato carica) su questo modello è da verificare (riporta 1 anche in scarica).

## Installazione (local add-on)
Copiare `config.yaml`, `Dockerfile`, `run.py` in `/addons/inverter_capanno_srne/` su HA OS, poi
`ha store reload` e `ha apps install local_inverter_capanno_srne` (dopo un cambio di versione: `ha apps update`).
L'immagine non usa s6 (`ENTRYPOINT []`) così il processo riceve `SUPERVISOR_TOKEN`.

## Strumenti
- `strumenti/prova-lettura.py`: listener temporaneo usato per la prova di 10 minuti (solo FC03).
- `strumenti/simulazione.py`: test offline con dongle e broker finti.

## Rollback
Comandi in fondo a `regole-mikrotik.rsc`: tolte le regole il dongle torna da solo al cloud e l'app SmartESS riprende.
Add-on: `ha apps uninstall local_inverter_capanno_srne`, poi eliminare il dispositivo MQTT "Inverter capanno".

## Note versioni
- 0.1.6: i contatori di energia non possono calare per una lettura sbagliata (un calo vale solo se confermato da 3 letture).
  Il 21/12 alle 05:04 UTC una lettura a 0 aveva fatto contare a HA 1037 kWh di "produzione" e 4793 kWh di carico:
  statistiche corrette con recorder/adjust_sum_statistics.
- 0.1.7/0.1.8: contatori giornalieri da rete (0xF03C). 0xF04C (kWh caricati da rete) su questo modello vale sempre 0: tolto.
