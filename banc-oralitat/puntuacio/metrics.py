# -*- coding: utf-8 -*-
"""Mètriques objectives del banc de català (protocol v3 §5.2)."""
import json, glob, re, statistics as st

CAT_MARK = re.compile(r"\b(que|això|però|és|són|amb|per|una|els|les|més|quan|també|així|doncs|perquè|és a dir|molt)\b", re.I)
ENG_MARK = re.compile(r"\b(the|and|that|with|user|should|answer|question|need|will|must|about|catalan)\b", re.I)

def trace_lang(t):
    if not t or len(t.strip()) < 20:
        return "absent"
    c = len(CAT_MARK.findall(t)); e = len(ENG_MARK.findall(t))
    if c > 2 * e: return "català"
    if e > 2 * c: return "anglès"
    return "mixta"

EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿]")
def format_flags(c):
    f = []
    if re.search(r"^\s*[-*•]\s+\S", c, re.M): f.append("llista")
    if re.search(r"^\s*\d+[.)]\s+\S", c, re.M): f.append("numeració")
    if "**" in c or re.search(r"(?<!\w)\*\w[^*\n]*\w\*(?!\w)", c): f.append("asteriscos")
    if re.search(r"^#{1,4}\s", c, re.M): f.append("títols")
    if EMOJI.search(c): f.append("emoji")
    return f

rows = []
for fn in sorted(glob.glob("results_*.jsonl")):
    for line in open(fn, encoding="utf-8"):
        r = json.loads(line)
        r["flags"] = format_flags(r["content"])
        r["tllengua"] = trace_lang(r["reasoning"])
        r["ttok"] = r["usage"].get("completion_tokens", 0)
        rows.append(r)

print(f"{'model':<18}{'n':>4}{'dins':>6}{'curt':>5}{'llarg':>6}{'màx':>6}{'formats':>8}{'traça(km%)':>16}{'tokens/resp':>12}{'s/resp':>8}")
for m in sorted({r["model"] for r in rows}):
    R = [r for r in rows if r["model"] == m]
    base = [r for r in R if r["block"] == "base"]
    dins = sum(100 <= r["words"] <= 180 for r in R)
    curt = sum(r["words"] < 100 for r in R)
    llarg = sum(r["words"] > 180 for r in R)
    wmax = max(r["words"] for r in R)
    fl = sum(bool(r["flags"]) for r in R)
    tl = {}
    for r in R:
        tl[r["tllengua"]] = tl.get(r["tllengua"], 0) + 1
    tls = ",".join(f"{k[:3]}{v}" for k, v in sorted(tl.items()))
    tok = st.mean(r["ttok"] for r in R)
    tps = st.mean(r["elapsed_s"] for r in R)
    print(f"{m:<18}{len(R):>4}{dins:>6}{curt:>5}{llarg:>6}{wmax:>6}{fl:>8}{tls:>16}{tok:>12.0f}{tps:>8.1f}")

# detall de fora de banda extrems i retries
print("\nMostres > 300 paraules:")
for r in rows:
    if r["words"] > 300:
        print(f"  {r['model']} {r['block']}/{r.get('variant') or 'base'}/{r['qid']}#{r['sample']}: {r['words']} paraules")
print("\nAmb marcadors de format:")
for r in rows:
    if r["flags"]:
        print(f"  {r['model']} {r['block']}/{r.get('variant') or 'base'}/{r['qid']}#{r['sample']}: {','.join(r['flags'])}")

json.dump(rows and None or None, open("/dev/null", "w"))
