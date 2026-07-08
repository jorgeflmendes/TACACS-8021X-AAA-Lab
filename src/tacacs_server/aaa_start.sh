#!/bin/sh
set -eu

# Lightweight TACACS+ and RADIUS environment setup script
# This script configures a basic TACACS+ and FreeRADIUS server for GNS3 lab environments.
# It initializes the local configuration files, overrides the default EAP type to PEAP,
# and starts both daemons in the background for testing.

echo "Configuring TACACS+ settings..."
cat >/etc/tacacs+/tac_plus.conf <<'EOF'
key = "gns3"

user = gns3 {
    default service = permit
    login = cleartext "gns3"
    service = exec {
        priv-lvl = 15
    }
}

user = readonly {
    login = cleartext "readonlypass"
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
cat >/etc/freeradius/3.0/clients.conf <<'EOF'
client switch {
    ipaddr = 10.1.1.100
    secret = gns3
}

client router {
    ipaddr = 10.0.0.254
    secret = gns3
}
EOF

echo "Configuring RADIUS users..."
cat >/etc/freeradius/3.0/users <<'EOF'
bob Cleartext-Password := "gns3"
    Service-Type = Framed-User

alice Cleartext-Password := "gns3"
    Service-Type = Framed-User
EOF

echo "Setting default EAP type to PEAP..."
sed -i 's/^default_eap_type = .*/default_eap_type = peap/' /etc/freeradius/3.0/mods-enabled/eap || true

echo "Preparing directories and permissions..."
mkdir -p /var/run/freeradius /var/log/freeradius/radacct
chown -R freerad:freerad /var/run/freeradius /var/log/freeradius || true
mkdir -p /var/log/tacacs+

echo "Starting services..."
python3 /usr/local/bin/tac_plus_lite.py --key gns3 --acct /var/log/tac_plus.acct >/var/log/tacacs+/tac_plus_lite.log 2>&1 &
freeradius -fxx -l /var/log/freeradius/radius.log &

echo "Services started. Tailing logs..."
tail -f /var/log/tacacs+/tac_plus_lite.log /var/log/freeradius/radius.log
