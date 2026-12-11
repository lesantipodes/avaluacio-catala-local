#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROVA DE CONVERSA — REESCRIPTURA EN LLOC DE CORRECCIÓ (v4, 09/12/2026)
Resultat del 09/12: el Qwen4 `high` fa la millor conversa i la pitjor norma, i els correctors (instrucció: corregir
sense canviar el sentit) deixen intactes els mots inventats i els fragments aliens, perquè no poden saber què volia
dir el generador. Aquest guió prova una instrucció diferent: REESCRIURE el torn en català genuí conservant les idees.

Sobre els 36 torns de F5 (Qwen4 `high`) del 07/12, sense regenerar-los, amb el Muse Unsloth `low` (DFlash):
  F12  reescriptura, només amb el text del torn
  F13  reescriptura, amb la pregunta de l'interlocutor com a context
Reaprofita prova_conversa_v1.py. Resultats a ~/resultats/prova_conversa_20261209_v4; no toca res anterior.

Ús a la Felícia:   python3 prova_conversa_v4.py            Verificació:   python3 prova_conversa_v4.py --check
Reprendible.
"""
import argparse, json, os, sys, importlib.util
_s = importlib.util.spec_from_file_location("pc", os.path.expanduser("~/guions/prova_conversa_v1.py"))
pc = importlib.util.module_from_spec(_s); _s.loader.exec_module(pc)
ORIGEN = os.path.expanduser("~/resultats/prova_conversa_20261207/conversa_F5-qwen4-high.jsonl")
pc.OUTDIR = os.path.expanduser("~/resultats/prova_conversa_20261209_v4")
SRV = [s for s in pc.SERVIDORS if s["id"] == "muse-unsloth-dflash"][0]
F2 = [f for f in SRV["formules"] if f["nom"] == "F2-muse-dflash-low"][0]
REESCRIPTOR = (
    "Ets un escriptor de català. Rebràs un torn de conversa d'un personatge, la Felícia: una veu que pensa en veu alta davant de "
    "públic, que parla en femení i tracta de tu l'interlocutor. El torn té bones idees però està mal escrit: hi ha mots que no "
    "existeixen, formes verbals inventades, concordances trencades, calcs del castellà i de l'anglès, i a vegades fragments en "
    "altres llengües, caràcters estranys o trossos de codi. Reescriu-lo en català genuí, normatiu i contemporani, pensat per ser "
    "dit en veu alta.\n"
    "Conserva totes les idees, el seu ordre, les imatges, el to i la llargada aproximada (entre 100 i 180 paraules, o menys si "
    "l'original és més curt). No hi afegeixis idees ni en treguis. No expliquis ni comentis res.\n"
    "Quan un mot no existeixi o no s'entengui, posa-hi el mot català que el context demana; si no es pot deduir, refés la frase "
    "perquè digui el mateix sense aquest mot. Elimina qualsevol fragment que no sigui català. Un mot inventat només es pot "
    "conservar si el text el presenta expressament com a joc o com a invenció.\n"
    "Prosa oral contínua: cap llista, cap asterisc, cap títol. Torna només el torn reescrit.")
VARIANTS = [("F12-reescriptura-muse-low", False), ("F13-reescriptura-muse-low-context", True)]

def fes(nom, amb_context):
    fn = os.path.join(pc.OUTDIR, f"conversa_{nom}.jsonl")
    fets = {(r["conversa"], r["torn"]) for r in map(json.loads, open(fn, encoding="utf-8"))} if os.path.exists(fn) else set()
    be = True
    for o in sorted(map(json.loads, open(ORIGEN, encoding="utf-8")), key=lambda r: (r["conversa"], r["torn"])):
        if (o["conversa"], o["torn"]) in fets: continue
        user = (f"PREGUNTA DE L'INTERLOCUTOR (només com a context, no la responguis de nou):\n{o['pregunta']}\n\nTORN DE LA FELÍCIA QUE HAS DE REESCRIURE:\n{o['content']}"
                if amb_context else o["content"])
        msgs = [{"role": "system", "content": REESCRIPTOR}, {"role": "user", "content": user}]
        try:
            r = pc.torn(msgs, F2["samp"], F2["extra"])
            if not r["content"]:
                pc.log(f"{nom} {o['conversa']} T{o['torn']}: resposta buida (finish={r['finish_reason']}), un reintent")
                r = pc.torn(msgs, F2["samp"], F2["extra"])
        except Exception as e:
            pc.log(f"ERROR {nom} {o['conversa']} T{o['torn']}: {str(e)[:200]}"); be = False; continue
        r.update(formula=nom, conversa=o["conversa"], torn=o["torn"], pregunta=o["pregunta"], original=o["content"],
                 s_generador_primera_paraula=o["s_primera_paraula"], s_generador_total=o["s_total"],
                 s_cadena_total=round(o["s_total"] + r["s_total"], 2), s_cadena_primera_paraula=round(o["s_total"] + (r["s_primera_paraula"] or 0), 2))
        pc.desa(nom, r)
        pc.log(f"{nom} {o['conversa']} T{o['torn']}: {o['words']} -> {r['words']} paraules · traça {r['reasoning_words']} · reescriptor {r['s_total']} s · cadena {r['s_cadena_total']} s · {r['finish_reason']}")
    return be

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true"); a = ap.parse_args()
    if a.check:
        ok = os.path.exists(ORIGEN) and sum(1 for _ in open(ORIGEN)) == 36
        print(("OK   " if ok else "FALTA") + f" origen: {ORIGEN}")
        p = SRV["path"](); hi = bool(p) and os.path.exists(p); ok = ok and hi
        print(("OK   " if hi else "FALTA") + f" muse-unsloth-dflash  ->  " + ", ".join(v[0] for v in VARIANTS))
        print("servidors vius: " + (pc.viu() or "cap")); print(f"2 variants x 36 torns = 72 crides | instrucció: {len(REESCRIPTOR)} caràcters")
        sys.exit(0 if ok and not pc.viu() else 1)
    if pc.viu(): sys.exit("Hi ha un llama-server viu: no faig res.")
    os.makedirs(pc.OUTDIR, exist_ok=True)
    pc.log("=== PROVA DE CONVERSA v4 (reescriptura) ===")
    incid = []
    try: p = pc.engega(SRV)
    except Exception as e:
        pc.log(f"ERROR {e}"); sys.exit(1)
    try:
        for nom, ctx in VARIANTS:
            if not fes(nom, ctx): incid.append(nom)
    finally:
        pc.atura(p)
    pc.log("=== FI DE LA PROVA v4 === incidències: " + (", ".join(incid) if incid else "cap"))

if __name__ == "__main__":
    main()
