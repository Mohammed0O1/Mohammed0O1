FROM debian:12-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends mariadb-server iproute2 ca-certificates && rm -rf /var/lib/apt/lists/*
RUN sed -i 's/^bind-address.*/bind-address = 0.0.0.0/' /etc/mysql/mariadb.conf.d/50-server.cnf
COPY init.sql /init.sql
COPY route.sh /route.sh
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh /route.sh
ENTRYPOINT ["/entrypoint.sh"]
