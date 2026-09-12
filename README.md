# TACACS+ and 802.1X AAA


GNS3 configurations and container helpers for device administration with TACACS+ and port access with RADIUS-backed IEEE 802.1X.

> [!WARNING]
> Use only with devices and networks you are authorized to administer.

## What it covers

- Local Cisco AAA as a baseline before server-based authorization.
- TACACS+ login, privilege assignment, command authorization and accounting.
- Shared-secret rotation and user-password changes.
- Wired 802.1X with a supplicant, IOSvL2 authenticator and RADIUS server.
- PEAP/MSCHAPv2 authentication over EAPOL and RADIUS.

## Topology

```mermaid
flowchart LR
CLIENT["Administrative client"] --> R1["Cisco R1"]
R1 --> TACACS["TACACS+\nTCP/49"]
SUPP["802.1X supplicant"] --> SW["IOSvL2 switch"]
PC["Unauthenticated endpoint"] --> SW
SW --> RADIUS["RADIUS\n1812/1813"]
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the protocol roles and configuration mapping.

## Layout

```text
configs/            Cisco IOS configuration templates
src/tacacs_server/  TACACS+ and RADIUS container source
src/supplicant/     wired 802.1X supplicant container source
scripts/            image build and configuration rendering helpers
tests/              TACACS+ authorization tests
evidence/           selected console and protocol summaries
```

## Requirements

- GNS3 with Cisco IOS and IOSvL2 nodes.
- Docker available to build the AAA and supplicant images.
- An isolated administrative client and wired access topology.

## Quick start

Build the local images, render both switch/router templates with non-default secrets, and run the checks:

```bash
python3 scripts/build_image.py
python3 scripts/build_supplicant_image.py

TACACS_KEY=... LOCAL_ADMIN_PASSWORD=... \
  python3 scripts/render_config.py configs/r1-tacacs.cfg.template r1.cfg
RADIUS_SECRET=... \
  python3 scripts/render_config.py configs/switch-8021x.cfg.template switch.cfg

python3 -m unittest discover -s tests -v
```

## Verification

- Authenticate an administrator through TACACS+ and confirm the assigned privilege level.
- Confirm permitted commands succeed and restricted configuration commands are denied for the limited account.
- Check TACACS+ accounting records after login and logout.
- Authenticate the wired supplicant, then verify an unauthenticated endpoint cannot pass traffic through its access port.

## Safety

Do not commit shared secrets, credentials, captures, IOS images, VM disks or local GNS3 project files. See [SECURITY.md](SECURITY.md).
