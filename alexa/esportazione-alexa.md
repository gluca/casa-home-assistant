# Esportazione verso Alexa

Generato l'11 dicembre 2026 da Home Assistant 2026.12.1 e da `alexa.yaml` (integrazione `alexa: smart_home`, senza Nabu Casa).
Le credenziali presenti in `alexa.yaml` (client_id e client_secret) non sono riportate qui.

## 1. Entità esposte da Home Assistant ad Alexa

Sono 33 voci in `filter.include_entities`. Nome Alexa è il nome impostato in `entity_config`, altrimenti Alexa usa il nome dell'entità.

| Nome in Alexa | Entità | Dominio | Stanza | Integrazione | Stato | Note |
|---|---|---|---|---|---|---|
| Temperatura Minima Interna | `sensor.temperatura_minima_interna` | sensor | – | min_max | 19.54 |  |
| Finestra del Bagno | `cover.finestra_bagno_cover` | cover | Bagno Mansarda | zha | closed |  |
| Finestra di Gioele | `cover.finestra_gioele_cover` | cover | Camera di Gioele | zha | closed |  |
| Serranda di Gioele | `cover.serranda_gioele` | cover | – | tuya | unknown | Tuya, stato sconosciuto. |
| Serranda della camera da letto | `cover.finestra_camera_da_letto_cover` | cover | Camera da letto | zha | closed |  |
| Cancelletto | `switch.relay1` | switch | – | – | **non esiste** | Non esiste più. Il cancelletto ora è `switch.esphome_web_5f939c_pulsante_1` (ESPHome). |
| Cancello Garage | `switch.apricancelli_switch_2` | switch | Garage | tuya | off |  |
| Kegerator | `switch.interruttore_kegerator` | switch | Giardino Retro | zha | unavailable | Zigbee non disponibile. Il kegerator è anche `switch.keerator_main` (Meross), non esposto. |
| Luce Cameretta | `light.luce_cameretta_light` | light | Cameretta | zha | off |  |
| Switch Virtuale Luce Cameretta | `switch.echo_dot_cameretta_ultrasound_motion` | switch | – | template | off | Switch virtuale (template) per routine Alexa. |
| Luce Bagno | `light.interruttore_bagno_light_1` | light | – | zha | off |  |
| Aspiratore Bagno | `light.interruttore_bagno_light_2` | light | – | zha | off | È l'aspiratore, Alexa lo vede come interruttore. |
| Luce Portone | `light.interruttore_portone_luce1` | light | Giardino fronte | zha | on |  |
| Scale | `light.gruppo_scale` | light | – | group | off |  |
| Plafoniera Sottoscala | `light.sottoscala_light` | light | Sottoscala | zha | off |  |
| Luce Bagno Mansarda | `light.plafoniera_light` | light | Bagno Mansarda | zha | off |  |
| Plafoniera Camera di Gioele | `light.plafoniera_mansarda` | light | Camera di Gioele | group | off |  |
| Plafoniera Camera | `light.plafoniera_camera_light` | light | Camera da letto | zha | on |  |
| led Camera da letto | `light.led_light` | light | Camera da letto | zha | on |  |
| – | `input_boolean.cabina_armadio` | input_boolean | – | – | **non esiste** | Non esiste più. La cabina armadio è già esposta come `light.cabina_armadio_outlet`. |
| Studio | `light.studio_2` | light | studio | group | on |  |
| Cabina Armadio | `light.cabina_armadio_outlet` | light | Camera da letto | switch_as_x | on |  |
| Cucina | `light.cucina` | light | Cucina | group | off |  |
| Cucina Lato Piano Cottura | `light.cucina_lato_piano_cottura` | light | Cucina | zha | off |  |
| Patio fronte | `light.patio_fronte` | light | Giardino fronte | zha | on |  |
| – | `light.plafoniere_retro_2` | light | – | – | **non esiste** | Non esiste più. |
| Patio Retro | `light.patio_retro` | light | Giardino Retro | zha | off |  |
| Luci Retro | `light.luci_retro` | light | Giardino Retro | zha | off |  |
| Pergola | `light.dimmer_pergola` | light | Giardino Retro | zha | off |  |
| Tavolo Giardino | `light.tavolo_giardino` | light | Giardino Retro | switch_as_x | off |  |
| Giardino Laterale | `light.giardino_laterale` | light | Giardino laterale | zha | off |  |
| Camminamento Giardino | `light.camminamento` | light | Giardino laterale | switch_as_x | off |  |
| Consumo Lavatrice | `sensor.meter_lavatrice_potenza` | sensor | Giardino Retro | zha | 0.0 |  |

Da sistemare nel file:

- 3 voci puntano a entità che non esistono più: `switch.relay1`, `input_boolean.cabina_armadio`, `light.plafoniere_retro_2`.
- `sensor.temperatura_media_interna` ha un nome in `entity_config` ma non è in `include_entities`, quindi Alexa non lo vede.
- Nessuna scena, script o automazione è esposta.

## 2. Scene, script e pulsanti che Alexa potrebbe usare

Nessuno di questi è esposto oggi. Alexa può attivare scene e script di HA come "scene", e i pulsanti come interruttori.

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

## 3. Dispositivi che Alexa vede probabilmente tramite skill

