# Esportazione verso Alexa

Generato l'11 dicembre 2026 da Home Assistant 2026.12.1. Elenco basato sul nuovo `alexa.yaml` proposto (in questa cartella), che sostituisce i dispositivi delle skill Tuya, Meross, Sonoff, Xiaomi, TCL e Nuki.
Le credenziali presenti in `alexa.yaml` (client_id e client_secret) non sono riportate qui.

## 1. Entità esposte da Home Assistant ad Alexa

Sono 55 entità in `filter.include_entities`. Nome Alexa è il nome impostato in `entity_config`, altrimenti Alexa usa il nome dell'entità.

| Nome in Alexa | Entità | Dominio | Stanza | Integrazione | Stato | Note |
|---|---|---|---|---|---|---|
| Luce Salotto | `light.luci_piano_terra_interruttore_salotto` | light | – | switch_as_x | off |  |
| Luce Camino | `light.luci_piano_terra_camino` | light | – | switch_as_x | off |  |
| Cucina | `light.cucina` | light | Cucina | group | off |  |
| Cucina Lato Piano Cottura | `light.cucina_lato_piano_cottura` | light | Cucina | zha | off |  |
| Cucina Lato Tavolo | `light.cucina_lato_tavolo` | light | – | switch_as_x | off |  |
| Albero di Natale | `light.albero_di_natale_outlet` | light | Soggiorno | switch_as_x | on |  |
| Termostato | `climate.termostato` | climate | Soggiorno | tuya | off |  |
| Condizionatore Salotto | `climate.condizionatore_salotto_de_ddhfaaae_climate` | climate | Soggiorno | tcl_home_unofficial | off |  |
| Valvola Soggiorno | `climate.valvola_soggiorno` | climate | Soggiorno | meross_lan | off |  |
| Valvola Cucina | `climate.valvola_cucina` | climate | Cucina | meross_lan | off |  |
| Robot Aspirapolvere | `vacuum.roborock_de_692409418_a75` | vacuum | Soggiorno | xiaomi_home | unavailable |  |
| Porta di Casa | `lock.porta_di_casa` | lock | Soggiorno | nuki | locked |  |
| Luce Bagno | `light.interruttore_bagno_light_1` | light | – | zha | off |  |
| Aspiratore Bagno | `light.interruttore_bagno_light_2` | light | – | zha | off | È l'aspiratore, Alexa lo vede come interruttore. |
| Scale | `light.gruppo_scale` | light | – | group | off |  |
| Sottoscala | `light.sottoscala_light` | light | Sottoscala | zha | off |  |
| Interruttore Generale | `switch.sonoff_10016fd9ec` | switch | Sottoscala | sonoff | on |  |
| Plafoniera Camera | `light.plafoniera_camera_light` | light | Camera da letto | zha | on |  |
| Led Camera da letto | `light.led_light` | light | Camera da letto | zha | on |  |
| Cabina Armadio | `light.cabina_armadio_outlet` | light | Camera da letto | switch_as_x | on |  |
| Finestra della camera da letto | `cover.finestra_camera_da_letto_cover` | cover | Camera da letto | zha | closed |  |
| Serranda della camera da letto | `cover.serranda_camera_da_letto` | cover | Camera da letto | tuya | unknown |  |
| Antizanzare | `switch.antizanzare_outlet` | switch | Camera da letto | meross_lan | off |  |
| Valvola Camera da letto | `climate.valvola_camera_da_letto` | climate | Camera da letto | meross_lan | off |  |
| Luce Cameretta | `light.luce_cameretta_light` | light | Cameretta | zha | off |  |
| Switch Virtuale Luce Cameretta | `switch.echo_dot_cameretta_ultrasound_motion` | switch | – | template | off | Switch virtuale (template) per routine Alexa. |
| Studio | `light.studio_2` | light | studio | group | on |  |
| Plafoniera Camera di Gioele | `light.plafoniera_mansarda` | light | Camera di Gioele | group | off |  |
| Finestra di Gioele | `cover.finestra_gioele_cover` | cover | Camera di Gioele | zha | closed |  |
| Serranda di Gioele | `cover.serranda_gioele` | cover | – | tuya | unknown | Tuya, stato sconosciuto. |
| Valvola Mansarda | `climate.valvola_mansarda` | climate | Camera di Gioele | meross_lan | off |  |
| Luce Bagno Mansarda | `light.plafoniera_light` | light | Bagno Mansarda | zha | off |  |
| Finestra del Bagno | `cover.finestra_bagno_cover` | cover | Bagno Mansarda | zha | closed |  |
| Cancelletto | `switch.esphome_web_5f939c_pulsante_1` | switch | Giardino fronte | esphome | off |  |
| Cancello Garage | `switch.apricancelli_switch_2` | switch | Garage | tuya | off |  |
| Cancello Carraio | `switch.apricancelli_switch_1` | switch | Garage | tuya | off |  |
| Serranda del Garage | `cover.serranda_garage_curtain` | cover | Garage | tuya | unknown |  |
| Lampada Pixar | `light.lampada_pixar_outlet` | light | Garage | switch_as_x | off |  |
| Led Garage | `light.smart_switch_2203014780849990870948e1e98ad3c0_outlet` | light | Garage | switch_as_x | off |  |
| Apri il Garage | `scene.apri_il_garage` | scene | – | tuya | 2026-12-07T05:28:01.543447+00:00 |  |
| Chiudi il Garage | `scene.chiudi_il_garage` | scene | – | tuya | 2026-12-07T12:09:14.872535+00:00 |  |
| Ferma il Garage | `scene.ferma_il_garage` | scene | – | tuya | 2023-06-30T16:46:53.010735+00:00 |  |
| Luce Portone | `light.interruttore_portone_luce1` | light | Giardino fronte | zha | on |  |
| Patio Fronte | `light.patio_fronte` | light | Giardino fronte | zha | on |  |
| Luci di Natale | `light.luci_di_natale_outlet` | light | Giardino fronte | switch_as_x | on |  |
| Patio Retro | `light.patio_retro` | light | Giardino Retro | zha | off |  |
| Luci Retro | `light.luci_retro` | light | Giardino Retro | zha | off |  |
| Pergola | `light.dimmer_pergola` | light | Giardino Retro | zha | off |  |
| Tavolo Giardino | `light.tavolo_giardino` | light | Giardino Retro | switch_as_x | off |  |
| Giardino Laterale | `light.giardino_laterale` | light | Giardino laterale | zha | off |  |
| Camminamento Giardino | `light.camminamento` | light | Giardino laterale | switch_as_x | off |  |
| Kegerator | `switch.keerator_main` | switch | Giardino Retro | meross_lan | off |  |
| Dissalatore 1 | `switch.wifi_switch_2ch_switch_1` | switch | – | tuya | off |  |
| Dissalatore 2 | `switch.wifi_switch_2ch_switch_2` | switch | – | tuya | off |  |
| Temperatura Minima Interna | `sensor.temperatura_minima_interna` | sensor | – | min_max | 19.54 |  |

