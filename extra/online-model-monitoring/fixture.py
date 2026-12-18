#!/usr/bin/env python3
import json
from pathlib import Path
def monitor(scores, threshold=0.8, window=5):
    alerts=[]
    for i in range(len(scores)):
        w=scores[max(0,i-window+1):i+1]
        avg=sum(w)/len(w)
        if avg < threshold:
            alerts.append({"t":i,"avg":round(avg,3)})
    return alerts
def main():
    scores=[0.95,0.92,0.91,0.9,0.88,0.7,0.65,0.6]  # degrade
    alerts=monitor(scores, 0.8, 3)
    ok = len(alerts)>=1 and alerts[0]["t"]>=5
    Path("results.json").write_text(json.dumps({"alerts":alerts,"pass":ok,"order_metric":"draft_quality"}, indent=2), encoding="utf-8")
    print(alerts); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
