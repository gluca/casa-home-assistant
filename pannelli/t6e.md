# Pannelli touch T6E

Appunti su quello che abbiamo scoperto finora sui pannelli touch a parete (Tuya T6E) usati con Home Assistant.
Servono per non dover ripetere le prove la prossima volta.

## Kit per preparare un pannello

La procedura completa per portare un T6E nuovo alla stessa configurazione dei pannelli di Gioele e
Gianluca, con i comandi esatti, è in [t6e-kit/README.md](t6e-kit/README.md). Versioni, firme e origine
di ogni file sono in [t6e-kit/MANIFEST.txt](t6e-kit/MANIFEST.txt). Gli APK sono allegati alla release
privata [pannelli-t6e-kit-2026-12-15](https://github.com/gluca/casa-home-assistant/releases/tag/pannelli-t6e-kit-2026-12-15).

## Tenere aggiornati i pacchetti

- **Script `t6e-kit/aggiorna-pannelli.sh`** (consigliato): gira sul PC via ADB. Senza opzioni confronta
  le versioni sui pannelli con l'ultima release stabile su GitHub; con `--installa` scarica, controlla che
  la firma sia quella attesa e installa con `adb install -r`, senza toccare lo schermo. Gestisce HA
  Companion e NSPanel Pro Tools (solo build `t6e-system`). Controllo fatto il 15/12/2026: tutto aggiornato.
- **Obtainium** sul pannello: compatibile (richiede Android 8.0), ma su Android 8.1 ogni aggiornamento va
  confermato sullo schermo, a meno di usare Shizuku (da verificare su questi pannelli). Non installato.
- **Google WebView** resta esclusa: la 138 è l'ultima per Android 8.1.

## Software installato

| Componente | Versione / note |
|---|---|
| Home Assistant Companion | Versione **full**: all'avvio mostra un avviso su Google Play (il pannello non ha i servizi Google). Esiste anche la versione **minimal**, che non ha questo avviso: è disponibile ma **non è installata**. |
| NSPanel Pro Tools | **2.3.3**, build firmata. **Non aggiornare**: è la versione che funziona su questo pannello. |

## Gesti sullo schermo

- **Swipe da sinistra a schermo spento**: apre NSPanel Pro Tools.
- **Swipe dal basso**: mostra la barra di navigazione di Android, solo se in NSPanel Pro Tools è attiva l'opzione
  *Show NavigationBar on swipe up*.

## Uscire verso il launcher di Android

Da NSPanel Pro Tools: **Switch to launcher**.

## MQTT

- Broker: Mosquitto su Home Assistant, `192.168.69.98:1883`.
- Utente: `iot-user`. La password **non** è scritta qui.
- Via discovery il pannello pubblica in Home Assistant due pulsanti:
  - **Launch app**: apre l'app configurata (Companion);
  - **Launcher**: torna al launcher di Android.

## Relè e uscite IO

- Gli **switch 1 e 2** che il pannello espone **non sono collegati** ai morsetti IO1 e IO2: accenderli non cambia
  nulla sulle uscite.
- I morsetti corrispondono ai GPIO di Linux:
  - **IO1 = gpio114**
  - **IO2 = gpio115**
- Le uscite danno circa **3 V** e sono **deboli**: vanno bene come segnale logico, non per pilotare direttamente un
  carico (serve un relè o un transistor in mezzo).

## Da fare / idee

- Valutare se passare alla versione minimal di Companion per togliere l'avviso di Google Play (l'APK è nel kit).
- Da verificare sul touch reale: lo swipe dal basso per la barra di navigazione.
- Trovare un modo per comandare IO1/IO2 da Home Assistant (oggi gli switch esposti non li muovono).
