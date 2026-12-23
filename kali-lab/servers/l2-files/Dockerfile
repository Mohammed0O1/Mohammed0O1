FROM debian:12-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends samba iproute2 ca-certificates && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /srv/backup && echo 'LAB{L2_files_flag_lateral_movement_smb}' > /srv/backup/flag.txt \
 && printf 'db_admin=root\ndb_pass=Rootpass#2024\n' > /srv/backup/db_credentials.txt && chmod -R a+rX /srv/backup
COPY smb.conf /etc/samba/smb.conf
COPY route.sh /route.sh
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh /route.sh
ENTRYPOINT ["/entrypoint.sh"]