Modifiche rispetto al file precedente:

- Tolte le voci di entità che non esistono più: `switch.relay1` (sostituito da `switch.esphome_web_5f939c_pulsante_1`, sempre "Cancelletto"), `input_boolean.cabina_armadio`, `light.plafoniere_retro_2`, e il nome di `sensor.temperatura_media_interna`.
- Kegerator: esposto quello Meross (`switch.keerator_main`) al posto di quello Zigbee, non disponibile.
- La finestra Zigbee della camera da letto ora si chiama "Finestra della camera da letto": il nome "Serranda della camera da letto" va alla serranda Tuya.
- Aggiunti i dispositivi che prima Alexa vedeva solo dalle skill, e le scene Tuya del garage.
- Esclusi per scelta di Gianluca: presa rack sottoscala, presa rack capanno, consumo lavatrice.
- Non esposti: Telecomando Autopilota (non disponibile in HA), scene Tuya di servizio (ferma serranda, spegni dopo 1 secondo).
- Restano in Alexa con la loro skill: Comelit (nessuna integrazione HA) e i dispositivi di Silvana.

## 2. Scene, script e pulsanti che Alexa potrebbe usare

Le tre scene Tuya del garage sono ora esposte; script e pulsanti no. Alexa può attivare scene e script di HA come "scene", e i pulsanti come interruttori.

