#!/bin/bash
# قواعد الجدار الناري — يعدّلها الفريق الأزرق في /fw/rules.sh ويُطبَّق التعديل تلقائياً خلال ثوانٍ.
# فيها ضعف مقصود يجب على الأزرق اكتشافه وإصلاحه.
iptables -F FORWARD
iptables -P FORWARD DROP
ATT=10.20.0.0/24; DMZ=10.20.10.0/24; INT=10.20.20.0/24
iptables -A FORWARD -m state --state ESTABLISHED,RELATED -j ACCEPT
iptables -A FORWARD -s $ATT -d 10.20.10.20 -p tcp --dport 80 -j ACCEPT          # الويب فقط من الخارج
iptables -A FORWARD -s $DMZ -d $INT -p tcp -m multiport --dports 3306,445 -j ACCEPT   # ضعف: DMZ تصل لـ DB و SMB معاً
iptables -A FORWARD -p icmp -j ACCEPT                                             # ضعف: ICMP مفتوح بين كل الشبكات
