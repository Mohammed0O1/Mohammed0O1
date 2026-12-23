FROM debian:12-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      openssh-server apache2 php libapache2-mod-php rsyslog fail2ban iptables \
      tcpdump python3 sudo iproute2 iputils-ping procps less vim-tiny ca-certificates \
    && rm -rf /var/lib/apt/lists/* && mkdir -p /run/sshd
# ثغرات مقصودة: كلمات مرور ضعيفة + LFI في الموقع
RUN useradd -m -s /bin/bash blue && usermod -aG sudo blue && echo 'blue ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/blue \
 && useradd -m -s /bin/bash admin && echo 'admin:admin123' | chpasswd \
 && (useradd -m -s /bin/bash backup || usermod -s /bin/bash -d /home/backup -m backup) && echo 'backup:Summer2024' | chpasswd \
 && echo 'LAB{L1_user_flag_ssh_weak_password}' > /home/admin/flag.txt && chown admin:admin /home/admin/flag.txt \
 && echo 'LAB{L1_root_flag_blue_server}' > /root/flag.txt && chmod 600 /root/flag.txt \
 && echo 'admin ALL=(ALL) NOPASSWD: /usr/bin/less' > /etc/sudoers.d/admin
COPY site/ /var/www/html/
RUN rm -f /var/www/html/index.html
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 22 80
ENTRYPOINT ["/entrypoint.sh"]
