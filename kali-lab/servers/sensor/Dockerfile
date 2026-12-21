# Debian 12 (bookworm) لا يحوي حزمة suricata؛ نستخدم Ubuntu حيث تتوفّر في universe
FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends suricata iproute2 procps && rm -rf /var/lib/apt/lists/*
COPY local.rules /opt/local.rules
COPY run.sh /run.sh
RUN chmod +x /run.sh
CMD ["/run.sh"]