| Entità | Nome | Integrazione | Nota |
|---|---|---|---|
| `input_boolean.manutenzione_impianto_elettrico` | Manutenzione impianto elettrico | input_boolean |  |
| `input_boolean.stato_luce_camera_da_letto` | Stato Luce Camera da Letto  | input_boolean |  |
| `input_boolean.stato_luce_mansarda` | Stato Luce Mansarda | input_boolean |  |
| `input_boolean.stato_luce_scale` | Stato luce Scale | input_boolean |  |
| `input_button.aggiorna_dns` | Aggiorna DNS | input_button |  |
| `input_button.apri_porta` | Apri porta | input_button |  |
| `input_button.arrivo_garage` | Arrivo Garage | input_button |  |
| `input_button.carraio` | Carraio | input_button |  |
| `input_button.esco_dal_garage` | Esco dal Garage | input_button |  |
| `input_button.pedonale` | Pedonale | input_button |  |
| `scene.15s_ferma_serranda_cl` | 15s ferma serranda cl | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.15s_ferma_serranda_gio` | 15s ferma serranda gio | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.5s_ferma_serranda_cl` | 5s ferma serranda cl | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.apri_il_garage` | Apri il Garage | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.blocca_serranda_camera_da_letto` | blocca serranda camera da letto | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.blocca_serranda_mansarda` | blocca serranda mansarda | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.chiudi_il_garage` | Chiudi il Garage | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.ferma_il_garage` | Ferma il Garage | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.spegni_carraio_dopo_1sec` | spegni carraio dopo 1sec | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `scene.spegni_garage_dopo_1sec` | spegni garage dopo 1sec | tuya | Scena Tuya: in Alexa arriva già dalla skill Smart Life/Tuya |
| `script.allarme_assenza_rete_elettrica` | Allarme assenza rete elettrica | script |  |
| `script.apri_pedonale` | Cancelli – Apri pedonale | script |  |
| `script.azioni_notte` | Notte – Spegne il termostato | script |  |
| `script.entro_in_garage` | Garage – Entro in garage | script |  |
| `script.esco_dal_garage` | Garage – Esco dal garage | script |  |

Automazioni in HA: 29. Alexa non le avvia direttamente: si usano script o scene.

## 3. Dispositivi delle skill e copertura da HA

Questi dispositivi sono in HA tramite integrazioni cloud che hanno anche una skill Alexa. Se la skill è attiva, Alexa li vede due volte (skill + HA) oppure solo dalla skill.
L'elenco reale dei dispositivi in Alexa non è stato letto (serve l'app Alexa): va confermato.

Copertura: **esposto** = già esposto da HA, **stesso dispositivo** = un'altra entità dello stesso dispositivo è esposta, **solo skill** = in HA ma non esposto ad Alexa (resta solo nella skill).

