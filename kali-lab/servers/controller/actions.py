"""متحكّم المختبر — تعريف الأدوار وقائمة الأوامر المسموح بها (allowlist) والتحقق من المدخلات.

مبدأ الأمان: لا يُبنى أي أمر من نص حرّ. كل قيمة من المستخدم تمرّ على تحقّق صارم
(IP داخل شبكات المختبر، MAC بصيغة صحيحة، اسم العقدة ضمن خريطة ثابتة، مفتاح الجدار
ضمن قائمة ثابتة، اسم السكربت بنمط مقيّد). لا shell=True ولا سلاسل أوامر — argv فقط.
"""
import ipaddress
import re

LAB_NETS = [ipaddress.ip_network("10.10.10.0/24"), ipaddress.ip_network("10.20.0.0/16")]

# خريطة العقد لكل مستوى: الحاوية، واجهة شبكة المختبر، والشبكة الفرعية
NODES = {
    1: {
        "kali":  {"ctr": "l1-kali",        "iface": "eth0", "net": "10.10.10.0/24", "ip": "10.10.10.10", "red": True},
        "blue":  {"ctr": "l1-blue-server", "iface": "eth0", "net": "10.10.10.0/24", "ip": "10.10.10.30"},
        "dvwa":  {"ctr": "l1-dvwa",         "iface": "eth0", "net": "10.10.10.0/24", "ip": "10.10.10.21"},
        "juice": {"ctr": "l1-juiceshop",    "iface": "eth0", "net": "10.10.10.0/24", "ip": "10.10.10.22"},
        "msf":   {"ctr": "l1-metasploitable","iface": "eth0","net": "10.10.10.0/24", "ip": "10.10.10.23"},
    },
    2: {
        "kali":  {"ctr": "l2-kali",     "iface": "eth0", "net": "10.20.0.0/24",  "ip": "10.20.0.10", "red": True},
        "web":   {"ctr": "l2-web",      "iface": "eth0", "net": "10.20.10.0/24", "ip": "10.20.10.20"},
        "db":    {"ctr": "l2-db",       "iface": "eth0", "net": "10.20.20.0/24", "ip": "10.20.20.30"},
        "files": {"ctr": "l2-files",    "iface": "eth0", "net": "10.20.20.0/24", "ip": "10.20.20.40"},
    },
}
# حاوية الجدار الناري لكل مستوى (المستوى 1 يدافع كل خادم عن نفسه عبر INPUT)
FIREWALL = {1: "l1-blue-server", 2: "l2-firewall"}
MOVABLE = {1: ["blue", "dvwa", "juice", "msf"], 2: ["web", "db", "files"]}

# مفاتيح حجب الجدار الناري (المستوى 2 فقط: FORWARD بين الشبكات)
FW_KEYS = {
    2: {
        "dmz_db":  {"label": "DMZ ← DB (3306)",      "rule": ["-s", "10.20.10.0/24", "-d", "10.20.20.0/24", "-p", "tcp", "--dport", "3306", "-j", "DROP"]},
        "dmz_smb": {"label": "DMZ ← SMB (445)",       "rule": ["-s", "10.20.10.0/24", "-d", "10.20.20.0/24", "-p", "tcp", "--dport", "445",  "-j", "DROP"]},
        "icmp":    {"label": "ICMP بين الشبكات",       "rule": ["-p", "icmp", "-j", "DROP"]},
    },
    1: {},
}

# الأدوار والصلاحيات
ROLES = {
    "instructor":  {"team": "white", "name": "المدرّب"},
    "red_leader":  {"team": "red",   "name": "قائد الأحمر"},
    "red_member":  {"team": "red",   "name": "المهاجم"},
    "blue_leader": {"team": "blue",  "name": "قائد الأزرق"},
    "blue_member": {"team": "blue",  "name": "المدافع"},
}
# الإجراء -> من يملكه مباشرة، وهل يحتاج رفع صلاحية
ACTION_PERMS = {
    "fw_block":     {"roles": ["blue_leader", "instructor"], "esc": False},
    "block_source": {"roles": ["blue_leader", "instructor"], "esc": True},
    "move_target":  {"roles": ["blue_leader", "instructor"], "esc": False},
    "set_mac":      {"roles": ["blue_leader", "instructor"], "esc": False},
    "spoof":        {"roles": ["red_leader", "instructor"],  "esc": False},
    "run_script":   {"roles": ["red_leader", "red_member", "instructor"], "esc": False},
}
# أعضاء الفريق يرفعون طلباً فقط
MEMBER_ROLES = {"blue_member": "blue", "red_member": "red"}
SCRIPT_DIR = "/home/student/labs/redscripts"
_MAC = re.compile(r"^([0-9a-f]{2}:){5}[0-9a-f]{2}$")
_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,40}$")


class ValidationError(ValueError):
    pass


def in_scope(ip):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(a in n for n in LAB_NETS)


def v_ip(ip, net=None):
    if not isinstance(ip, str) or not in_scope(ip):
        raise ValidationError(f"IP خارج نطاق المختبر أو غير صحيح: {ip!r}")
    if net and ipaddress.ip_address(ip) not in ipaddress.ip_network(net):
        raise ValidationError(f"IP خارج الشبكة الفرعية {net}: {ip!r}")
    return ip


