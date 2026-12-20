# Inverter capanno: reindirizzamento del dongle Eybond (192.168.69.21) all'add-on su HA (192.168.69.98)
# Applicate il 21/12/2026. Rollback in fondo.
/ip dhcp-server lease make-static [find mac-address=CE:34:5F:AC:F5:20]
/ip dhcp-server lease set [find mac-address=CE:34:5F:AC:F5:20] comment="claude-inverter-capanno logger Eybond 20261221"
/ip firewall nat add chain=dstnat src-address=192.168.69.21 protocol=tcp dst-port=18899,38899 action=dst-nat to-addresses=192.168.69.98 to-ports=18899 comment="claude-inverter-capanno dnat"
/ip firewall nat add chain=srcnat src-address=192.168.69.21 dst-address=192.168.69.98 protocol=tcp dst-port=18899 action=masquerade comment="claude-inverter-capanno hairpin"
/ip firewall filter add chain=forward src-address=192.168.69.21 out-interface-list=WAN protocol=tcp action=reject reject-with=tcp-reset comment="claude-inverter-capanno blocco cloud" place-before=1
/ip firewall connection remove [find src-address~"^192.168.69.21:"]

# --- ROLLBACK (il dongle torna al cloud SmartESS da solo) ---
# /ip firewall nat remove [find comment~"claude-inverter-capanno"]
# /ip firewall filter remove [find comment~"claude-inverter-capanno"]
# /ip firewall connection remove [find src-address~"^192.168.69.21:"]
# facoltativo: /ip dhcp-server lease remove [find comment~"claude-inverter-capanno"]
