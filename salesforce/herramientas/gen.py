"""Genera el PermissionSet NUGO_Middleware desde describe.json (salida de describe.py).
Uso: python gen.py  (desde cualquier carpeta)."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
os.chdir(AQUI)
SALIDA = os.path.join(AQUI, "..", "force-app", "main", "default", "permissionsets")
D = json.load(open("describe.json"))
OBJ = {  # objeto: (read, create, edit, delete, viewAll)
    "Account": (1,1,1,0,1), "Order": (1,1,1,1,1), "Lead": (1,1,1,0,1), "Case": (1,1,0,0,1),
    "Product2": (1,0,0,0,0), "Pricebook2": (1,0,0,0,0), "Modulo__c": (1,0,0,0,0), "Marca__c": (1,0,0,0,0),
    "Promocion__c": (1,0,0,0,0), "Promocion_lista_precios__c": (1,0,0,0,0), "PromoAccion__c": (1,0,0,0,0), "PromoCondicion__c": (1,0,0,0,0)}
USADOS = set(open("usados.txt").read().split())
SKIP = set(open("skip.txt").read().split()) if os.path.exists("skip.txt") else set()
EDITA = {"Account", "Order", "OrderItem", "Lead", "Event", "Case"}
b = lambda v: "true" if v else "false"
x = ['<?xml version="1.0" encoding="UTF-8"?>', '<PermissionSet xmlns="http://soap.sforce.com/2006/04/metadata">',
     '    <description>Permisos del usuario de integración del NUGO Standard Middleware (sandbox).</description>']
for o in sorted(D):
    for f in sorted(D[o]["fields"], key=lambda f: f["name"]):
        if not f["permissionable"] or f["name"].count("__") > 1 or f["name"] in SKIP or not (f["custom"] or f["name"] in USADOS): continue
        ed = o in EDITA and f["updateable"] and not f["calculated"]
        x += ["    <fieldPermissions>", f"        <editable>{b(ed)}</editable>", f"        <field>{o}.{f['name']}</field>", "        <readable>true</readable>", "    </fieldPermissions>"]
x += ["    <hasActivationRequired>false</hasActivationRequired>", "    <label>NUGO Middleware</label>"]
for o, (r, c, e, d, va) in sorted(OBJ.items()):
    x += ["    <objectPermissions>", f"        <allowCreate>{b(c)}</allowCreate>", f"        <allowDelete>{b(d)}</allowDelete>", f"        <allowEdit>{b(e)}</allowEdit>",
          f"        <allowRead>{b(r)}</allowRead>", f"        <modifyAllRecords>false</modifyAllRecords>", f"        <object>{o}</object>", f"        <viewAllRecords>{b(va)}</viewAllRecords>", "    </objectPermissions>"]
x += ["    <recordTypeVisibilities>", "        <recordType>Case.Solicitud_NUGO</recordType>", "        <visible>true</visible>", "    </recordTypeVisibilities>"]
x += ["    <userPermissions>", "        <enabled>true</enabled>", "        <name>ActivateOrder</name>", "    </userPermissions>", "    <userPermissions>", "        <enabled>true</enabled>", "        <name>EditEvent</name>", "    </userPermissions>", "    <userPermissions>", "        <enabled>true</enabled>", "        <name>EditTask</name>", "    </userPermissions>", "    <userPermissions>", "        <enabled>true</enabled>", "        <name>ActivitiesAccess</name>", "    </userPermissions>", "</PermissionSet>"]
os.makedirs(SALIDA, exist_ok=True)
open(os.path.join(SALIDA, "NUGO_Middleware.permissionset-meta.xml"), "w", encoding="utf-8").write("\n".join(x) + "\n")
print("fieldPermissions:", sum(1 for l in x if l.strip() == "<fieldPermissions>"))
