#!/bin/sh
set -eu

: "${TACACS_KEY:?Set TACACS_KEY to a TACACS+ shared secret}"
: "${RADIUS_SECRET:?Set RADIUS_SECRET to a RADIUS shared secret}"
: "${TACACS_ADMIN_PASSWORD:?Set TACACS_ADMIN_PASSWORD for the administrator account}"
: "${TACACS_READONLY_PASSWORD:?Set TACACS_READONLY_PASSWORD for the read-only account}"
: "${RADIUS_USER_PASSWORD:?Set RADIUS_USER_PASSWORD for the 802.1X accounts}"

# Configure TACACS+ and RADIUS for the GNS3 topology.

if [ -n "${NODE_IP:-}" ]; then
    : "${NODE_INTERFACE:=eth0}"
    ip address replace "$NODE_IP" dev "$NODE_INTERFACE"
    ip link set "$NODE_INTERFACE" up
fi

if [ -n "${NODE_GATEWAY:-}" ]; then
    ip route replace default via "$NODE_GATEWAY"
fi

echo "Configuring TACACS+ settings..."
cat >/etc/tacacs+/tac_plus.conf <<EOF
key = "$TACACS_KEY"

user = gns3 {
    default service = permit
    login = cleartext "$TACACS_ADMIN_PASSWORD"
    service = exec {
        priv-lvl = 15
    }
}

user = readonly {
    login = cleartext "$TACACS_READONLY_PASSWORD"
    service = exec {
        priv-lvl = 1
    }
    cmd = show {
        permit .*
    }
    cmd = exit {
        permit .*
    }
    default command = deny
}
EOF

echo "Configuring RADIUS clients..."
cat >/etc/freeradius/3.0/clients.conf <<EOF
client switch {
    ipaddr = 10.1.1.100
    secret = $RADIUS_SECRET
}

client router {
    ipaddr = 10.0.0.254
    secret = $RADIUS_SECRET
}
EOF

echo "Configuring RADIUS users..."
cat >/etc/freeradius/3.0/users <<EOF
bob Cleartext-Password := "$RADIUS_USER_PASSWORD"
    Service-Type = Framed-User

alice Cleartext-Password := "$RADIUS_USER_PASSWORD"
    Service-Type = Framed-User
EOF

echo "Setting default EAP type to PEAP..."
sed -i 's/^default_eap_type = .*/default_eap_type = peap/' /etc/freeradius/3.0/mods-enabled/eap || true

echo "Preparing directories and permissions..."
mkdir -p /var/run/freeradius /var/log/freeradius/radacct
chown -R freerad:freerad /var/run/freeradius /var/log/freeradius || true
mkdir -p /var/log/tacacs+

echo "Starting services..."
TACACS_GNS3_PASSWORD="$TACACS_ADMIN_PASSWORD" TACACS_READONLY_PASSWORD="$TACACS_READONLY_PASSWORD" \
python3 /usr/local/bin/tac_plus_lite.py --key "$TACACS_KEY" --acct /var/log/tac_plus.acct >/var/log/tacacs+/tac_plus_lite.log 2>&1 &
freeradius -fxx -l /var/log/freeradius/radius.log &

echo "Services started. Tailing logs..."
tail -f /var/log/tacacs+/tac_plus_lite.log /var/log/freeradius/radius.log
