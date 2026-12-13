"""Merge translations into Game.locres. usage: python -I build.py <scratch> <out_locres>"""
import sys, json, glob, re
sys.stdout.reconfigure(encoding="utf-8")
S, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, S + "/scripts"); import locres
W = S + "/work"
ver, en = locres.read(S + "/ext/FFRS/Content/Localization/Game/en/Game.locres")
units = {(ns, t): i for i, (ns, t) in enumerate(json.load(open(W + "/units.json", encoding="utf-8"))["units"])}
tr = {}
for f in glob.glob(W + "/out/*.part*.json"):
    for k, v in json.load(open(f, encoding="utf-8")).items(): tr[int(k)] = v
done = miss = 0
for row in en:
    i = units.get((row[0], row[3]))
    if i is None: continue
    if i in tr: row[3] = tr[i]; done += 1
    else: miss += 1
for row in en:
    if row[0] == "ST_UI_Language" and row[1] == "English": row[3] = "Português (Brasil)"
locres.write(OUT, en, ver)
print(f"traduzidas {done} entradas, faltando {miss}, total {len(en)}")
