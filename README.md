# TACACS+ and 802.1X AAA Lab

> A reproducible GNS3 AAA lab covering Cisco local AAA, TACACS+ authentication, command authorization, accounting, RADIUS-backed 802.1X, EAPOL, and PEAP/MSCHAPv2.

[![GNS3](https://img.shields.io/badge/GNS3-lab-orange)](https://www.gns3.com/)
[![Academic](https://img.shields.io/badge/Academic-SAAR%202025%2F2026-blue)](#academic-context)

> [!WARNING]
> This repository documents controlled academic network-security lab work. Run the commands and scenarios only in isolated environments where you have authorization. Licensed appliance images, course handouts, raw packet captures, and local lab state are intentionally excluded.

## Overview

This repository packages the SAAR AAA laboratory as a focused authentication, authorization, and accounting project. It shows the transition from local router AAA to TACACS+-backed administration, then validates 802.1X port-based access control using a supplicant, an authenticator switch, and a RADIUS server.

The repository is organized for public review: report source, architecture notes, selected evidence, CI-safe validation, and publication hygiene files are kept separate from generated or restricted lab artefacts.

## Academic Context

SAAR / Advanced Network Security and Architectures at Instituto Superior Tecnico. The lab emphasizes protocol roles, administrative authorization, accounting evidence, and packet-level interpretation of AAA exchanges.

## Key Features

- Local Cisco AAA baseline before server-based AAA.
- TACACS+ authentication, privilege assignment, command authorization, and accounting records.
- Shared-key and password-change validation with decoded TACACS+ evidence.
- 802.1X role separation: supplicant, authenticator, and authentication server.
- EAPOL and RADIUS evidence for PEAP/MSCHAPv2 authentication.

## Architecture

```mermaid
flowchart LR
CLIENT["Telnet client"] --> R1["Cisco R1\nAAA client"]
R1 --> TACACS["TACACS+ server\nTCP/49"]
SUPP["802.1X supplicant"] --> SW["IOSvL2 switch\nauthenticator"]
PC1["Unauthenticated PC"] --> SW
SW --> RADIUS["RADIUS server\n1812/1813"]
TACACS --> EVIDENCE["AAA logs / capture summaries"]
RADIUS --> EVIDENCE
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for system boundaries, evidence flow, and publication caveats.

## Tech Stack

- GNS3
- Cisco IOS / IOSvL2
- TACACS+
- RADIUS / FreeRADIUS
- 802.1X / EAPOL
- PEAP / MSCHAPv2
- Python helper server
- PDF Report

## Repository Structure

```text
.
|-- docs/
|   |-- ARCHITECTURE.md
|   `-- report/
|-- evidence/
|-- scripts/
|-- CONTRIBUTING.md
|-- SECURITY.md
`-- README.md
```

- `docs/report/` - Final PDF report extract and selected figures.
- `docs/ARCHITECTURE.md` - Topology, evidence flow, and publication boundary.
- `src/tacacs_server/` - Minimal TACACS+ helper files used in the lab.
- `evidence/` - Reviewed console outputs and decoded capture summaries.

## Getting Started

Clone the repository and run the portable publication checks:

```powershell
```

Full lab reproduction requires a local GNS3 environment with the corresponding Cisco/Linux appliances and the original lab topology. Those resources are not redistributed here.

## Evidence Policy

Evidence under `evidence/` is curated and text-based where possible. Raw captures (`.pcap`, `.pcapng`), VM images, IOS/ASAv images, GNS3 project IDs, large generated artefacts, and private course PDFs are not included. The report references course material instead of vendoring it.

## Security and Ethics

This is an authorized educational network-security project. Do not target third-party systems, production networks, or public infrastructure. See [SECURITY.md](SECURITY.md) for scope and reporting guidance.

## Limitations

- Full reproduction requires the original GNS3 topology and AAA server environment.
- Raw TACACS+, RADIUS, and EAPOL captures are excluded; decoded summaries are included instead.
- Lab credentials shown in the report are educational defaults only.

## Roadmap

- Add a containerized TACACS+ reproduction profile where licensing permits.
- Add a sanitized topology diagram exported from the final lab.
- Add local LaTeX build notes for the report.

## Usage Note

This repository is published as an academic portfolio and reproducibility artefact for SAAR laboratory work. Course guides, network appliance images, and third-party materials may be subject to separate terms.

## References

- [Instituto Superior Tecnico](https://tecnico.ulisboa.pt/)
- [GNS3](https://www.gns3.com/)
- [Wireshark](https://www.wireshark.org/)
- Project-specific lab guides and course slides are cited inside the report source.

## Topics

cybersecurity, network-security, aaa, tacacs, radius, 802-1x, eapol, gns3, cisco, academic-project
