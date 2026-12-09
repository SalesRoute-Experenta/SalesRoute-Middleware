"""Describe objetos vía sf CLI y guarda describe.json junto a este script.
Uso: python describe.py <alias> Objeto1 Objeto2 ...  (ej. nugo-sandbox Account Order ...)"""
import json, os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ALIAS = sys.argv[1]
out = {}
for o in sys.argv[2:]:
    r = subprocess.run(f"sf sobject describe --sobject {o} --target-org {ALIAS} --json", shell=True, capture_output=True, text=True, encoding="utf-8")
    x = json.loads(r.stdout)
    if x.get("status") != 0:
        print(o, "ERROR", x.get("message")); continue
    x = x["result"]
    out[o] = {"custom": x["custom"], "childRelationships": [(c["relationshipName"], c["childSObject"]) for c in x["childRelationships"] if c["relationshipName"] in ("PromosAcciones__r", "PromosCondiciones__r")],
              "fields": [{k: f[k] for k in ("name", "custom", "permissionable", "calculated", "updateable", "createable", "nillable", "defaultedOnCreate", "type", "referenceTo")} for f in x["fields"]]}
    v = out[o]
    print(o, v["childRelationships"], "| custom permissionable:", sum(1 for f in v["fields"] if f["custom"] and f["permissionable"]),
          [f["referenceTo"] for f in v["fields"] if f["name"] == "Marca__c"])
json.dump(out, open("describe.json", "w"), indent=1)
