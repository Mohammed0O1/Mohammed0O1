FROM debian:12-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends apache2 php libapache2-mod-php php-mysql iproute2 iputils-ping ca-certificates && rm -rf /var/lib/apt/lists/*
COPY site/ /var/www/html/
RUN rm -f /var/www/html/index.html && echo 'LAB{L2_web_flag_foothold_on_dmz}' > /var/www/flag.txt
COPY route.sh /route.sh
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh /route.sh
ENTRYPOINT ["/entrypoint.sh"]
