# Architecture Notes - TACACS+ and 802.1X AAA Lab

## Lab Topology

The lab has two parts: an R1 administrative access topology with a TACACS+ server and Telnet client, and an 802.1X topology with a supplicant host, IOSvL2 authenticator switch, unauthenticated PC, and RADIUS server.

## Evidence Flow

Router/switch outputs, TACACS+ logs, RADIUS logs, and EAPOL/RADIUS packet summaries were preserved as text evidence. Raw packet captures are excluded.

## Publication Boundary

The repository keeps report source and selected reviewed evidence. It deliberately excludes:

- raw TACACS+/EAPOL/RADIUS PCAP files
- course lab guide PDFs
- GNS3 project IDs
- licensed network images
- real credentials outside lab defaults

## Reproduction Assumptions

The lab was executed in GNS3 using Cisco/GNS3 appliances and Linux containers. Re-running the full topology requires local access to those appliances and the original lab guide. The portable CI only validates repository hygiene.
