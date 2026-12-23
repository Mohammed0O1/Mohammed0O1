FROM debian:12-slim
RUN apt-get update && apt-get install -y --no-install-recommends iptables iproute2 && rm -rf /var/lib/apt/lists/*
COPY default-rules.sh /opt/default-rules.sh
COPY fw-apply.sh /fw-apply.sh
RUN chmod +x /fw-apply.sh
CMD ["/fw-apply.sh"]
