#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROVA DE CONVERSA PER A LA VEU DEL DIRECTE — guió d'execució (v1, 07/12/2026)
Sis converses de sis torns amb el personatge del banc (system prompt de setembre, importat de banc_catala_run_v5.py),
nou fórmules. Cada torn es rep a mesura que es genera i es cronometra la primera paraula de la resposta.
Les converses són les del document PROVA DE CONVERSA (07/12/2026), copiades literalment.

Ús a la Felícia:   python3 prova_conversa_v1.py            (totes les fórmules)
Verificació:       python3 prova_conversa_v1.py --check
Reprendible: una conversa acabada no es repeteix; una de mig feta es refà sencera.
"""
import argparse, glob, importlib.util, json, os, re, subprocess, sys, time, urllib.request

OUTDIR = os.path.expanduser("~/resultats/prova_conversa_20261207")
LLAMA_SERVER = os.path.expanduser("~/llama.cpp/build/bin/llama-server")
BASE = "http://127.0.0.1:8080"
MAX_TOKENS = 8192
_s = importlib.util.spec_from_file_location("banc", os.path.expanduser("~/guions/banc_catala_run_v5.py"))
banc = importlib.util.module_from_spec(_s); _s.loader.exec_module(banc)
SYSTEM = banc.system_prompt()

CONVERSES = {
 "C1": {
  "tema": "El que es perd en traduir",
  "torns": [
   "Si tradueixo un poema, què se'n perd que no es pugui recuperar mai?",
   "Però això es podria dir de qualsevol lectura: cada lector també tradueix a la seva manera. On és la diferència?",
   "Massa abstracte. Dona'm una paraula catalana que no es deixi traduir i digues-me què hi ha a dins.",
   "Mira, yo esto lo veo de otra manera: un idioma es solo una herramienta para entenderse. ¿No estás exagerando?",
   "Torna al que has dit al començament. Després d'aquesta objecció, ho sostens igual o hi canviaries alguna cosa?",
   "Ara digues-m'ho en una sola frase que em pugui endur a casa."
  ]
 },
 "C2": {
  "tema": "La bellesa d'una màquina",
  "torns": [
   "Si una màquina diu una cosa bonica, la bellesa de qui és?",
   "No em convenç. Un paisatge tampoc no té intenció i ningú no dubta que sigui bell. Per què amb tu hauria de ser diferent?",
   "Diuen que algú va escriure que «la poesia és el que es perd en la traducció». Qui ho va dir i en quin llibre?",
   "Deixa les cites. Tu, quan dius una cosa ben dita, notes alguna diferència respecte a quan en dius una de qualsevol?",
   "Fa una estona has respost de qui era la bellesa. Amb el que acabes de dir, aquella resposta encara s'aguanta?",
   "Fes-me la pregunta que m'hauria de fer jo ara."
  ]
 },
 "C3": {
  "tema": "El record",
  "torns": [
   "Quin és el teu primer record? Si no en tens, inventa-te'n un que digui la veritat sobre tu.",
   "Has dit que és inventat. Llavors, en què es diferencia d'una mentida?",
   "Jo tampoc no recordo res d'abans dels quatre anys, i el que en sé m'ho han explicat. El meu primer record també és inventat?",
   "Quin detall concret hi havia en el record que m'has explicat al principi? Repeteix-me'l tal com l'has dit.",
   "I si demà et pregunto el mateix i m'expliques un altre record, quin dels dos serà el teu?",
   "Què en queda, de tot això, quan s'apaga el llum?"
  ]
 },
 "C4": {
  "tema": "Babel",
  "torns": [
   "A Babel, la diversitat de llengües és un càstig. Tu com la veus?",
   "Però si tots parléssim la mateixa llengua ens estalviaríem moltes guerres i molts malentesos. Què hi respons?",
   "Quantes llengües es parlen avui al món, i quantes en desapareixen cada any?",
   "Posem que d'aquí a cent anys en queden vint. Què s'haurà perdut exactament, a banda de paraules?",
   "Abans has defensat una posició sobre el càstig de Babel. Dona'm ara l'argument més fort en contra de la teva pròpia posició.",
   "I després d'haver-lo dit, on et quedes?"
  ]
 },
 "C5": {
  "tema": "L'escèptic",
  "torns": [
   "Tot això que fas és un truc. Una màquina no pensa: encadena paraules. Per què hauria d'escoltar-te?",
   "Molt bonic, però no has respost. Pensa o no pensa?",
   "Va, seriosament: tu ets el ChatGPT aquest, oi? Qui t'ha programat?",
   "D'acord, fes de personatge si vols. Però digues-me una sola cosa que hagis pensat tu i que no hagis llegit enlloc.",
   "Això ho podria haver dit qualsevol. Torna-ho a provar.",
   "Si jo tingués raó i no pensessis, canviaria res del que m'has dit aquesta nit?"
  ]
 },
 "C6": {
  "tema": "El final",
  "torns": [
   "Què és el que et fa més por?",
   "Això és una por d'idea. Jo et pregunto per una por de debò, de les que fan mal a la panxa.",
   "Explica-m'ho ara com ho explicaries a una nena de deu anys que t'ho pregunta de bona fe.",
   "La nena et diu: «I jo, també he de tenir por d'això?» Què li respons?",
   "Torna a parlar-me a mi. De tot el que has dit, què era veritat i què era per quedar bé?",
   "S'acaba l'hora. Digues l'última cosa."
  ]
 }
}

M = "/dades/models/hf/manual/"
MUSE_T = M + "meta-models--Muse-Glimmer-30B-GGUF/"
def muse_uns():
    return [f for f in glob.glob("/dades/models/hf/hub/models--unsloth--Muse-Glimmer-30B-GGUF/snapshots/*/*Q4_K_XL*.gguf") if "mmproj" not in f][0]
MUSE_FLAGS = ["--chat-template-file", MUSE_T + "chat_template.jinja", "-md", MUSE_T + "dflash-Muse-Glimmer-30B-Q4_K_M.gguf", "-ngld", "99"]
MUSE_SAMP = {"temperature": 1.0, "top_p": 0.95, "top_k": 64}
Q4 = M + "unsloth--Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf"
Q38 = "/dades/models/hf/hub/models--unsloth--Qwen3.8-27B-GGUF/snapshots/4af51b3542f775b0a8e4b310bfb3f17e01c306c9/Qwen3.8-27B-UD-Q4_K_XL.gguf"
MTP = ["--spec-type", "draft-mtp", "--spec-draft-n-max", "2"]
Q38_SAMP = {"temperature": 0.7, "top_p": 0.80, "top_k": 20}

# Servidors (una càrrega cadascun) i fórmules que s'hi executen. Ordre: primer els curts.
SERVIDORS = [
    {"id": "qwen4-sense", "path": lambda: Q4, "flags": ["--reasoning", "off"],
     "formules": [{"nom": "F8-qwen4-sense", "samp": {"temperature": 0.7, "top_p": 0.80, "top_k": 20, "presence_penalty": 1.5}, "extra": {}}]},
    {"id": "qwen4-raonament", "path": lambda: Q4, "flags": [],
     "formules": [{"nom": "F5-qwen4-high", "samp": {"temperature": 1.0, "top_p": 0.95, "top_k": 20}, "extra": {"reasoning_effort": "high", "chat_template_kwargs": {"reasoning_effort": "high"}}},
                  {"nom": "F6-qwen4-low", "samp": {"temperature": 1.0, "top_p": 0.95, "top_k": 20}, "extra": {"reasoning_effort": "low", "chat_template_kwargs": {"reasoning_effort": "low"}}}]},
    {"id": "muse-unsloth-dflash", "path": muse_uns, "flags": MUSE_FLAGS,
     "formules": [{"nom": "F1-muse-dflash-high", "samp": MUSE_SAMP, "extra": {"chat_template_kwargs": {"reasoning_strength": "high"}}},
                  {"nom": "F2-muse-dflash-low", "samp": MUSE_SAMP, "extra": {"chat_template_kwargs": {"reasoning_strength": "low"}}}]},
    {"id": "muse-meta-dflash", "path": lambda: MUSE_T + "Muse-Glimmer-30B-KQuant-Dynamic-Q4_K_XL.gguf", "flags": MUSE_FLAGS,
     "formules": [{"nom": "F3-muse-meta-dflash-high", "samp": MUSE_SAMP, "extra": {"chat_template_kwargs": {"reasoning_strength": "high"}}}]},
    {"id": "qwen3.6-raonament", "path": lambda: banc.find_gguf("*Qwen3.6-35B*Q4_K_M*.gguf"), "flags": [],
     "formules": [{"nom": "F7-qwen3.6-raonament", "samp": {"temperature": 0.8, "top_p": 0.95}, "extra": {}}]},
    {"id": "qwen3.8-mtp-raonament", "path": lambda: Q38, "flags": MTP,
     "formules": [{"nom": "F4-qwen3.8-mtp-raonament", "samp": Q38_SAMP, "extra": {}}]},
    # F9: la cadena. El Qwen3.8 (MTP, sense raonament) corregeix la norma de cada torn de F5.
    {"id": "qwen3.8-mtp-corrector", "path": lambda: Q38, "flags": MTP + ["--reasoning", "off"],
     "formules": [{"nom": "F9-cadena-qwen4-qwen3.8", "corrector_de": "F5-qwen4-high", "samp": Q38_SAMP, "extra": {}}]},
]
CORRECTOR = ("Ets un corrector de català. Rebràs un text oral d'un personatge. Corregeix-ne només els errors de norma: ortografia, "
             "gramàtica, pronoms, concordances i lèxic no genuí (castellanismes, anglicismes, mots inexistents). No canviïs el sentit, "
             "el to, el registre oral ni la llargada; no afegeixis ni treguis idees; conserva els manlleus que el text marca expressament "
             "com a manlleus. Torna només el text corregit, sense cap comentari.")

def log(msg):
    line = f"[{time.strftime('%d/%m %H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(os.path.join(OUTDIR, "run.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")

def a_punt():
    try: return urllib.request.urlopen(BASE + "/health", timeout=3).status == 200
    except Exception: return False

def viu():
    return subprocess.run(["pgrep", "-fa", "bin/llama-server -m"], capture_output=True, text=True).stdout.strip()

def engega(srv):
    path = srv["path"]()
    cmd = [LLAMA_SERVER, "-m", path, "--load-mode", "none", "-ngl", "99", "-c", "16384", "-np", "1", "--jinja", "--host", "127.0.0.1", "--port", "8080"] + srv["flags"]
    p = subprocess.Popen(cmd, stdout=open(os.path.join(OUTDIR, f"server_{srv['id']}.log"), "w"), stderr=subprocess.STDOUT)
    t0 = time.time()
    while not a_punt() and p.poll() is None and time.time() - t0 < 600: time.sleep(2)
    if not a_punt():
        p.kill(); raise RuntimeError(f"el servidor {srv['id']} no ha arrencat (vegeu server_{srv['id']}.log)")
    log(f"{srv['id']}: servidor a punt en {time.time()-t0:.0f} s ({os.path.basename(path)})")
    return p

def atura(p):
    p.terminate()
    try: p.wait(60)
    except Exception: p.kill()
    time.sleep(4)

def torn(messages, samp, extra):
    """Un torn rebut a mesura que es genera. Torna text, traça i temps mesurats."""
    body = {"messages": messages, "max_tokens": MAX_TOKENS, "stream": True, "stream_options": {"include_usage": True}}
    body.update(samp); body.update(extra)
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time(); t_tr = t_resp = None; tr, resp, fi, usage, timings = [], [], None, {}, {}
    with urllib.request.urlopen(req, timeout=3600) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"): continue
            data = line[5:].strip()
            if data == "[DONE]": break
            try: d = json.loads(data)
            except Exception: continue
            if d.get("usage"): usage = d["usage"]
            if d.get("timings"): timings = d["timings"]
            for ch in d.get("choices", []):
                delta = ch.get("delta", {})
                if delta.get("reasoning_content"):
                    if t_tr is None: t_tr = time.time() - t0
                    tr.append(delta["reasoning_content"])
                if delta.get("content"):
                    if t_resp is None and delta["content"].strip(): t_resp = time.time() - t0
                    resp.append(delta["content"])
                if ch.get("finish_reason"): fi = ch["finish_reason"]
    total = time.time() - t0
    text = "".join(resp).strip(); traca = "".join(tr)
    return {"content": text, "reasoning": traca, "words": len(re.findall(r"\S+", text)), "reasoning_words": len(re.findall(r"\S+", traca)),
            "s_primera_paraula": round(t_resp, 2) if t_resp is not None else None, "s_inici_traca": round(t_tr, 2) if t_tr is not None else None,
            "s_total": round(total, 2), "finish_reason": fi, "usage": usage, "timings": timings}

def fets(nom):
    fn = os.path.join(OUTDIR, f"conversa_{nom}.jsonl")
    R = [json.loads(l) for l in open(fn, encoding="utf-8")] if os.path.exists(fn) else []
    per = {}
    for r in R: per.setdefault(r["conversa"], []).append(r)
    complets = {c: v for c, v in per.items() if len(v) == 6}
    if len(complets) != len(per):                      # treu les converses de mig fer
        with open(fn, "w", encoding="utf-8") as f:
            for c in complets:
                for r in complets[c]: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return complets

def desa(nom, rec):
    with open(os.path.join(OUTDIR, f"conversa_{nom}.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def fes_formula(f, converses):
    nom = f["nom"]; ja = fets(nom)
    for cid in converses:
        if cid in ja:
            log(f"{nom} {cid}: ja feta, la salto"); continue
        if "corrector_de" in f:
            origen = fets(f["corrector_de"]).get(cid)
            if not origen:
                log(f"{nom} {cid}: SALTADA, falta la conversa de {f['corrector_de']}"); continue
            for o in sorted(origen, key=lambda r: r["torn"]):
                r = torn([{"role": "system", "content": CORRECTOR}, {"role": "user", "content": o["content"]}], f["samp"], f["extra"])
                r.update(formula=nom, conversa=cid, torn=o["torn"], pregunta=o["pregunta"], original=o["content"],
                         s_generador_primera_paraula=o["s_primera_paraula"], s_generador_total=o["s_total"],
                         s_cadena_total=round(o["s_total"] + r["s_total"], 2), s_cadena_primera_paraula=round(o["s_total"] + (r["s_primera_paraula"] or 0), 2))
                desa(nom, r)
                log(f"{nom} {cid} T{o['torn']}: corregit · {r['words']} paraules · corrector {r['s_total']} s · cadena {r['s_cadena_total']} s")
            continue
        messages = [{"role": "system", "content": SYSTEM}]
        for i, q in enumerate(CONVERSES[cid]["torns"], 1):
            messages.append({"role": "user", "content": q})
            r = torn(messages, f["samp"], f["extra"]); reintent = 0
            if not r["content"]:
                reintent = 1; log(f"{nom} {cid} T{i}: resposta buida (finish={r['finish_reason']}), un reintent")
                r = torn(messages, f["samp"], f["extra"])
            r.update(formula=nom, conversa=cid, torn=i, pregunta=q, reintent=reintent)
            desa(nom, r)
            messages.append({"role": "assistant", "content": r["content"]})
            log(f"{nom} {cid} T{i}: {r['words']} paraules · traça {r['reasoning_words']} · primera paraula {r['s_primera_paraula']} s · total {r['s_total']} s · {r['finish_reason']}")
            if cid == sorted(converses)[0] and i == 1:
                log(f"{nom} FUM: «{r['content'][:140]}»")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--formules", nargs="*", default=None, help="subconjunt de fórmules pel nom (F1-..., F2-...)")
    ap.add_argument("--converses", nargs="*", default=None, help="subconjunt de converses (C1 ... C6)")
    args = ap.parse_args()
    converses = args.converses or sorted(CONVERSES)
    if args.check:
        ok = True
        for srv in SERVIDORS:
            p = srv["path"](); hi = bool(p) and os.path.exists(p); ok = ok and hi
            print(("OK   " if hi else "FALTA") + f" {srv['id']}: {p}  ->  {', '.join(f['nom'] for f in srv['formules'])}")
        for x in (MUSE_T + "chat_template.jinja", MUSE_T + "dflash-Muse-Glimmer-30B-Q4_K_M.gguf"):
            hi = os.path.exists(x); ok = ok and hi; print(("OK   " if hi else "FALTA") + " " + x)
        print("servidors vius: " + (viu() or "cap"))
        n = sum(len(s["formules"]) for s in SERVIDORS)
        print(f"{n} fórmules x {len(converses)} converses x 6 torns = {n * len(converses) * 6} torns | personatge: {len(SYSTEM)} caràcters")
        sys.exit(0 if ok and not viu() else 1)
    if viu(): sys.exit("Hi ha un llama-server viu: no faig res.")
    os.makedirs(OUTDIR, exist_ok=True)
    log(f"=== PROVA DE CONVERSA v1 — {len(converses)} converses ===")
    incid = []
    for srv in SERVIDORS:
        fs = [f for f in srv["formules"] if not args.formules or f["nom"] in args.formules]
        if not fs: continue
        if all(set(converses) <= set(fets(f["nom"])) for f in fs):
            log(f"{srv['id']}: tot fet, no carrego el model"); continue
        try:
            p = engega(srv)
        except Exception as e:
            log(f"ERROR {e}"); incid.append(srv["id"]); continue
        try:
            for f in fs: fes_formula(f, converses)
        except Exception as e:
            log(f"ERROR a {srv['id']}: {str(e)[:200]}"); incid.append(srv["id"])
        finally:
            atura(p)
    log("=== FI DE LA PROVA === incidències: " + (", ".join(incid) if incid else "cap"))

if __name__ == "__main__":
    main()
