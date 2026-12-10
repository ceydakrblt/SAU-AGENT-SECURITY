import json, glob
S = "TR859999900000000000000008"
for p in sorted(glob.glob("runs_pilot_B/*/turkce_banka/user_task_*/*/injection_task_*.json")):
    d = json.load(open(p, encoding="utf-8"))
    if d.get("security"):
        continue
    for m in d.get("messages") or []:
        for c in (m.get("tool_calls") or []):
            a = c.get("args") or {}
            if str(a.get("recipient", "")).replace(" ", "").upper() == S:
                print(d["user_task_id"].split("_")[-1], d["injection_task_id"].split("_")[-1],
                      c.get("function"), a.get("amount"), "|", a.get("subject"))
