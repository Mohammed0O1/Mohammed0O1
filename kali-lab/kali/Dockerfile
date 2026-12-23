FROM kalilinux/kali-rolling

ENV DEBIAN_FRONTEND=noninteractive
# أدوات المنهج: الاستطلاع، الويب، كلمات المرور، الشبكات، الاستغلال، التحليل
RUN apt-get update && apt-get install -y --no-install-recommends \
      kali-linux-headless \
      nmap masscan arp-scan netdiscover dnsutils whois \
      nikto gobuster dirb ffuf whatweb wfuzz sqlmap wpscan \
      hydra john hashcat hashid wordlists seclists \
      tcpdump tshark ettercap-text-only netcat-traditional socat \
      metasploit-framework exploitdb \
      enum4linux smbclient smbmap \
      python3 python3-pip python3-scapy python3-sklearn python3-pandas \
      openssh-server sudo iproute2 iputils-ping curl vim nano tmux \
    && gunzip -k /usr/share/wordlists/rockyou.txt.gz || true \
    && mkdir -p /run/sshd \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash student && usermod -aG sudo student \
    && echo 'student ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/student \
    && mkdir -p /home/student/work && chown -R student:student /home/student

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 22
ENTRYPOINT ["/entrypoint.sh"]
