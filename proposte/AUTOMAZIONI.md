# Passo 2 – Proposte per le automazioni

**Stato al 7 dicembre 2026:** applicate le proposte 1, 5-14 e 17. Sospese 2 e 4 (sensore serranda garage offline, se ne occupa un altro thread).
In attesa: 3 (soglie riscaldamento), 15 (destinatario notifiche), 16 (automazioni spente).
Le versioni applicate sono ora nelle cartelle [`automazioni/`](../automazioni/) e [`script/`](../script/).
Le automazioni mantengono lo stesso ID, quindi plance e cronologia restano collegate.

## A. Errori da correggere

| # | Automazione | Problema trovato | Proposta |
|---|---|---|---|
| 1 | **Commmuta luci giardino retro da interruttore** | Accende le luci retro e **subito dopo le spegne** (le due azioni sono in fila, manca il "altrimenti"). | Correggere e assorbire anche "Luci retro OFF da interruttore" in un'unica automazione → [`luci_retro_interruttore.yaml`](../automazioni/luci_retro_interruttore.yaml) |
| 2 | **Gestisci Luci garage** | Non funziona: usa un sensore della serranda che non esiste più. Il nuovo sensore `sensore serranda garage` risulta **non disponibile**. | Prima capire se il sensore della serranda va ricollegato (è anche usato da "Serranda Garage con nfc"), poi la riscrivo. |
| 3 | **Riscaldamento automatico** (spenta) | Il trigger "sotto 17°" contiene un campo spurio (`value_template: o`); il trigger "tutti fuori" aspetta `away` minuscolo ma il sensore vale `Away`, quindi non scatta mai. La descrizione dice 16,5°/18,5° ma i valori sono 17°/19,9°/20°. | Dimmi le soglie che vuoi e la riscrivo pulita (accensione/spegnimento/notte/nessuno in casa). |
| 4 | **Serranda Garage con nfc** | Decide se aprire o chiudere in base al sensore serranda, che è **non disponibile**: oggi apre sempre. | Collegata al punto 2. |

## B. Stesso comportamento, ma leggibili (via gli ID incomprensibili)

| # | Automazione | Nuovo nome | File |
|---|---|---|---|
| 5 | Luce Scale Automatica | Scale – Luce automatica con il movimento | [`luci_scale_presenza.yaml`](../automazioni/luci_scale_presenza.yaml) (da 70 righe di blueprint a 30) |
| 6 | Gestione umidità bagno mansarda | Bagno mansarda – Apre la finestra se c'è troppa umidità | [`bagno_mansarda_umidita.yaml`](../automazioni/bagno_mansarda_umidita.yaml) |
| 7 | Luce salotto da ingresso | Salotto – Il tasto all'ingresso commuta la luce del salotto | [`luci_salotto_da_ingresso.yaml`](../automazioni/luci_salotto_da_ingresso.yaml) |
| 8 | Forza meter on | Lavanderia – Tiene sempre acceso il misuratore della lavatrice | [`lavatrice_meter_sempre_acceso.yaml`](../automazioni/lavatrice_meter_sempre_acceso.yaml) |
| 9 | Dimmer pergola | Pergola – Manopola regola la luce (toglie sintassi vecchia che verrà rimossa) | [`dimmer_pergola.yaml`](../automazioni/dimmer_pergola.yaml) |
| 10 | nessuno in casa | Presenza – Quando esce l'ultimo | [`presenza_nessuno_in_casa.yaml`](../automazioni/presenza_nessuno_in_casa.yaml) |
| 11 | Le restanti con ID dispositivo (antizanzare, script garage, pedonale, azioni notte, NFC porta, assenza rete, pulsanti ZHA scale/pergole) | Stesso schema: entità al posto degli ID + nome "Zona – Cosa fa" | Le preparo se approvi il metodo |

## C. Accorpamenti

| # | Oggi | Domani |
|---|---|---|
| 12 | "Disattiva Garage" + "Disattiva Carraio" (due copie identiche) | Una sola: "Cancelli – Impulso apricancelli" → [`garage_impulso_cancelli.yaml`](../automazioni/garage_impulso_cancelli.yaml) |
| 13 | "Trigger timer aspiratore" + "Spegni aspiratore" | Una sola: "Bagno – Aspiratore si spegne da solo dopo 2 ore" → [`bagno_aspiratore_spegnimento.yaml`](../automazioni/bagno_aspiratore_spegnimento.yaml) |
| 14 | Automazione "Entro in Garage" che chiama lo script "Entro in Garage" (idem "Esco dal Garage", "Apri pedonale") | Tenere lo script e rinominare l'automazione in "Garage – Pulsante Entro in garage", così i nomi non si confondono |

## D. Decisioni che servono a te

| # | Domanda |
|---|---|
| 15 | **Notifiche**: oggi vanno tutte al Galaxy Watch5, che risulta inattivo. Le mando al telefono (quale: S25 o Pixel 9 Pro XL?) o a entrambi? |
| 16 | **Spente da tempo**: "Assenza rete elettrica" (dal 2025), "Gestisci antizanzare" (stagionale?), "Riscaldamento automatico". Riattivare, sistemare o archiviare? |
| 17 | **Nomi**: va bene lo schema "Zona – Cosa fa" per tutte le automazioni? |

Prima di applicare qualsiasi cosa: backup completo già fatto (7 dicembre) e ogni modifica finisce in un commit di questo repository.
