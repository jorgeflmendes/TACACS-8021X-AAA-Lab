FROM ruivaladas/saar-tools:latest

RUN apt-get update && \
DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends freeradius freeradius-utils && \
rm -rf /var/lib/apt/lists/*

COPY tac_plus_lite.py /usr/local/bin/tac_plus_lite.py
COPY aaa_start.sh /usr/local/bin/aaa_start.sh

RUN chmod +x /usr/local/bin/tac_plus_lite.py /usr/local/bin/aaa_start.sh && \
mkdir -p /etc/tacacs+ /var/log/freeradius /var/log/tacacs+

CMD ["/usr/local/bin/aaa_start.sh"]
