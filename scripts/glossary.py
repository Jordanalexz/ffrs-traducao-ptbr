"""Build GLOSSARIO.md: decisions + en->pt term pairs that appear in the remaining batches."""
import sys, json, glob, re
sys.stdout.reconfigure(encoding="utf-8")
W = sys.argv[1]
tr = {}
for f in glob.glob(W + "/out/terms*.part*.json"):
    tr.update({int(k): v for k, v in json.load(open(f, encoding="utf-8")).items()})
terms = [x for n in (1, 2, 3) for x in json.load(open(f"{W}/terms{n}.json", encoding="utf-8"))]
corpus = "\n".join(x["en"] for f in sorted(glob.glob(W + "/b*.json")) for x in json.load(open(f, encoding="utf-8")))
pairs = {}
for x in terms:
    k, en = x["key"], x["en"]
    if re.search(r"_(sg|pl|det_sg|det_pl)$", k) or x["i"] not in tr: continue
    if len(en) < 3 or len(en) > 40 or "{" in en or "<" in en: continue
    if en in pairs: continue
    if re.search(r"(?<![A-Za-z])" + re.escape(en) + r"(?![a-z])", corpus):
        pairs[en] = tr[x["i"]]
out = ["# GLOSSÁRIO OBRIGATÓRIO — Final Fantasy Resonance PT-BR", "",
       "Use exatamente estas traduções quando o termo aparecer no texto (nomes de habilidades, itens, locais, inimigos, títulos).", ""]
for f in sorted(glob.glob(W + "/out/terms*.decisoes.md")):
    out += [open(f, encoding="utf-8").read(), ""]
out += ["## Tabela de termos (English → Português)", ""]
out += [f"- {e} → {p}" for e, p in sorted(pairs.items(), key=lambda kv: kv[0].lower())]
open(W + "/GLOSSARIO.md", "w", encoding="utf-8").write("\n".join(out))
print(len(pairs), "termos no glossário")