Questi dispositivi sono in HA tramite integrazioni cloud che hanno anche una skill Alexa. Se la skill è attiva, Alexa li vede due volte (skill + HA) oppure solo dalla skill.
L'elenco reale dei dispositivi in Alexa non è stato letto (serve l'app Alexa): va confermato.

Copertura: **esposto** = già esposto da HA, **stesso dispositivo** = un'altra entità dello stesso dispositivo è esposta, **solo skill** = in HA ma non esposto ad Alexa.

| Skill probabile | Dispositivo | Entità HA | Stanza | Stato | Copertura HA |
|---|---|---|---|---|---|
| Smart Life / Tuya | Termostato | `climate.termostato` | Soggiorno | off | solo skill |
| Smart Life / Tuya | serranda camera da letto | `cover.serranda_camera_da_letto` | Camera da letto | unknown | solo skill |
| Smart Life / Tuya | serranda Garage | `cover.serranda_garage_curtain` | Garage | unknown | solo skill |
| Smart Life / Tuya | serranda gioele | `cover.serranda_gioele` | – | unknown | esposto |
| Smart Life / Tuya | Telecomando Autopilota | `switch.2lu_kai_guan_switch_1` | – | unavailable | solo skill |
| Smart Life / Tuya | Telecomando Autopilota | `switch.2lu_kai_guan_switch_2` | – | unavailable | solo skill |
| Smart Life / Tuya | Apricancelli | `switch.apricancelli_switch_1` | Garage | off | stesso dispositivo |
| Smart Life / Tuya | Apricancelli | `switch.apricancelli_switch_2` | Garage | off | esposto |
| Smart Life / Tuya | Channel 3 | `switch.luci_piano_terra_cucina` | – | off | solo skill |
| Smart Life / Tuya | luci piano terra | `switch.luci_piano_terra_interruttore` | Soggiorno | off | solo skill |
| Smart Life / Tuya | Channel 2 | `switch.luci_piano_terra_interruttore_2` | – | off | solo skill |
| Smart Life / Tuya | rack capanno | `switch.rack_capanno_presa_1` | Capanno | on | solo skill |
| Smart Life / Tuya | rack sottoscala | `switch.rack_server_e_nas_socket_1` | Sottoscala | unavailable | solo skill |
| Smart Life / Tuya | Channel 1 | `switch.salotto` | – | off | solo skill |
| Smart Life / Tuya | comandiDissalatore | `switch.wifi_switch_2ch_interruttore` | – | off | solo skill |
| Smart Life / Tuya | Channel 1 | `switch.wifi_switch_2ch_switch_1` | – | off | solo skill |
| Smart Life / Tuya | Channel 2 | `switch.wifi_switch_2ch_switch_2` | – | off | solo skill |
| Meross | Valvola Camera da letto | `climate.valvola_camera_da_letto` | Camera da letto | off | solo skill |
| Meross | Valvola Cucina | `climate.valvola_cucina` | Cucina | off | solo skill |
| Meross | Valvola Mansarda | `climate.valvola_mansarda` | Camera di Gioele | off | solo skill |
| Meross | Valvola Soggiorno | `climate.valvola_soggiorno` | Soggiorno | off | solo skill |
| Meross | Albero di natale | `switch.albero_di_natale_outlet` | Soggiorno | on | solo skill |
| Meross | Antizanzare | `switch.antizanzare_outlet` | Camera da letto | off | solo skill |
| Meross | Cabina Armadio | `switch.cabina_armadio_outlet` | Camera da letto | on | stesso dispositivo |
| Meross | Kegerator | `switch.keerator_main` | Giardino Retro | off | solo skill |
| Meross | Lampada pixar | `switch.lampada_pixar_outlet` | Garage | off | solo skill |
| Meross | led garage | `switch.smart_switch_2203014780849990870948e1e98ad3c0_outlet` | Garage | off | solo skill |
| Meross | Luci di natale | `switch.smart_switch_24121018211774513701c4e7ae118364_outlet` | Giardino fronte | on | solo skill |
| Xiaomi Home / Roborock | Roborock Qrevo | `vacuum.roborock_de_692409418_a75` | Soggiorno | unavailable | solo skill |
| TCL Home | Condizionatore salotto | `climate.condizionatore_salotto_de_ddhfaaae_climate` | Soggiorno | off | solo skill |
| Nuki | Porta di Casa | `lock.porta_di_casa` | Soggiorno | locked | solo skill |
| eWeLink | Interruttore Differenziale Generale | `switch.sonoff_10016fd9ec` | Sottoscala | on | solo skill |

## 4. Attenzione prima di rimuovere dispositivi dalle skill

- Le routine Alexa che usano un dispositivo della skill smettono di funzionare quando quel dispositivo sparisce. Esempio: `script.apri_pedonale` chiede ad Alexa la routine "accendi pedonale citofono", che probabilmente usa un dispositivo di una skill.
- Le scene Tuya (apri/chiudi/ferma garage, ferma serrande) arrivano in Alexa dalla skill Smart Life: disattivando la skill spariscono anche loro.
- Disattivare una skill toglie tutti i suoi dispositivi. Rimuoverli uno a uno dall'app Alexa è possibile, ma ricompaiono alla prossima ricerca dispositivi se la skill resta attiva.
