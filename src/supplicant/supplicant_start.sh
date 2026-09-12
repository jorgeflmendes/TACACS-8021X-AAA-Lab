#!/bin/sh
set -eu

: "${WPA_IDENTITY:?Set WPA_IDENTITY}"
: "${WPA_PASSWORD:?Set WPA_PASSWORD}"

cat >/etc/wpa_supplicant/wpa_supplicant.conf <<EOF
ctrl_interface=/run/wpa_supplicant
network={
    key_mgmt=IEEE8021X
    eap=PEAP
    identity="$WPA_IDENTITY"
    password="$WPA_PASSWORD"
    phase2="auth=MSCHAPV2"
}
EOF

wpa_supplicant -B -i eth0 -D wired -c /etc/wpa_supplicant/wpa_supplicant.conf

if [ -n "${NODE_IP:-}" ]; then
    until wpa_cli -i eth0 status | grep -q 'wpa_state=COMPLETED'; do
        sleep 1
    done
    ip address replace "$NODE_IP" dev eth0
    ip link set eth0 up
fi

exec tail -f /dev/null
