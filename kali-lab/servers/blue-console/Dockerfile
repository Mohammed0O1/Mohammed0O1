FROM debian:12-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      openssh-server sudo jq python3 python3-sklearn python3-pandas tcpdump iproute2 iputils-ping \
      less vim-tiny nano tmux curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* && mkdir -p /run/sshd
RUN useradd -m -s /bin/bash blue && usermod -aG sudo blue && echo 'blue ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/blue \
 && mkdir -p /home/blue/work && chown -R blue:blue /home/blue
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
