import sys, re, json, os
S = sys.argv[1]; sys.path.insert(0, S + "/scripts"); import locres
_, en = locres.read(S + "/ext/FFRS/Content/Localization/Game/en/Game.locres")
W = S + "/work"; os.makedirs(W + "/out", exist_ok=True)
cjk = lambda t: re.search(r"[぀-鿿]", t)

TERMS = [
    ["ST_CharaName", "ST_UnitName", "ST_MAP_NAME", "ST_Colosseum_MapName", "ST_VisionName", "ST_ArtifactName", "ST_ChapterTitle", "ST_UI_BuffDebuff", "ST_UI_Word"],
    ["ST_SkillName", "ST_PassiveSkillName", "ST_CommandSkillName", "ST_MasterSkillName", "ST_SkillFilterName"],
    ["ST_EquipmentName", "ST_ConsumablesName", "ST_ValuableName"],
]

# unique per (namespace, text); keep first occurrence order
units = {}  # (ns,text) -> id
items = []
for ns, k, _, t in en:
    if not t.strip() or cjk(t): continue
    key = (ns, t)
    if key in units: continue
    units[key] = len(items)
    items.append({"i": len(items), "ns": ns, "key": k, "en": t})
json.dump({"units": [[ns, t] for (ns, t) in units]}, open(W + "/units.json", "w", encoding="utf-8"), ensure_ascii=False)

by_ns = {}
for it in items: by_ns.setdefault(it["ns"], []).append(it)

def dump(name, lst):
    json.dump([{"i": x["i"], "key": x["ns"] + "/" + x["key"], "en": x["en"]} for x in lst],
              open(f"{W}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return sum(len(x["en"]) for x in lst)

done = set()
for n, group in enumerate(TERMS):
    lst = [x for ns in group for x in by_ns.get(ns, [])]
    print(f"terms{n+1}", len(lst), dump(f"terms{n+1}", lst)); done |= set(group)

LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 45000
rest = [ns for ns in by_ns if ns not in done]
batches, cur, size = [], [], 0
for ns in rest:
    for x in by_ns[ns]:
        c = len(x["en"])
        if cur and size + c > LIMIT and (cur[-1]["ns"] != ns or size > LIMIT * 0.6 or True):
            batches.append(cur); cur, size = [], 0
        cur.append(x); size += c
if cur: batches.append(cur)
for n, b in enumerate(batches, 1):
    print(f"b{n:02d}", len(b), dump(f"b{n:02d}", b))
print("total items", len(items))