def v_mac(mac):
    if not isinstance(mac, str) or not _MAC.match(mac):
        raise ValidationError(f"MAC غير صحيح: {mac!r}")
    return mac


def v_node(level, node, movable=False):
    nodes = NODES.get(level, {})
    if node not in nodes:
        raise ValidationError(f"عقدة غير معروفة: {node!r}")
    if movable and node not in MOVABLE.get(level, []):
        raise ValidationError(f"لا يُسمح بتغيير هذه العقدة: {node!r}")
    return nodes[node]


def v_name(name):
    if not isinstance(name, str) or ".." in name or "/" in name or not _NAME.match(name):
        raise ValidationError(f"اسم سكربت غير صالح: {name!r}")
    return name


def v_fwkey(level, key):
    keys = FW_KEYS.get(level, {})
    if key not in keys:
        raise ValidationError(f"مفتاح جدار غير معروف لهذا المستوى: {key!r}")
    return key


def build_commands(level, atype, args, inv):
    """يعيد dict: {ctr, cmds: [[argv...],...], label}. يرمي ValidationError عند أي خطأ.
    inv: جرد حالي {node: {ip, mac}} يُستعمل لمعرفة IP القديم. argv هنا هو ما يلي
    (docker exec <ctr>)."""
    args = args or {}
    if atype == "fw_block":
        key = v_fwkey(level, args.get("key"))
        if level != 2:
            raise ValidationError("حجب المسار متاح في المستوى 2 فقط")
        rule = FW_KEYS[level][key]["rule"]
        return {"ctr": FIREWALL[level], "cmds": [["iptables", "-I", "FORWARD", "1"] + rule],
                "label": "حجب مسار بالجدار: " + FW_KEYS[level][key]["label"]}

    if atype == "block_source":
        kali_ip = (inv.get("kali") or {}).get("ip") or NODES[level]["kali"]["ip"]
        v_ip(kali_ip)
        if level == 2:
            return {"ctr": FIREWALL[2], "cmds": [["iptables", "-I", "FORWARD", "1", "-s", kali_ip, "-j", "DROP"]],
                    "label": f"حجب مصدر المهاجم {kali_ip} (FORWARD)"}
        return {"ctr": FIREWALL[1], "cmds": [["iptables", "-I", "INPUT", "1", "-s", kali_ip, "-j", "DROP"]],
                "label": f"حجب مصدر المهاجم {kali_ip} (INPUT)"}

    if atype == "move_target":
        n = v_node(level, args.get("node"), movable=True)
        new = v_ip(args.get("ip"), net=n["net"])
        old = (inv.get(args["node"]) or {}).get("ip") or n["ip"]
        pfx = n["net"].split("/")[1]
        # flush ثم add: يتجنّب حذف العنوان الجديد بالتتالي عند إزالة العنوان الأساسي
        return {"ctr": n["ctr"], "cmds": [
            ["ip", "-4", "addr", "flush", "dev", n["iface"]],
            ["ip", "addr", "add", f"{new}/{pfx}", "brd", "+", "dev", n["iface"]],
        ], "label": f"نقل IP لـ {args['node']}: {old} ← {new} (دفاع متحرّك)"}

    if atype == "set_mac":
        n = v_node(level, args.get("node"))
        mac = v_mac(args.get("mac"))
        return {"ctr": n["ctr"], "cmds": [
            ["ip", "link", "set", "dev", n["iface"], "down"],
            ["ip", "link", "set", "dev", n["iface"], "address", mac],
            ["ip", "link", "set", "dev", n["iface"], "up"],
        ], "label": f"تغيير MAC لـ {args['node']} ← {mac} (Port Security)"}

    if atype == "spoof":
        n = NODES[level]["kali"]
        new = v_ip(args.get("ip"), net=n["net"])
        mac = v_mac(args.get("mac"))
        old = (inv.get("kali") or {}).get("ip") or n["ip"]
        pfx = n["net"].split("/")[1]
        return {"ctr": n["ctr"], "cmds": [
            ["ip", "link", "set", "dev", n["iface"], "down"],
            ["ip", "link", "set", "dev", n["iface"], "address", mac],
            ["ip", "link", "set", "dev", n["iface"], "up"],
            ["ip", "-4", "addr", "flush", "dev", n["iface"]],
            ["ip", "addr", "add", f"{new}/{pfx}", "brd", "+", "dev", n["iface"]],
        ], "label": f"تزييف هوية kali: IP {new} / MAC {mac} (قديم {old})"}

    if atype == "run_script":
        name = v_name(args.get("name"))
        path = f"{SCRIPT_DIR}/{name}"
        # اختر المفسّر حسب الامتداد (لا نفترض bash دائماً): .py→python3، .sh→bash، غير ذلك→تنفيذ مباشر بالـ shebang
        if name.endswith(".py"):
            argv = ["python3", path]
        elif name.endswith(".sh"):
            argv = ["bash", path]
        else:
            argv = [path]
        return {"ctr": NODES[level]["kali"]["ctr"],
                "cmds": [argv],
                "label": f"تشغيل سكربت هجوم: {name}"}

    raise ValidationError(f"نوع إجراء غير معروف: {atype!r}")


def allowed_actions(role, escalated):
    out = []
    for atype, p in ACTION_PERMS.items():
        if role in p["roles"] and (not p["esc"] or escalated):
            out.append(atype)
    return out
