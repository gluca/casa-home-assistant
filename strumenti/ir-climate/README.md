# Modifica locale a ir_climate 0.3.1

I condizionatori a infrarossi (studio e cameretta) dimenticavano l'ultimo modo usato a ogni riavvio di Home Assistant,
e "accendi" partiva in freddo. `ultimo-modo.patch` salva il modo e lo recupera all'avvio.

**Un aggiornamento di `ir_climate` cancella la modifica**: va rimessa in
`/config/custom_components/ir_climate/climate.py`, seguita da un riavvio di Home Assistant.
