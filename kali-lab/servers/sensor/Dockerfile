FROM debian:12-slim
RUN apt-get update && apt-get install -y --no-install-recommends suricata iproute2 && rm -rf /var/lib/apt/lists/*
COPY local.rules /opt/local.rules
COPY run.sh /run.sh
RUN chmod +x /run.sh
CMD ["/run.sh"]
