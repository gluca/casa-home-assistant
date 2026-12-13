# Override manuale di caldaia e pompa di calore (APPLICATO 12 dic 2026, durata 3 ore)

## Il problema
Le due automazioni del riscaldamento girano ogni 15 minuti e a ogni cambio di temperatura.
Se accendi a mano il termostato o la pompa di calore, al giro successivo l'automazione
vede che "non serve" e spegne tutto. Esempio di stasera: pompa accesa a mano alle 21:58,
spenta dall'automazione alle 22:00.

## Come funziona l'override
- **Si attiva da solo** quando accendi a mano la caldaia (`climate.termostato`) o la pompa di calore,
  da app, plancia, telecomando o dal termostato stesso. Home Assistant distingue l'accensione
  manuale da quella fatta dalle automazioni (ogni comando porta con sé "chi" l'ha dato).
- **Blocca solo quel dispositivo**: override caldaia ferma solo l'automazione caldaia, override pompa
  solo quella della pompa.
- **Finisce da solo** dopo la durata impostata (default 3 ore), oppure subito se spegni tu il
  dispositivo, oppure se lo annulli dalla plancia. Dopo, le automazioni riprendono normalmente
  (e se non serve più scaldare, spengono).
- Ricevi una notifica su S25 e Pixel quando l'override parte e quando finisce.
- Un "riaccendersi dopo mancanza corrente" (stato non disponibile → spento) **non** conta come manuale.

## Cosa aggiungo in Home Assistant
| Helper | Tipo | A cosa serve |
|---|---|---|
| `timer.override_caldaia` | timer, ripristinato dopo un riavvio | Override caldaia attivo mentre il timer corre |
| `timer.override_pompa_di_calore` | timer, ripristinato dopo un riavvio | Override pompa attivo mentre il timer corre |
| `input_number.riscaldamento_durata_override` | numero 0,5–12 ore, passo 0,5, default 3 | Quanto dura l'override |

Uso un timer invece di un interruttore perché mostra il tempo rimanente e sopravvive ai riavvii.

## Nuova automazione: `Clima – Override manuale riscaldamento`
```yaml
id: riscaldamento_override_manuale
alias: Clima – Override manuale riscaldamento
description: >-
  Se caldaia o pompa di calore vengono accese a mano (non da un'automazione) parte un
  timer di override che blocca la relativa automazione di riscaldamento. L'override
  finisce allo scadere del timer, se il dispositivo viene spento o se lo annulli.
triggers:
  # Accensione: da spento a qualunque modalità accesa
  - trigger: state
    entity_id: climate.termostato
    from: "off"
    not_to: ["off", "unavailable", "unknown"]
    id: caldaia_accesa
  - trigger: state
    entity_id: climate.condizionatore_salotto_de_ddhfaaae_climate
    from: "off"
    not_to: ["off", "unavailable", "unknown"]
    id: pompa_accesa
  # Spegnimento (ignoro il ritorno da "non disponibile")
  - trigger: state
    entity_id: climate.termostato
    to: "off"
    not_from: ["unavailable", "unknown"]
    id: caldaia_spenta
  - trigger: state
    entity_id: climate.condizionatore_salotto_de_ddhfaaae_climate
    to: "off"
    not_from: ["unavailable", "unknown"]
    id: pompa_spenta
  # Fine naturale dell'override
  - trigger: event
    event_type: timer.finished
    event_data: { entity_id: timer.override_caldaia }
    id: caldaia_scaduto
  - trigger: event
    event_type: timer.finished
    event_data: { entity_id: timer.override_pompa_di_calore }
    id: pompa_scaduto
variables:
  # "caldaia" o "pompa", dal nome del trigger
  chi: "{{ trigger.id.split('_')[0] }}"
  timer_override: "{{ 'timer.override_caldaia' if chi == 'caldaia' else 'timer.override_pompa_di_calore' }}"
  nome: "{{ 'Caldaia' if chi == 'caldaia' else 'Pompa di calore soggiorno' }}"
  ore: "{{ states('input_number.riscaldamento_durata_override') | float(3) }}"
  # Manuale = il comando non viene da un'automazione o da uno script
  manuale: "{{ trigger.platform == 'state' and trigger.to_state.context.parent_id is none }}"
actions:
  - choose:
      - alias: Accesa a mano → parte l'override
        conditions:
          - "{{ trigger.id.endswith('_accesa') and manuale }}"
        sequence:
          - action: timer.start
            target: { entity_id: "{{ timer_override }}" }
            data:
              duration: "{{ (ore * 3600) | int }}"
          - action: notify.mobile_app_s25_di_gluca
            data: &msg_start
              message: >-
                {{ nome }} accesa a mano: automazione sospesa per {{ ore }} ore
                (finisce prima se la spegni o annulli l'override dalla plancia)
          - action: notify.mobile_app_pixel_9_pro_xl_di_gluca
            data: *msg_start
      - alias: Spenta durante l'override → l'automazione riprende subito
        conditions:
          - "{{ trigger.id.endswith('_spenta') }}"
          - "{{ states(timer_override) in ['active', 'paused'] }}"
        sequence:
          - action: timer.cancel
            target: { entity_id: "{{ timer_override }}" }
          - action: notify.mobile_app_s25_di_gluca
            data: &msg_spenta
              message: "{{ nome }} spenta: override finito, torna il controllo automatico"
          - action: notify.mobile_app_pixel_9_pro_xl_di_gluca
            data: *msg_spenta
      - alias: Override scaduto
        conditions:
          - "{{ trigger.id.endswith('_scaduto') }}"
        sequence:
          - action: notify.mobile_app_s25_di_gluca
            data: &msg_fine
              message: "{{ nome }}: override scaduto, torna il controllo automatico"
          - action: notify.mobile_app_pixel_9_pro_xl_di_gluca
            data: *msg_fine
mode: queued
max: 5
```
(Le `&ancore` servono solo a non ripetere i testi qui; in Home Assistant i messaggi saranno scritti per esteso.)

## Modifiche alle due automazioni esistenti
In entrambe (`Clima – Riscaldamento automatico` e `Clima – Riscaldamento soggiorno con pompa di calore`):

```yaml
triggers:
  # ... trigger esistenti invariati, più:
  - trigger: state
    entity_id: timer.override_caldaia        # timer.override_pompa_di_calore per la pompa
    to: idle                                  # appena l'override finisce, rivaluta subito
conditions:
  # Override manuale attivo: non tocco il dispositivo
  - "{{ states('timer.override_caldaia') not in ['active', 'paused'] }}"
```
Nient'altro cambia: soglie, notifiche e orari restano come ora.

## Plancia (Overview → Meteo → Riscaldamento)
Sotto i cursori aggiungo:
- due righe **Override caldaia** e **Override pompa di calore** che mostrano "Inattivo" o il tempo
  rimanente; toccandole si apre la scheda con **Annulla** (riprende l'automatico) e **Avvia**
  (override senza accendere nulla);
- la casella **Durata override (ore)**.

## Come usarlo
1. Vuoi caldo adesso? Accendi caldaia o pompa come fai sempre. Arriva la notifica "automazione sospesa per 3 ore".
2. Hai finito? Spegni il dispositivo: l'automatico riprende subito. Oppure lascia stare: dopo 3 ore riprende da solo.
3. Hai cambiato idea? Plancia → Meteo → tocca "Override …" → Annulla.
