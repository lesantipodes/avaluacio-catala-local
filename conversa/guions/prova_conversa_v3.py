#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROVA DE CONVERSA — COMPROVACIONS ENTRE LES DUES CANDIDATES (v3, 08/12/2026)
Després de la puntuació del 08/12, les candidates a veu del directe són el Muse Unsloth `low` (DFlash, historial amb
l'última traça) i el Qwen4 `high` amb un corrector millor. Aquest guió fa dues comprovacions:

  PART A  segona mostra de les sis converses per a F2 (Muse `low`, última traça) i F5 (Qwen4 `high`),
          per estrènyer els intervals. Mateixos paràmetres que la primera mostra.
  PART B  dos correctors nous sobre els 36 torns de F5 del 07/12 (no es regeneren):
            F10  Qwen3.8 amb MTP i AMB raonament
            F11  Muse Unsloth `low` amb DFlash
          Mateixa instrucció de correcció que F9 (Qwen3.8 amb MTP sense raonament).

Reaprofita prova_conversa_v1.py. Resultats a ~/resultats/prova_conversa_20261209_v3; no toca res anterior.

Ús a la Felícia:   python3 prova_conversa_v3.py            Verificació:   python3 prova_conversa_v3.py --check
Reprendible.
"""
import argparse, json, os, sys
import importlib.util
_s = importlib.util.spec_from_file_location("pc", os.path.expanduser("~/guions/prova_conversa_v1.py"))
pc = importlib.util.module_from_spec(_s); _s.loader.exec_module(pc)
ORIGEN = os.path.expanduser("~/resultats/prova_conversa_20261207/conversa_F5-qwen4-high.jsonl")
pc.OUTDIR = os.path.expanduser("~/resultats/prova_conversa_20261209_v3")
SRV = {s["id"]: s for s in pc.SERVIDORS}
def formula(sid, nom): return [f for f in SRV[sid]["formules"] if f["nom"] == nom][0]
F2 = formula("muse-unsloth-dflash", "F2-muse-dflash-low")
F5 = formula("qwen4-raonament", "F5-qwen4-high")
# (servidor, tasques): cada servidor es carrega una sola vegada
PLA = [
    ("qwen4-raonament",       [("conversa", "F5-qwen4-high-m2", F5, "cap")]),
    ("muse-unsloth-dflash",   [("conversa", "F2-muse-dflash-low-m2", F2, "ultima"),
                               ("corrector", "F11-corrector-muse-low", F2, None)]),
    ("qwen3.8-mtp-raonament", [("corrector", "F10-corrector-qwen3.8-raonament", {"samp": pc.Q38_SAMP, "extra": {}}, None)]),
]

def conversa(nom, f, mode):
    ja = pc.fets(nom); be = True
    for cid in sorted(pc.CONVERSES):
        if cid in ja:
            pc.log(f"{nom} {cid}: ja feta, la salto"); continue
        messages = [{"role": "system", "content": pc.SYSTEM}]
        for i, q in enumerate(pc.CONVERSES[cid]["torns"], 1):
            messages.append({"role": "user", "content": q}); reintent = 0
            try:
                r = pc.torn(messages, f["samp"], f["extra"])
                if not r["content"]:
                    reintent = 1; pc.log(f"{nom} {cid} T{i}: resposta buida (finish={r['finish_reason']}, traça {r['reasoning_words']}), un reintent")
                    r = pc.torn(messages, f["samp"], f["extra"])
            except Exception as e:
                pc.log(f"ERROR {nom} {cid} T{i}: {str(e)[:200]} (conversa abandonada)"); be = False; break
            r.update(formula=nom, conversa=cid, torn=i, pregunta=q, reintent=reintent, historial=mode)
            pc.desa(nom, r)
            if mode == "ultima":
                for x in messages: x.pop("reasoning_content", None)
            m = {"role": "assistant", "content": r["content"]}
            if mode in ("totes", "ultima") and r["reasoning"]: m["reasoning_content"] = r["reasoning"]
            messages.append(m)
            pc.log(f"{nom} {cid} T{i}: {r['words']} paraules · traça {r['reasoning_words']} · primera paraula {r['s_primera_paraula']} s · total {r['s_total']} s · {r['finish_reason']}")
    return be

def corrector(nom, f):
    fn = os.path.join(pc.OUTDIR, f"conversa_{nom}.jsonl")
    fets = {(r["conversa"], r["torn"]) for r in map(json.loads, open(fn, encoding="utf-8"))} if os.path.exists(fn) else set()
    be = True
    for o in sorted(map(json.loads, open(ORIGEN, encoding="utf-8")), key=lambda r: (r["conversa"], r["torn"])):
        if (o["conversa"], o["torn"]) in fets: continue
        try:
            r = pc.torn([{"role": "system", "content": pc.CORRECTOR}, {"role": "user", "content": o["content"]}], f["samp"], f["extra"])
            if not r["content"]:
                pc.log(f"{nom} {o['conversa']} T{o['torn']}: correcció buida (finish={r['finish_reason']}), un reintent")
                r = pc.torn([{"role": "system", "content": pc.CORRECTOR}, {"role": "user", "content": o["content"]}], f["samp"], f["extra"])
        except Exception as e:
            pc.log(f"ERROR {nom} {o['conversa']} T{o['torn']}: {str(e)[:200]}"); be = False; continue
        r.update(formula=nom, conversa=o["conversa"], torn=o["torn"], pregunta=o["pregunta"], original=o["content"],
                 s_generador_primera_paraula=o["s_primera_paraula"], s_generador_total=o["s_total"],
                 s_cadena_total=round(o["s_total"] + r["s_total"], 2), s_cadena_primera_paraula=round(o["s_total"] + (r["s_primera_paraula"] or 0), 2))
        pc.desa(nom, r)
        pc.log(f"{nom} {o['conversa']} T{o['torn']}: corregit · {o['words']} -> {r['words']} paraules · traça {r['reasoning_words']} · corrector {r['s_total']} s · cadena {r['s_cadena_total']} s · {r['finish_reason']}")
    return be

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true"); a = ap.parse_args()
    if a.check:
        ok = os.path.exists(ORIGEN) and sum(1 for _ in open(ORIGEN)) == 36
        print(("OK   " if ok else "FALTA") + f" origen dels correctors: {ORIGEN}")
        for sid, tasques in PLA:
            p = SRV[sid]["path"](); hi = bool(p) and os.path.exists(p); ok = ok and hi
            print(("OK   " if hi else "FALTA") + f" {sid}  ->  " + ", ".join(f"{t[1]} [{t[0]}]" for t in tasques))
        print("servidors vius: " + (pc.viu() or "cap"))
        print("2 converses senceres x 36 torns + 2 correctors x 36 torns = 144 crides")
        sys.exit(0 if ok and not pc.viu() else 1)
    if pc.viu(): sys.exit("Hi ha un llama-server viu: no faig res.")
    os.makedirs(pc.OUTDIR, exist_ok=True)
    pc.log("=== PROVA DE CONVERSA v3 (segona mostra i correctors) ===")
    incid = []
    for sid, tasques in PLA:
        try: p = pc.engega(SRV[sid])
        except Exception as e:
            pc.log(f"ERROR {e}"); incid.append(sid); continue
        try:
            for tipus, nom, f, mode in tasques:
                be = conversa(nom, f, mode) if tipus == "conversa" else corrector(nom, f)
                if not be: incid.append(nom)
        finally:
            pc.atura(p)
    pc.log("=== FI DE LA PROVA v3 === incidències: " + (", ".join(incid) if incid else "cap"))

if __name__ == "__main__":
    main()
