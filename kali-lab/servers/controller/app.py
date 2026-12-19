#!/usr/bin/env python3
"""متحكّم المختبر — خادم HTTP بلا تبعيات.

يمنح كل دور (مدرّب/قائد/عضو) صلاحيات محددة، ويُنفّذ قائمة أوامر مسموحة فقط على
حاويات المختبر عبر `docker exec`. الطلاب لا يملكون Docker — يصلون للـ API بالرمز فقط.

متغيّرات البيئة:
  LAB_LEVEL    المستوى (1 أو 2). افتراضي 2.
  LAB_EXECUTE  "1" ينفّذ فعلياً عبر docker؛ غير ذلك = وضع تجريبي (dry-run) يعيد argv فقط.
  LAB_SIM      "1" يولّد جرداً وتنبيهات وهمية حين لا يتوفر docker (للتطوير والاختبار).
  LAB_TOKENS   مسار ملف الرموز JSON {token: role}. افتراضي /data/tokens.json ثم tokens.json المجاور.
  LAB_DATA     مجلد البيانات (سجل التغييرات والطلبات). افتراضي /data.
  LAB_EVE      مسار eve.json لتنبيهات Suricata. افتراضي /var/log/suricata/eve.json.
  LAB_PORT     منفذ الاستماع. افتراضي 8080.
"""
import json
import os
import subprocess
import threading
import time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

import actions as A

LEVEL = int(os.environ.get("LAB_LEVEL", "2"))
EXECUTE = os.environ.get("LAB_EXECUTE") == "1"
SIM = os.environ.get("LAB_SIM") == "1"
DATA = os.environ.get("LAB_DATA", "/data")
EVE = os.environ.get("LAB_EVE", "/var/log/suricata/eve.json")
PORT = int(os.environ.get("LAB_PORT", "8080"))
HERE = os.path.dirname(os.path.abspath(__file__))
DASHBOARD = os.environ.get("LAB_DASHBOARD", os.path.join(HERE, "dashboard", "index.html"))

_lock = threading.Lock()
_state = {"changelog": [], "requests": [], "escalated": {"red": False, "blue": False}, "req_id": 1}


def load_tokens():
    for path in [os.environ.get("LAB_TOKENS"), os.path.join(DATA, "tokens.json"), os.path.join(HERE, "tokens.json")]:
        if path and os.path.exists(path):
            try:
                with open(path) as f:
                    return json.load(f)
            except (OSError, json.JSONDecodeError):
                pass
    return {}


TOKENS = load_tokens()


def persist():
    try:
        os.makedirs(DATA, exist_ok=True)
        with open(os.path.join(DATA, "state.json"), "w") as f:
            json.dump({"changelog": _state["changelog"], "requests": _state["requests"],
                       "escalated": _state["escalated"]}, f, ensure_ascii=False)
    except OSError:
        pass


def restore():
    try:
        with open(os.path.join(DATA, "state.json")) as f:
            d = json.load(f)
        _state["changelog"] = d.get("changelog", [])
        _state["requests"] = d.get("requests", [])
        _state["escalated"] = d.get("escalated", {"red": False, "blue": False})
        _state["req_id"] = max([r["id"] for r in _state["requests"]] + [0]) + 1
    except (OSError, json.JSONDecodeError):
        pass


