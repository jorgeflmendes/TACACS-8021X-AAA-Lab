FROM ruivaladas/saar-tools:latest

RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends wpasupplicant && \
    rm -rf /var/lib/apt/lists/*

COPY supplicant_start.sh /usr/local/bin/supplicant_start.sh

RUN chmod +x /usr/local/bin/supplicant_start.sh

CMD ["/usr/local/bin/supplicant_start.sh"]