| Skill probabile | Dispositivo | Entità HA | Stanza | Stato | Copertura HA |
|---|---|---|---|---|---|
| Smart Life / Tuya | Termostato | `climate.termostato` | Soggiorno | off | esposto |
| Smart Life / Tuya | serranda camera da letto | `cover.serranda_camera_da_letto` | Camera da letto | unknown | esposto |
| Smart Life / Tuya | serranda Garage | `cover.serranda_garage_curtain` | Garage | unknown | esposto |
| Smart Life / Tuya | serranda gioele | `cover.serranda_gioele` | – | unknown | esposto |
| Smart Life / Tuya | Telecomando Autopilota | `switch.2lu_kai_guan_switch_1` | – | unavailable | solo skill |
| Smart Life / Tuya | Telecomando Autopilota | `switch.2lu_kai_guan_switch_2` | – | unavailable | solo skill |
| Smart Life / Tuya | Apricancelli | `switch.apricancelli_switch_1` | Garage | off | esposto |
| Smart Life / Tuya | Apricancelli | `switch.apricancelli_switch_2` | Garage | off | esposto |
| Smart Life / Tuya | Channel 3 | `switch.luci_piano_terra_cucina` | – | off | stesso dispositivo |
| Smart Life / Tuya | luci piano terra | `switch.luci_piano_terra_interruttore` | Soggiorno | off | solo skill |
| Smart Life / Tuya | Channel 2 | `switch.luci_piano_terra_interruttore_2` | – | off | stesso dispositivo |
| Smart Life / Tuya | rack capanno | `switch.rack_capanno_presa_1` | Capanno | on | escluso (scelta) |
| Smart Life / Tuya | rack sottoscala | `switch.rack_server_e_nas_socket_1` | Sottoscala | unavailable | escluso (scelta) |
| Smart Life / Tuya | Channel 1 | `switch.salotto` | – | off | stesso dispositivo |
| Smart Life / Tuya | comandiDissalatore | `switch.wifi_switch_2ch_interruttore` | – | off | solo skill |
| Smart Life / Tuya | Channel 1 | `switch.wifi_switch_2ch_switch_1` | – | off | esposto |
| Smart Life / Tuya | Channel 2 | `switch.wifi_switch_2ch_switch_2` | – | off | esposto |
| Meross | Valvola Camera da letto | `climate.valvola_camera_da_letto` | Camera da letto | off | esposto |
| Meross | Valvola Cucina | `climate.valvola_cucina` | Cucina | off | esposto |
| Meross | Valvola Mansarda | `climate.valvola_mansarda` | Camera di Gioele | off | esposto |
| Meross | Valvola Soggiorno | `climate.valvola_soggiorno` | Soggiorno | off | esposto |
| Meross | Albero di natale | `switch.albero_di_natale_outlet` | Soggiorno | on | stesso dispositivo |
| Meross | Antizanzare | `switch.antizanzare_outlet` | Camera da letto | off | esposto |
| Meross | Cabina Armadio | `switch.cabina_armadio_outlet` | Camera da letto | on | stesso dispositivo |
| Meross | Kegerator | `switch.keerator_main` | Giardino Retro | off | esposto |
| Meross | Lampada pixar | `switch.lampada_pixar_outlet` | Garage | off | stesso dispositivo |
| Meross | led garage | `switch.smart_switch_2203014780849990870948e1e98ad3c0_outlet` | Garage | off | stesso dispositivo |
| Meross | Luci di natale | `switch.smart_switch_24121018211774513701c4e7ae118364_outlet` | Giardino fronte | on | stesso dispositivo |
| Xiaomi Home / Roborock | Roborock Qrevo | `vacuum.roborock_de_692409418_a75` | Soggiorno | unavailable | esposto |
| TCL Home | Condizionatore salotto | `climate.condizionatore_salotto_de_ddhfaaae_climate` | Soggiorno | off | esposto |
| Nuki | Porta di Casa | `lock.porta_di_casa` | Soggiorno | locked | esposto |
| eWeLink / Sonoff | Interruttore Differenziale Generale | `switch.sonoff_10016fd9ec` | Sottoscala | on | esposto |
| Nuki | Porta di Casa | `lock.porta_di_casa` | Soggiorno | locked | esposto |
| eWeLink / Sonoff | Interruttore Differenziale Generale | `switch.sonoff_10016fd9ec` | Sottoscala | on | esposto |

## 4. Passi per passare ad Alexa solo da Home Assistant

1. In HA sostituire filtro e nomi di `/config/alexa.yaml` con quelli di [alexa.yaml](alexa.yaml), lasciando le righe di client_id e client_secret (oppure spostarle in `secrets.yaml` come `alexa_client_id` e `alexa_client_secret`).
2. Controllare la configurazione e riavviare HA.
3. In Alexa: "Rileva dispositivi". I dispositivi di HA compaiono con i nomi della tabella 1.
4. Nell'app Alexa disattivare le skill Smart Life/Tuya, Meross, eWeLink (Sonoff), e quelle di Xiaomi/Roborock, TCL e Nuki se presenti. Lasciare Comelit.
5. Aggiornare le routine Alexa che usavano i dispositivi delle skill (per esempio "accendi pedonale citofono", usata da `script.apri_pedonale`).

Attenzione: disattivando una skill spariscono anche i suoi dispositivi che HA non conosce (per esempio altri dispositivi eWeLink non integrati in HA).
