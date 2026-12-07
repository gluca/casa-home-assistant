# Valutazione Home Assistant – 7 dicembre 2026

**Versione:** 2026.12.0 · **Dispositivi:** 236 · **Entità:** 3.604 (2.057 disabilitate) · **Integrazioni:** 132
**Automazioni:** 30 · **Script:** 5 · **Plance:** 8 · **Aree:** 18 su 4 piani

## ✅ Backup (sistemato il 7 dicembre 2026)

Fatto un backup completo manuale; i backup automatici giornalieri ora vanno sul disco di Home Assistant (5 copie).
Manca ancora una copia fuori dal server (NAS o cloud).

### Situazione trovata: i backup non funzionavano da 14 mesi

L'ultimo backup automatico riuscito è del **30 settembre 2025**. Ogni notte Home Assistant prova a salvarlo
sul NAS `magianas`, che però non è più disponibile come destinazione, e il tentativo fallisce
(l'avviso è stato messo in "ignora" a ottobre 2025). Oggi esistono solo 5 piccoli backup di singoli add-on.

**Proposta:** fare subito un backup completo manuale, poi rimettere a posto la destinazione
(ricollegare il NAS e/o aggiungere la copia locale o Home Assistant Cloud/Google Drive).
Prima di qualsiasi modifica del passo 2 serve un backup completo.

## Automazioni

| Problema | Automazioni coinvolte | Proposta |
|---|---|---|
| **Rotta**: usa un sensore che non esiste più | Gestisci Luci garage | Ricollegarla al sensore della serranda attuale (`cover.serranda_garage_curtain`) o eliminarla |
| Generate da un blueprint con `scene.none` e condizioni orarie vuote (00:00–00:00): funzionano ma sono illeggibili | Luce Scale Automatica, Luce Studio Off Automatica | Riscriverle in 10 righe chiare |
| **22 su 35** (automazioni + script) usano "trigger/azioni dispositivo" con ID incomprensibili | quasi tutte quelle su luci, garage, cancelli | Convertirle a trigger/azioni su entità (stesso comportamento, si legge cosa fanno) |
| Nomi doppi o poco chiari | "Entro in Garage" e "Apri pedonale" sono sia automazione sia script; `automation.nuova_automazione`; "nessuno in casa" | Rinominare in modo coerente: *Stanza – Cosa fa* |
| Doppioni logici | 2 coppie "attiva interruttore → spegni dopo 1 s" (garage/carraio); 2 automazioni per l'aspiratore | Accorpare (es. un'unica automazione con timer) |
| Notifiche verso il Galaxy Watch5, il cui tracker risulta "sconosciuto" | Qualcuno in casa, nessuno in casa | Mandarle al telefono attuale o a un gruppo di notifica |
| Spente da tempo | Assenza rete elettrica (ott 2025), Gestisci antizanzare (dic 2025), Riscaldamento automatico | Decidere: riattivare, sistemare o archiviare |
| Formato misto (`trigger:` vecchio e `triggers:` nuovo) | circa metà | Uniformare al formato attuale |

## Plance

| Plancia | Note |
|---|---|
| **Overview** (predefinita) | 4 viste: "Principale" in stile vecchio (masonry, 31 schede entità singole), Meteo, Camere, Kegerator. 5 entità dell'irrigazione non esistono più. |
| **camera da letto** | 5 viste di cui 2 chiamate "Camera Gianluca" e una senza nome: va riordinata per il pannello. |
| **Camera Gioele** | 1 vista semplice per il pannello: base buona da migliorare. |
| **Cancelli e Porte** | Una sola lista di 10 entità. |
| **Video** | Telecamere (solo admin). |
| **Silvana** | Plancia separata con 5 entità. |
| **Map**, **default auto** | Map standard; "default auto" è vuota e nascosta: da eliminare. |

**Proposta:** una plancia principale per tutti basata sulle aree (piano terra, mansarda, esterno), pensata
per il telefono; una vista tecnica per te; una plancia per ciascun pannello touch; eliminare quelle vuote o doppie.

## Dispositivi e integrazioni

- **32 integrazioni non caricate** (es. Fritz!Box, Roborock, Matter, NUT/UPS, Victron GX, Imou, Tapo 192.168.69.30,
  stampanti HP e Pantum, gateway Xiaomi vecchi, bridge HomeKit Meross, TV via DLNA). Vanno divise tra
  "da riparare" e "da rimuovere": mi serve il tuo aiuto per sapere quali dispositivi esistono ancora.
- **491 entità non disponibili**, soprattutto Alexa Media (50), Zigbee/ZHA (49), Meross (37), Xiaomi Home (32), Tuya (23).
- **69 dispositivi senza area**, tra cui i pannelli touch, molti Echo, telefoni e i canali dei relè.
- L'area "Salotto" non è assegnata a nessun piano.

## Persone e utenti

- Utenti doppi: "Gianluca" e "Gianluca Magalotti".
- "iot-user" e "ID.4" sono configurati come *persone*: meglio lasciarli solo come utenti tecnici, così non falsano "chi è in casa".
- Gianluca ha 6 telefoni/orologi associati (alcuni vecchi), Niccolò ne ha 4 tutti "sconosciuti".

## Pannelli touch

- `pannello-camera-gianluca` e `nspanelpro8812acb0608e`: pannelli Tuya/Smatek T6E (hardware Rockchip PX30, Android 8.1).
  Il nome "nspanelpro" è solo un'etichetta: non sono Sonoff NSPanel Pro.
- Entrambi senza area. Dettagli e metodo più moderno nel sottoprogetto dedicato.
