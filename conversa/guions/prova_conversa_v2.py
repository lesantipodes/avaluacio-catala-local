#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROVA DE CONVERSA — REPETICIÓ DE LES FÓRMULES AFECTADES (v2, 08/12/2026)
A la prova del 07/12 (v1), el Qwen3.6 i el Muse Glimmer deixaven de raonar a mig fer la conversa perquè
l'historial no duia la traça dels torns anteriors. Aquest guió repeteix F1, F2, F3 i F7 amb la traça a l'historial.
Mateixes converses, mateix personatge, mateixos paràmetres i mateix cronometratge que la v1 (que reaprofita).
Modes d'historial:  totes   = traça de tots els torns anteriors del personatge
                    ultima  = només la traça de l'últim torn anterior
                    cap     = sense traça (el de la v1)
Els resultats van a una carpeta nova; no toca els del 07/12.

Ús a la Felícia:   python3 prova_conversa_v2.py --muse totes --qwen36 ultima
Verificació:       python3 prova_conversa_v2.py --muse totes --qwen36 ultima --check
Comparació:        python3 prova_conversa_v2.py --muse totes --qwen36 ultima --formules F1-muse-dflash-high --sufix totes
Reprendible: una conversa acabada no es repeteix; una de mig feta es refà sencera.
"""
import argparse, importlib.util, json, os, sys
_s = importlib.util.spec_from_file_location("pc", os.path.expanduser("~/guions/prova_conversa_v1.py"))
pc = importlib.util.module_from_spec(_s); _s.loader.exec_module(pc)
pc.OUTDIR = os.path.expanduser("~/resultats/prova_conversa_20261208_v2")
PLA = [("muse-unsloth-dflash", ["F1-muse-dflash-high", "F2-muse-dflash-low"], "muse"),
       ("muse-meta-dflash", ["F3-muse-meta-dflash-high"], "muse"),
       ("qwen3.6-raonament", ["F7-qwen3.6-raonament"], "qwen36")]

def fes(f, mode, converses):
    nom = f["nom"]; ja = pc.fets(nom); be = True
    for cid in converses:
        if cid in ja:
            pc.log(f"{nom} {cid}: ja feta, la salto"); continue
        messages = [{"role": "system", "content": pc.SYSTEM}]
        for i, q in enumerate(pc.CONVERSES[cid]["torns"], 1):
            messages.append({"role": "user", "content": q})
            err = None; r = None; reintent = 0
            try:
                r = pc.torn(messages, f["samp"], f["extra"])
                if not r["content"]:
                    reintent = 1; pc.log(f"{nom} {cid} T{i}: resposta buida (finish={r['finish_reason']}, traça {r['reasoning_words']}), un reintent")
                    r = pc.torn(messages, f["samp"], f["extra"])
            except Exception as e:
                err = str(e)[:200]
            if err or r is None:
                pc.log(f"ERROR {nom} {cid} T{i}: {err} (conversa abandonada, passo a la següent)"); be = False; break
            r.update(formula=nom, conversa=cid, torn=i, pregunta=q, reintent=reintent, historial=mode)
            pc.desa(nom, r)
            if mode == "ultima":
                for x in messages: x.pop("reasoning_content", None)
            m = {"role": "assistant", "content": r["content"]}
            if mode in ("totes", "ultima") and r["reasoning"]: m["reasoning_content"] = r["reasoning"]
            messages.append(m)
            pc.log(f"{nom} {cid} T{i}: {r['words']} paraules · traça {r['reasoning_words']} · primera paraula {r['s_primera_paraula']} s · total {r['s_total']} s · prompt {r['usage'].get('prompt_tokens')} · {r['finish_reason']}")
    return be

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--muse", choices=["totes", "ultima", "cap"], required=True)
    ap.add_argument("--qwen36", choices=["totes", "ultima", "cap"], required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--formules", nargs="*", default=None)
    ap.add_argument("--sufix", default=None, help="carpeta de resultats a part: ~/resultats/prova_conversa_20261208_v2_<sufix>")
    a = ap.parse_args()
    if a.sufix: pc.OUTDIR += "_" + a.sufix
    mode = {"muse": a.muse, "qwen36": a.qwen36}
    converses = sorted(pc.CONVERSES)
    srv_per = {s["id"]: s for s in pc.SERVIDORS}
    if a.check:
        ok = True; n = 0
        for sid, noms, fam in PLA:
            p = srv_per[sid]["path"](); hi = bool(p) and os.path.exists(p); ok = ok and hi
            noms = [x for x in noms if not a.formules or x in a.formules]; n += len(noms)
            print(("OK   " if hi else "FALTA") + f" {sid} [historial: {mode[fam]}]  ->  {', '.join(noms)}")
        print("servidors vius: " + (pc.viu() or "cap"))
        print(f"{n} fórmules x {len(converses)} converses x 6 torns = {n*len(converses)*6} torns")
        sys.exit(0 if ok and not pc.viu() else 1)
    if pc.viu(): sys.exit("Hi ha un llama-server viu: no faig res.")
    os.makedirs(pc.OUTDIR, exist_ok=True)
    pc.log(f"=== PROVA DE CONVERSA v2 (repetició) === historial: Muse {a.muse}, Qwen3.6 {a.qwen36}")
    incid = []
    for sid, noms, fam in PLA:
        srv = srv_per[sid]
        fs = [f for f in srv["formules"] if f["nom"] in noms and (not a.formules or f["nom"] in a.formules)]
        if not fs: continue
        try: p = pc.engega(srv)
        except Exception as e:
            pc.log(f"ERROR {e}"); incid.append(sid); continue
        try:
            for f in fs:
                if not fes(f, mode[fam], converses): incid.append(f["nom"])
        finally:
            pc.atura(p)
    pc.log("=== FI DE LA PROVA v2 === incidències: " + (", ".join(incid) if incid else "cap"))

if __name__ == "__main__":
    main()
