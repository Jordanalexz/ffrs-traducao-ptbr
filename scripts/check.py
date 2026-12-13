"""Validate a batch translation.  usage: python -I check.py <work_dir> <batch>   (e.g. b05, terms1)"""
import sys, json, glob, re, collections
sys.stdout.reconfigure(encoding="utf-8")
W, B = sys.argv[1], sys.argv[2]
src = json.load(open(f"{W}/{B}.json", encoding="utf-8"))
out = {}
for f in sorted(glob.glob(f"{W}/out/{B}.part*.json")):
    try:
        out.update(json.load(open(f, encoding="utf-8")))
    except Exception as e:
        print(f"ERRO JSON em {f}: {e}")
TOK = re.compile(r"<[^>]*>|\{[^}]*\}")
errs = []
for x in src:
    i, en = str(x["i"]), x["en"]
    if i not in out: errs.append(f"[{i}] FALTANDO  ({x['key']})"); continue
    pt = out[i]
    if not isinstance(pt, str) or (en.strip() and not pt.strip()):
        errs.append(f"[{i}] VAZIO"); continue
    a, b = collections.Counter(TOK.findall(en)), collections.Counter(TOK.findall(pt))
    if a != b: errs.append(f"[{i}] TAGS/VARIÁVEIS diferentes: esperado {dict(a)} obtido {dict(b)}")
    for nl in ("\r\n",):
        if en.count(nl) != pt.count(nl): errs.append(f"[{i}] QUEBRAS \\r\\n: esperado {en.count(nl)} obtido {pt.count(nl)}")
    if en.count("\n") != pt.count("\n"): errs.append(f"[{i}] QUEBRAS \\n: esperado {en.count(chr(10))} obtido {pt.count(chr(10))}")
extra = set(out) - {str(x["i"]) for x in src}
if extra: errs.append(f"ids extras que não pertencem ao lote: {sorted(extra)[:10]}")
print(f"{B}: {len(src)} itens, {len(out)} traduzidos, {len(errs)} problemas")
for e in errs[:60]: print(" ", e)
sys.exit(1 if errs else 0)
