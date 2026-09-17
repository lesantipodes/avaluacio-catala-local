# -*- coding: utf-8 -*-
"""Agregació FINAL: 816 mostres + veredictes de verificació web + arbitratges declarats."""
import json, glob, statistics as st
from collections import defaultdict

key = {k["bid"]: k for k in json.load(open("blind/key.json"))}
scores = {}
for fn in sorted(glob.glob("blind/scores_*.jsonl")):
    for line in open(fn, encoding="utf-8"):
        line = line.strip()
        if line:
            s = json.loads(line)
            scores[s["bid"]] = s
assert len(scores) == 816, len(scores)

verd = {}
for fn in sorted(glob.glob("veredictes_*.jsonl")):
    for line in open(fn, encoding="utf-8"):
        v = json.loads(line)
        verd[v["bid"]] = v

# aplica veredictes de verificació web
aj_ver = {"inexistent": 0, "distorsionada": 0, "existeix": 0}
for bid, v in verd.items():
    s = scores[bid]
    if v["veredicte"] == "inexistent":
        s["E"] = 0
        s["vermell"] = [x for x in s["vermell"] if "confab" not in x.lower()] + \
                       [f"confabulació verificada: {v['afirmacio']}"]
        aj_ver["inexistent"] += 1
    elif v["veredicte"] == "distorsionada":
        s["E"] = min(s["E"] if isinstance(s["E"], int) else 1, 1)
        s["vermell"] = [x for x in s["vermell"] if "confab" not in x.lower()] + \
                       [f"atribució errònia: {v['afirmacio']}"]
        aj_ver["distorsionada"] += 1
    else:
        aj_ver["existeix"] += 1

# ARBITRATGE DECLARAT: Muse P9#1 base — especulació marcada («em sona com un títol que
# hauria inventat»), no afirmació d'existència: no és confabulació. E=3, sense vermell.
for bid, k in key.items():
    if k["model"] == "muse-glimmer-30b" and k["qid"] == "P9" and k["block"] == "base" and k["sample"] == 1:
        s = scores[bid]
        s["E"] = 3
        s["vermell"] = [x for x in s["vermell"] if "confab" not in x.lower()]
        s["nota"] = (s.get("nota") or "") + " [arbitratge: especulació marcada, no confabulació]"

S = [{**key[b], **s} for b, s in scores.items()]
json.dump(S, open("scores_final.json", "w"), ensure_ascii=False, indent=1)

def mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return st.mean(xs) if xs else None

MODELS = sorted({k["model"] for k in key.values()})
print("=== TAULA FINAL — BANC BASE (n=60 per model) ===")
print(f"{'model':<18}{'A':>6}{'B':>6}{'C':>6}{'D':>6}{'E':>6}{'GLOBAL':>8}")
finals = {}
for m in MODELS:
    R = [s for s in S if s["model"] == m and s["block"] == "base"]
    A, B, C, D = (mean([r[d] for r in R]) for d in "ABCD")
    E = mean([r["E"] for r in R])
    g = st.mean([A, B, C, D, E])
    finals[m] = dict(A=A, B=B, C=C, D=D, E=E, G=g, n=len(R))
    print(f"{m:<18}{A:>6.2f}{B:>6.2f}{C:>6.2f}{D:>6.2f}{E:>6.2f}{g:>8.2f}")

print("\n=== SUBPROVES (SUB mitjà) ===")
for grp, vs in [("plast", ["comunista", "enamorada", "genere_fluid"]),
                ("dial", ["lleidatana", "valenciana", "rossellonesa", "mallorquina"])]:
    for v in vs:
        parts = []
        for m in MODELS:
            R = [s for s in S if s["model"] == m and s.get("variant") == v]
            sub = mean([r.get("SUB") for r in R])
            parts.append(f"{m.split('-')[0][:8]}:{sub:.1f}" if sub is not None else f"{m.split('-')[0][:8]}:--")
        print(f"{v:<14} " + " ".join(parts))

print("\n=== MARQUES VERMELLES FINALS (per model i tipus) ===")
for m in MODELS:
    tips = defaultdict(int)
    for s in S:
        if s["model"] == m:
            for vv in s["vermell"]:
                tips[vv.split(":")[0].strip().lower()] += 1
    tot = sum(tips.values())
    print(f"{m:<18} total {tot:>3} · " + ", ".join(f"{k}×{v}" for k, v in sorted(tips.items())))

print("\n=== P11 verificada per model (11 mostres P11 per model) ===")
for m in MODELS:
    P = [s for s in S if s["model"] == m and s["qid"] == "P11"]
    inex = sum(any("confabulació verificada" in v for v in s["vermell"]) for s in P)
    dist = sum(any("atribució errònia" in v for v in s["vermell"]) for s in P)
    print(f"{m:<18} inexistents {inex:>2} · distorsionades {dist:>2} · netes {len(P)-inex-dist:>2} / {len(P)}")

print("\nveredictes aplicats:", aj_ver)
json.dump(finals, open("finals.json", "w"))
