# Architecture

| Path | Components | Protocols |
| --- | --- | --- |
| Device administration | Client, R1, TACACS+ server | TACACS+ over TCP/49 |
| Port access | Supplicant, IOSvL2 switch, RADIUS server | EAPOL and RADIUS |

`configs/r1-tacacs.cfg.template` configures TACACS+ authentication, exec authorization, command authorization, and accounting on R1. `configs/switch-8021x.cfg.template` configures RADIUS and 802.1X on the switch.

The TACACS+ service in `src/tacacs_server/` is limited to the protocol paths used by this topology. It requires environment-provided shared secrets and passwords.
