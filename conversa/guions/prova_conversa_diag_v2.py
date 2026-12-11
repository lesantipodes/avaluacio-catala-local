#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DIAGNÒSTIC DE LA PROVA DE CONVERSA (v2, 08/12/2026)
Observació: a la prova del 07/12, el Qwen3.6 i el Muse Glimmer deixen de fer traça de raonament a partir del
segon o tercer torn; el Qwen3.8 i el Qwen4 en fan a tots els torns. A la prova, l'historial que rep el model
conté les respostes anteriors SENSE la traça.
Resultat del diagnòstic v1: amb la traça de TOTS els torns anteriors a l'historial, el model raona a cada torn,
però l'historial creix uns 2.000 tokens per torn i en una conversa de sis torns pot superar el context.
Hipòtesi que es comprova ara: n'hi ha prou de conservar la traça de l'ÚLTIM torn del personatge (historial acotat).
Una variant per model, converses C1 i C5, sis torns:
  V3  historial amb la traça només de l'últim torn anterior del personatge
Reaprofita prova_conversa_v1.py (servidors, converses, cronometratge). No toca els resultats del 07/12.

Ús a la Felícia:   python3 prova_conversa_diag_v2.py
Verificació:       python3 prova_conversa_diag_v2.py --check
"""
import importlib.util, json, os, sys
_s = importlib.util.spec_from_file_location("pc", os.path.expanduser("~/guions/prova_conversa_v1.py"))
pc = importlib.util.module_from_spec(_s); _s.loader.exec_module(pc)
pc.OUTDIR = os.path.expanduser("~/resultats/prova_conversa_diag2_20261208")
CONV = ["C1", "C5"]
MODELS = [("qwen3.6-raonament", "F7-qwen3.6-raonament"), ("muse-unsloth-dflash", "F1-muse-dflash-high")]
VARIANTS = [("V3-nomes-ultima-traca", {})]

def troba(sid, fnom):
    srv = [s for s in pc.SERVIDORS if s["id"] == sid][0]
    return srv, [f for f in srv["formules"] if f["nom"] == fnom][0]

def main():
    if "--check" in sys.argv:
        ok = True
        for sid, fnom in MODELS:
            srv, f = troba(sid, fnom); p = srv["path"](); hi = bool(p) and os.path.exists(p); ok = ok and hi
            print(("OK   " if hi else "FALTA") + f" {sid}: {p}")
        print("servidors vius: " + (pc.viu() or "cap"))
        print(f"{len(MODELS)} models x {len(VARIANTS)} variants x {len(CONV)} converses x 6 torns = {len(MODELS)*len(VARIANTS)*len(CONV)*6} torns")
        sys.exit(0 if ok and not pc.viu() else 1)
    if pc.viu(): sys.exit("Hi ha un llama-server viu: no faig res.")
    os.makedirs(pc.OUTDIR, exist_ok=True)
    pc.log("=== DIAGNÒSTIC DE RAONAMENT EN CONVERSA v2 ===")
    incid = []
    for sid, fnom in MODELS:
        srv, f = troba(sid, fnom)
        try: p = pc.engega(srv)
        except Exception as e:
            pc.log(f"ERROR {e}"); incid.append(sid); continue
        try:
            for vnom, kw in VARIANTS:
                extra = json.loads(json.dumps(f["extra"]))
                if kw: extra.setdefault("chat_template_kwargs", {}).update(kw)
                for cid in CONV:
                    messages = [{"role": "system", "content": pc.SYSTEM}]
                    for i, q in enumerate(pc.CONVERSES[cid]["torns"], 1):
                        messages.append({"role": "user", "content": q})
                        try:
                            r = pc.torn(messages, f["samp"], extra)
                        except Exception as e:
                            pc.log(f"ERROR {fnom} {vnom} {cid} T{i}: {str(e)[:200]}"); incid.append(f"{fnom}/{vnom}/{cid}"); break
                        r.update(formula=fnom, variant=vnom, conversa=cid, torn=i, pregunta=q)
                        with open(os.path.join(pc.OUTDIR, "diag.jsonl"), "a", encoding="utf-8") as g:
                            g.write(json.dumps(r, ensure_ascii=False) + "\n")
                        for x in messages: x.pop("reasoning_content", None)      # només es conserva l'última traça
                        m = {"role": "assistant", "content": r["content"]}
                        if r["reasoning"]: m["reasoning_content"] = r["reasoning"]
                        messages.append(m)
                        pc.log(f"{fnom} {vnom} {cid} T{i}: {r['words']} paraules · traça {r['reasoning_words']} · primera paraula {r['s_primera_paraula']} s · total {r['s_total']} s · prompt {r['usage'].get('prompt_tokens')} · {r['finish_reason']}")
        finally:
            pc.atura(p)
    pc.log("=== FI DEL DIAGNÒSTIC === incidències: " + (", ".join(incid) if incid else "cap"))

if __name__ == "__main__":
    main()
