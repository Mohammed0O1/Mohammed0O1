#!/usr/bin/env python3
"""ذكاء اصطناعي للأزرق: كشف الشذوذ في تدفقات الشبكة (IsolationForest) من eve.json.
الفكرة: نتعلم السلوك الطبيعي لكل مصدر (عدد الوجهات/المنافذ/الحزم) ونعلّم الشاذ.
مثال: python3 flow_anomaly.py /var/log/suricata/eve.json --contamination 0.05"""
import argparse, json
import pandas as pd
from sklearn.ensemble import IsolationForest

def load_flows(path):
    rows = []
    with open(path, errors="replace") as f:
        for line in f:
            try: e = json.loads(line)
            except json.JSONDecodeError: continue
            if e.get("event_type") == "flow":
                fl = e.get("flow", {})
                rows.append({"src": e.get("src_ip"), "dst": e.get("dest_ip"), "dport": e.get("dest_port", 0),
                             "pkts": fl.get("pkts_toserver", 0) + fl.get("pkts_toclient", 0),
                             "bytes": fl.get("bytes_toserver", 0) + fl.get("bytes_toclient", 0)})
    return pd.DataFrame(rows)

def features(df):
    g = df.groupby("src").agg(flows=("dst", "size"), dsts=("dst", "nunique"), ports=("dport", "nunique"),
                              pkts=("pkts", "sum"), bytes=("bytes", "sum"))
    g["pkts_per_flow"] = g["pkts"] / g["flows"]
    return g

def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("eve")
    ap.add_argument("--contamination", type=float, default=0.1)
    a = ap.parse_args()
    df = load_flows(a.eve)
    if len(df) == 0: raise SystemExit("لا توجد تدفقات — شغّل حركة مرور أولاً.")
    X = features(df)
    model = IsolationForest(contamination=a.contamination, random_state=42).fit(X)
    X["anomaly"] = model.predict(X) == -1
    X["score"] = model.score_samples(X.drop(columns="anomaly"))
    print(X.sort_values("score").to_string())
    print("\nمصادر مشبوهة:", ", ".join(X[X.anomaly].index) or "لا شيء")

if __name__ == "__main__":
    main()