def docker(args, timeout=15):
    """ينفّذ docker بوسائط صريحة (قائمة)، بلا صدفة. يعيد (rc, out, err)."""
    try:
        p = subprocess.run(["docker"] + args, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except FileNotFoundError:
        return 127, "", "docker not found"
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


def log(actor, role, team, label, extra=None):
    e = {"t": int(time.time()), "actor": actor, "role": role, "team": team, "label": label}
    if extra:
        e.update(extra)
    with _lock:
        _state["changelog"].insert(0, e)
        _state["changelog"] = _state["changelog"][:500]
    persist()
    return e


# -------- قراءات --------
def inventory():
    inv = {}
    nodes = A.NODES.get(LEVEL, {})
    if SIM or not EXECUTE:
        for k, n in nodes.items():
            inv[k] = {"name": k, "ip": n["ip"], "mac": "02:42:%02x:%02x:%02x:%02x" % (LEVEL, 0, 0, int(n["ip"].split(".")[-1])), "net": n["net"]}
        _apply_sim_changes(inv)
        return inv
    for k, n in nodes.items():
        ip, mac = None, None
        # الحالة الحيّة الحقيقية داخل الحاوية (تعكس نقل IP / تزييف MAC)
        rc, out, _ = docker(["exec", n["ctr"], "ip", "-o", "addr", "show", n["iface"]], timeout=6)
        if rc == 0:
            for part in out.split():
                if part.count(".") == 3 and A.in_scope(part.split("/")[0]):
                    ip = part.split("/")[0]
                    break
        rc2, out2, _ = docker(["exec", n["ctr"], "cat", f"/sys/class/net/{n['iface']}/address"], timeout=6)
        if rc2 == 0 and out2.strip():
            mac = out2.strip()
        if not ip or not mac:  # تعذّر exec: ارجع إلى بيانات docker inspect
            rc3, out3, _ = docker(["inspect", "-f", "{{json .NetworkSettings.Networks}}", n["ctr"]])
            if rc3 == 0:
                try:
                    for net in json.loads(out3).values():
                        if A.in_scope(net.get("IPAddress", "")):
                            ip = ip or net["IPAddress"]
                            mac = mac or net.get("MacAddress", "?")
                            break
                except (json.JSONDecodeError, AttributeError):
                    pass
        inv[k] = {"name": k, "ip": ip or n["ip"], "mac": mac or "?", "net": n["net"]}
    return inv


def _apply_sim_changes(inv):
    # في الوضع التجريبي نعكس آخر تغييرات IP/MAC من سجل التغييرات ليبدو الجرد حيّاً
    for e in reversed(_state["changelog"]):
        d = e.get("apply")
        if not d:
            continue
        c = inv.get(d.get("node"))
        if c:
            if d.get("ip"):
                c["ip"] = d["ip"]
            if d.get("mac"):
                c["mac"] = d["mac"]


def firewall_snapshot():
    if SIM or not EXECUTE or LEVEL != 2:
        return []
    rc, out, _ = docker(["exec", A.FIREWALL[LEVEL], "iptables", "-S", "FORWARD"])
    return out.splitlines() if rc == 0 else []


def alerts(limit=15):
    out = []
    try:
        with open(EVE, errors="replace") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if e.get("event_type") == "alert":
                    out.append({"t": e.get("timestamp"), "src": e.get("src_ip"), "dst": e.get("dest_ip"),
                                "sig": e.get("alert", {}).get("signature"),
                                "sid": e.get("alert", {}).get("signature_id")})
    except OSError:
        return []
    return out[-limit:][::-1]


# -------- تنفيذ إجراء --------
def execute(level, atype, args, actor, role, team, via=None):
    inv = inventory()
    plan = A.build_commands(level, atype, args, inv)  # يرمي ValidationError
    ran = []
    if EXECUTE:
        for cmd in plan["cmds"]:
            rc, o, err = docker(["exec", plan["ctr"]] + cmd)
            ran.append({"cmd": cmd, "rc": rc, "err": (err or "").strip()[:200]})
            if rc != 0:
                break
        ok = all(r["rc"] == 0 for r in ran)
    else:
        ran = [{"cmd": c, "rc": 0, "dry": True} for c in plan["cmds"]]
        ok = True
    apply = None
    if atype in ("move_target", "spoof"):
        apply = {"node": "kali" if atype == "spoof" else args.get("node"), "ip": args.get("ip"), "mac": args.get("mac")}
    elif atype == "set_mac":
        apply = {"node": args.get("node"), "mac": args.get("mac")}
    entry = log(actor, role, team, plan["label"] + (" (اعتُمد)" if via else ""),
                {"type": atype, "ctr": plan["ctr"], "ok": ok, "apply": apply, "via": via})
    if atype == "escalate":
        pass
    return {"ok": ok, "label": plan["label"], "ctr": plan["ctr"], "ran": ran, "entry": entry, "executed": EXECUTE}


# -------- HTTP --------
class H(BaseHTTPRequestHandler):
    server_version = "LabController/1.0"

    def log_message(self, *a):
        pass

    def _auth(self):
        tok = self.headers.get("X-Lab-Token", "")
        role = TOKENS.get(tok)
        if not role or role not in A.ROLES:
            return None
        info = A.ROLES[role]
        return {"role": role, "team": info["team"], "name": info["name"]}

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        if n <= 0 or n > 1 << 16:
            return {}
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except json.JSONDecodeError:
            return {}

    def _serve_file(self, path, ctype):
        try:
            with open(path, "rb") as f:
                body = f.read()
        except OSError:
            return self._json(404, {"error": "not found"})
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = urlparse(self.path).path
        if p in ("/", "/console", "/console.html"):
            return self._serve_file(os.path.join(HERE, "console.html"), "text/html; charset=utf-8")
        if p in ("/live", "/live/", "/live/index.html"):
            return self._serve_file(DASHBOARD, "text/html; charset=utf-8")
        if p == "/api/health":
            return self._json(200, {"ok": True, "level": LEVEL, "execute": EXECUTE, "sim": SIM})
        u = self._auth()
        if not u:
            return self._json(401, {"error": "رمز غير صالح أو مفقود (X-Lab-Token)"})
        if p == "/api/whoami":
            return self._json(200, u)
        if p == "/api/actions":
            esc = _state["escalated"].get(u["team"], False)
            return self._json(200, {"role": u["role"], "team": u["team"], "escalated": esc,
                                    "actions": A.allowed_actions(u["role"], esc),
                                    "fw_keys": A.FW_KEYS.get(LEVEL, {}), "movable": A.MOVABLE.get(LEVEL, [])})
        if p == "/api/state":
            with _lock:
                reqs = list(_state["requests"])
                chl = list(_state["changelog"])
                esc = dict(_state["escalated"])
            return self._json(200, {"level": LEVEL, "execute": EXECUTE, "escalated": esc,
                                    "inventory": inventory(), "firewall": firewall_snapshot(),
                                    "alerts": alerts(), "changelog": chl, "requests": reqs})
        return self._json(404, {"error": "no such endpoint"})

    def do_POST(self):
        p = urlparse(self.path).path
        u = self._auth()
        if not u:
            return self._json(401, {"error": "رمز غير صالح أو مفقود (X-Lab-Token)"})
        body = self._body()

        if p == "/api/reset":
            if u["role"] != "instructor":
                return self._json(403, {"error": "إعادة الضبط للمدرّب فقط"})
            with _lock:
                _state["changelog"] = []
                _state["requests"] = []
                _state["escalated"] = {"red": False, "blue": False}
                _state["req_id"] = 1
            persist()
            log(u["name"], u["role"], u["team"], "إعادة ضبط حالة المتحكّم (جلسة جديدة)", {"type": "reset"})
            return self._json(200, {"ok": True})

        if p == "/api/escalate":
            if u["role"] not in ("red_leader", "blue_leader", "instructor"):
                return self._json(403, {"error": "رفع الصلاحية للقادة فقط"})
            team = u["team"] if u["team"] in ("red", "blue") else body.get("team")
            if team not in ("red", "blue"):
                return self._json(400, {"error": "حدّد الفريق"})
            with _lock:
                _state["escalated"][team] = True
            e = log(u["name"], u["role"], u["team"], f"رفع صلاحيات الفريق {'الأحمر' if team=='red' else 'الأزرق'}", {"type": "escalate"})
            return self._json(200, {"ok": True, "escalated": _state["escalated"], "entry": e})

        if p == "/api/action":
            atype = body.get("type")
            perm = A.ACTION_PERMS.get(atype)
            if not perm:
                return self._json(400, {"error": "نوع إجراء غير معروف"})
            if u["role"] not in perm["roles"]:
                return self._json(403, {"error": "هذا الإجراء ليس من صلاحيات دورك"})
            if perm["esc"] and not _state["escalated"].get(u["team"], False):
                return self._json(403, {"error": "يلزم رفع الصلاحية أولاً"})
            try:
                res = execute(LEVEL, atype, body.get("args"), u["name"], u["role"], u["team"])
            except A.ValidationError as e:
                return self._json(400, {"error": str(e)})
            return self._json(200, res)

        if p == "/api/request":
            if u["role"] not in A.MEMBER_ROLES:
                return self._json(403, {"error": "الطلبات للأعضاء فقط؛ القائد ينفّذ مباشرة"})
            atype = body.get("type")
            if atype not in A.ACTION_PERMS:
                return self._json(400, {"error": "نوع إجراء غير معروف"})
            try:  # تحقّق مبكر من المدخلات حتى لا يُعتمد طلب فاسد
                A.build_commands(LEVEL, atype, body.get("args"), inventory())
            except A.ValidationError as e:
                return self._json(400, {"error": str(e)})
            with _lock:
                rid = _state["req_id"]
                _state["req_id"] += 1
                req = {"id": rid, "team": u["team"], "actor": u["name"], "role": u["role"],
                       "type": atype, "args": body.get("args") or {}, "label": body.get("label") or atype,
                       "status": "pending", "t": int(time.time())}
                _state["requests"].insert(0, req)
            persist()
            return self._json(200, {"ok": True, "request": req})

        if p.startswith("/api/request/"):
            parts = p.split("/")
            if len(parts) != 5 or parts[4] not in ("approve", "deny"):
                return self._json(404, {"error": "no such endpoint"})
            if u["role"] not in ("red_leader", "blue_leader", "instructor"):
                return self._json(403, {"error": "الاعتماد للقادة فقط"})
            try:
                rid = int(parts[3])
            except ValueError:
                return self._json(400, {"error": "معرّف غير صحيح"})
            with _lock:
                req = next((r for r in _state["requests"] if r["id"] == rid), None)
                if not req:
                    return self._json(404, {"error": "الطلب غير موجود"})
                if u["role"] != "instructor" and req["team"] != u["team"]:
                    return self._json(403, {"error": "تعتمد طلبات فريقك فقط"})
                if req["status"] != "pending":
                    return self._json(409, {"error": "الطلب غير معلّق"})
                decision = "approved" if parts[4] == "approve" else "denied"
                req["status"] = decision
            persist()
            if decision == "denied":
                log(u["name"], u["role"], u["team"], f"رفض طلب {req['actor']}: {req['label']}", {"type": "deny"})
                return self._json(200, {"ok": True, "status": "denied"})
            try:
                res = execute(LEVEL, req["type"], req["args"], u["name"], u["role"], u["team"], via=req["actor"])
            except A.ValidationError as e:
                return self._json(400, {"error": str(e)})
            return self._json(200, {"ok": True, "status": "approved", "result": res})

        return self._json(404, {"error": "no such endpoint"})


def main():
    restore()
    mode = "تنفيذ فعلي" if EXECUTE else "تجريبي (dry-run)"
    print(f"[controller] level={LEVEL} mode={mode} sim={SIM} tokens={len(TOKENS)} port={PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()


if __name__ == "__main__":
    main()
