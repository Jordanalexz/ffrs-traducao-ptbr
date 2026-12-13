"""Heuristic QA over all batches: truncation, untranslated, english leftovers."""
import sys, json, glob, re, collections
sys.stdout.reconfigure(encoding="utf-8")
W = sys.argv[1]
src = {}
for f in glob.glob(W + "/b*.json") + glob.glob(W + "/terms*.json"):
    for x in json.load(open(f, encoding="utf-8")): src[str(x["i"])] = x
tr = {}
for f in glob.glob(W + "/out/*.part*.json"): tr.update(json.load(open(f, encoding="utf-8")))
EN = re.compile(r"\b(the|and|you|your|with|that|this|have|what|from|will|there|they|is|are|was)\b", re.I)
short, same, eng = [], [], []
for i, x in src.items():
    if i not in tr: continue
    en, pt = x["en"], tr[i]
    if len(en) > 60 and len(pt) < 0.55 * len(en): short.append((i, x["key"], len(en), len(pt)))
    if len(en) > 25 and pt == en and " " in en: same.append((i, x["key"], en[:70]))
    words = re.sub(r"<[^>]*>|\{[^}]*\}", "", pt)
    if len(EN.findall(words)) >= 3: eng.append((i, x["key"], pt[:90]))
print(f"traduzidos {len(tr)} / {len(src)}")
print(f"\nPOSSIVELMENTE CORTADOS ({len(short)}):"); [print(" ", s) for s in short[:40]]
print(f"\nIGUAIS AO INGLÊS ({len(same)}):"); [print(" ", s) for s in same[:40]]
print(f"\nCOM PALAVRAS EM INGLÊS ({len(eng)}):"); [print(" ", s) for s in eng[:40]]
