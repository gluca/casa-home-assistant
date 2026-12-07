# Casa – Home Assistant

Archivio della configurazione di Home Assistant di casa (gandalf). Serve a:
- avere una **copia leggibile** di automazioni, script e plance;
- vedere **cosa è cambiato e quando** (ogni modifica è un commit);
- poter **tornare indietro** se una modifica non va bene.

## Come è organizzato

| Cartella | Contenuto |
|---|---|
| `automazioni/` | Una automazione per file, divise per tema (luci, garage-cancelli-porte, presenza, clima-e-aria, sistema). |
| `script/` | Gli script, uno per file. |
| `plance/` | Le plance (dashboard) esportate in YAML. |
| `inventario/` | Elenco di dispositivi e integrazioni in CSV (si apre con Excel). |
| `strumenti/esporta.py` | Lo script che rigenera tutti i file sopra leggendo da Home Assistant. |
| `REPORT.md` | L'ultima valutazione dello stato dell'impianto. |

In testa a ogni automazione c'è una **legenda**: quando Home Assistant usa degli ID incomprensibili
(es. `device_id: 2fa36aaf...`) la legenda dice a quale dispositivo o entità corrispondono.

## Come si aggiorna

Le automazioni continuano a vivere in Home Assistant e si possono modificare dall'interfaccia come sempre.
Questo repository è la "fotografia": dopo una modifica si rilancia l'esportazione e si fa un commit.

```bash
pip install websockets pyyaml
HA_URL=https://gandalf.magalotti.net HA_TOKEN=<token> python3 strumenti/esporta.py
git add -A && git commit -m "Descrizione della modifica"
```

Il token **non va mai** messo nei file del repository.

## Idee per il futuro (da fare)
- Reinserire i sensori di temperatura di cucina, bagni e camera di Gioele (batterie scariche): il riscaldamento li usa da soli appena tornano disponibili.
- Presenza nelle singole stanze.
- Reinstallare le valvole termostatiche e regolare la temperatura stanza per stanza (progetto separato).
