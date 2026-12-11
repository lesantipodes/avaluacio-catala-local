#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FLORES DE L'INKLING 2 MINI, REPETICIÓ AMB TRADUCCIONS DESADES — v1, 11/12/2026

Per què: el harness instal·lat a la Felícia (bc20ca1, 30/09/2026) descarta de COMET les respostes buides.
A la tanda del 10/12 l'Inkling només va ser puntuat sobre 96 a 172 frases de 400 per direcció (camp «n» del JSON),
i al CLAM de novembre sobre 74 a 168. Aquelles xifres no són comparables amb les dels altres models.
Aquest guió repeteix la mesura desant cada resposta sencera i puntuant les 400 frases: una resposta buida
compta com a traducció fallida (es puntua com a « »), igual que fa flores_trad_v3.py.

Mateixes dades, instrucció i mètrica que el harness: FLORES devtest, 400 primeres frases, instrucció de lm-eval
amb dos exemples del conjunt dev com a torns previs, COMET Unbabel/wmt22-comet-da a la CPU, batch 8.
Dotze direccions: les vuit del FLORES ampliat i les quatre del CLAM.

Configuracions (totes amb el pedaç del harness: reasoning_effort «low» i marge de 2.048 tokens):
  low        servidor sense --reasoning; és la configuració del CLAM de novembre.          <- la de la tanda
  off        servidor amb --reasoning off; és com va córrer la tanda FLORES del 10/12.     <- només a la prova
  low-stop   com «low», afegint stop=["\\n"], que és el que envia la tasca de lm-eval.      <- només a la prova

S'ha d'executar amb l'entorn del harness (porta datasets i comet):
  cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_inkling_v1.py --check
  cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_inkling_v1.py --prova     20 frases, de-ca i ca-de, les tres configuracions; sense COMET
  cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_inkling_v1.py             tanda: 12 direccions, 400 frases, configuració «low», amb COMET
  python3 ~/guions/flores_inkling_v1.py --resum
Reprendible: una direcció ja traduïda no es repeteix; una ja puntuada no es torna a puntuar. No sobreescriu res.
Resultats a ~/resultats/flores_inkling_20261211/.
"""
import argparse, glob, json, os, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
OUT = os.path.expanduser(os.environ.get("FI_OUT", "~/resultats/flores_inkling_20261211"))
SERVER = os.path.expanduser(os.environ.get("FI_SERVER", "~/llama.cpp/build/bin/llama-server"))
BASE = "http://127.0.0.1:8080"
FITXER = "Inkling-2-Mini-UD-Q4_K_XL.gguf"
PARAL = 4
LL = {"ca": ("sentence_cat_Latn", "Catalan"), "de": ("sentence_deu_Latn", "German"), "fr": ("sentence_fra_Latn", "French"), "it": ("sentence_ita_Latn", "Italian"),
      "pt": ("sentence_por_Latn", "Portuguese"), "en": ("sentence_eng_Latn", "English"), "es": ("sentence_spa_Latn", "Spanish")}
ALTRES = ("de", "fr", "it", "pt", "en", "es")
DIRS = [f"{l}-ca" for l in ALTRES] + [f"ca-{l}" for l in ALTRES]
CONF = {"low": ([], {}), "off": (["--reasoning", "off"], {}), "low-stop": ([], {"stop": ["\n"]})}
HARNESS = {"de-ca": (0.8770, 96), "fr-ca": (0.8824, 112), "it-ca": (0.8761, 115), "pt-ca": (0.8913, 116), "ca-de": (0.8769, 156), "ca-fr": (0.8891, 168),
           "ca-it": (0.8919, 172), "ca-pt": (0.8996, 152)}       # tanda del 10/12: COMET i frases puntuades

def model():
    p = os.environ.get("FI_MODEL")
    if p: return p
    t = sorted(glob.glob("/dades/models/**/" + FITXER, recursive=True))
    return t[0] if t else None
def log(m):
    l = time.strftime("[%d/%m %H:%M:%S] ") + m; print(l, flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "run.log"), "a", encoding="utf-8") as f: f.write(l + "\n")
def viu(): return subprocess.run(["pgrep", "-fa", "bin/llama-server -m"], capture_output=True, text=True).stdout.strip()
def a_punt():
    try: return urllib.request.urlopen(BASE + "/health", timeout=3).status == 200
    except Exception: return False
def post(body):
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=900))
def instr(s, t, x): return f"{LL[s][1]} sentence: {x}\n{LL[t][1]} sentence:"
def linies(p): return sum(1 for _ in open(p, encoding="utf-8")) if os.path.exists(p) else 0
EXEMPLES = []

def demana(extra, s, t, x):
    """Una petició. Torna un diccionari amb la resposta sencera i les mesures; mai llança excepció."""
    msgs = []
    for e in EXEMPLES: msgs += [{"role": "user", "content": instr(s, t, e[LL[s][0]])}, {"role": "assistant", "content": e[LL[t][0]]}]
    body = {"messages": msgs + [{"role": "user", "content": instr(s, t, x)}], "temperature": 0, "max_tokens": 2048,
            "reasoning_effort": "low", "chat_template_kwargs": {"reasoning_effort": "low"}}
    body.update(extra); err = ""
    for intent in range(3):
        try:
            d = post(body); c = d["choices"][0]; m = c.get("message", {})
            cru = m.get("content") or ""; rao = m.get("reasoning_content") or ""
            net = cru.strip()
            return {"mt": net.split("\n")[0].strip() if net else "", "cru": cru, "raonament": rao, "fi": c.get("finish_reason"),
                    "tokens": (d.get("usage") or {}).get("completion_tokens")}
        except Exception as e:
            err = str(e)[:160]; time.sleep(3)
    return {"error": err}

def serveix(conf, etiqueta):
    cmd = [SERVER, "-m", model(), "--load-mode", "none", "-ngl", "99", "-c", "16384", "-np", str(PARAL), "--host", "127.0.0.1", "--port", "8080", "--jinja"] + CONF[conf][0]
    p = subprocess.Popen(cmd, stdout=open(os.path.join(OUT, f"server_{etiqueta}.log"), "w"), stderr=subprocess.STDOUT)
    t0 = time.time()
    while not a_punt() and p.poll() is None and time.time() - t0 < 600: time.sleep(2)
    if not a_punt():
        log(f"ERROR: el servidor ({conf}) no ha arrencat; vegeu server_{etiqueta}.log"); p.kill(); time.sleep(4); return None
    log(f"servidor a punt en {time.time()-t0:.0f} s · configuració «{conf}» · " + " ".join(cmd[cmd.index('--jinja'):]))
    return p
def atura(p):
    p.terminate()
    try: p.wait(60)
    except Exception: p.kill()
    time.sleep(4)

def fes_direccio(conf, d, files, fo):
    s, t = d.split("-"); t1 = time.time()
    with ThreadPoolExecutor(PARAL) as ex:
        R = list(ex.map(lambda r: demana(CONF[conf][1], s, t, r[LL[s][0]]), files))
    errs = sum(1 for r in R if "error" in r)
    if errs:
        log(f"ERROR {conf} {d}: {errs} peticions fallides ({[r['error'] for r in R if 'error' in r][0]}); no deso la direcció"); return False
    with open(fo, "w", encoding="utf-8") as f:
        for r, x in zip(files, R): f.write(json.dumps(dict({"src": r[LL[s][0]], "ref": r[LL[t][0]]}, **x), ensure_ascii=False) + "\n")
    n = len(R); buides = sum(1 for x in R if not x["mt"]); ambrao = sum(1 for x in R if x["raonament"].strip())
    tk = sorted(x["tokens"] or 0 for x in R); fins = {}
    for x in R: fins[x["fi"]] = fins.get(x["fi"], 0) + 1
    log(f"{conf} {d}: {n} frases en {time.time()-t1:.0f} s · buides: {buides} · amb raonament: {ambrao} · tokens (mediana/p90/màx): {tk[n//2]}/{tk[int(n*.9)]}/{tk[-1]} · "
        f"final: {fins} · exemple: «{R[0]['mt'][:80]}»")
    return True

def carrega(n):
    from datasets import load_dataset
    files = [dict(r) for r in load_dataset("facebook/flores", "all", split="devtest", trust_remote_code=True).select(range(n))]
    EXEMPLES[:] = [dict(r) for r in load_dataset("facebook/flores", "all", split="dev", trust_remote_code=True).select(range(2))]
    return files

def prova():
    files = carrega(20); pd = os.path.join(OUT, "prova"); os.makedirs(pd, exist_ok=True)
    log("=== PROVA === 20 frases · de-ca i ca-de · configuracions: low, off, low-stop")
    for conf in ("low", "off", "low-stop"):
        pend = [d for d in ("de-ca", "ca-de") if linies(os.path.join(pd, f"{conf}_{d}.jsonl")) != 20]
        if not pend: log(f"{conf}: ja feta, la salto"); continue
        p = serveix(conf, "prova_" + conf)
        if p is None: continue
        try:
            for d in pend:
                fo = os.path.join(pd, f"{conf}_{d}.jsonl")
                if os.path.exists(fo): log(f"ATENCIÓ: {fo} existeix i és incomplet; no el toco"); continue
                fes_direccio(conf, d, files, fo)
        finally: atura(p)
    log("=== FI DE LA PROVA ===")
    f = os.path.join(pd, "off_de-ca.jsonl")
    if os.path.exists(f):
        print("--- tres respostes de la configuració «off» (de-ca), per veure on va a parar el text:")
        for l in list(open(f, encoding="utf-8"))[:3]:
            x = json.loads(l); print(f"  mt: «{x['mt'][:90]}» · cru: {x['cru'][:160]!r} · raonament: {x['raonament'][:120]!r} · final: {x['fi']} · tokens: {x['tokens']}")

def res():
    p = os.path.join(OUT, "resultats.json"); return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}

def tanda(dirs, n):
    files = carrega(n)
    log(f"=== TANDA FLORES DE L'INKLING v1 === configuració «low» · direccions: {', '.join(dirs)} · {n} frases")
    pend = [d for d in dirs if linies(os.path.join(OUT, d + ".jsonl")) != n]
    if pend:
        p = serveix("low", "tanda")
        if p is not None:
            try:
                for d in pend:
                    fo = os.path.join(OUT, d + ".jsonl")
                    if os.path.exists(fo): log(f"ATENCIÓ: {fo} existeix i és incomplet; no el toco"); continue
                    fes_direccio("low", d, files, fo)
            finally: atura(p)
    per = [d for d in dirs if linies(os.path.join(OUT, d + ".jsonl")) == n and d not in res()]
    if per:
        from comet import download_model, load_from_checkpoint
        cm = load_from_checkpoint(download_model("Unbabel/wmt22-comet-da"))
        for d in per:
            X = [json.loads(l) for l in open(os.path.join(OUT, d + ".jsonl"), encoding="utf-8")]
            tot = [{"src": x["src"], "ref": x["ref"], "mt": x["mt"] or " "} for x in X]
            plenes = [e for e, x in zip(tot, X) if x["mt"]]
            t1 = time.time(); sc = float(cm.predict(tot, batch_size=8, gpus=0).system_score)
            scp = float(cm.predict(plenes, batch_size=8, gpus=0).system_score) if plenes and len(plenes) < len(tot) else sc
            R = res(); R[d] = {"comet": sc, "n": len(tot), "buides": len(tot) - len(plenes), "comet_nomes_no_buides": scp,
                               "amb_raonament": sum(1 for x in X if x["raonament"].strip()), "tokens_mitjana": sum(x["tokens"] or 0 for x in X) / len(X)}
            tmp = os.path.join(OUT, "resultats.json.tmp"); json.dump(R, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, os.path.join(OUT, "resultats.json"))
            log(f"{d}: COMET sobre les {len(tot)} frases = {sc:.4f} · buides: {len(tot)-len(plenes)} · COMET només de les no buides = {scp:.4f} · {time.time()-t1:.0f} s")
    log("=== FI ===")
    resum()

def resum():
    R = res()
    print(f"{'direcció':<9}{'COMET/400':>10}{'buides':>8}{'no buides':>11}{'raonament':>11}{'tokens':>8}   harness 10/12 (frases puntuades)")
    for d in DIRS:
        r = R.get(d)
        if not r: continue
        h = HARNESS.get(d); hs = f"{h[0]:.4f} ({h[1]})" if h else "—"
        print(f"{d:<9}{r['comet']:>10.4f}{r['buides']:>8}{r['comet_nomes_no_buides']:>11.4f}{r['amb_raonament']:>11}{r['tokens_mitjana']:>8.0f}   {hs}")
    for nom, ds in (("cap al català (de, fr, it, pt)", DIRS[:4]), ("des del català (de, fr, it, pt)", DIRS[6:10]), ("cap al català (en, es)", DIRS[4:6]), ("des del català (en, es)", DIRS[10:])):
        if all(d in R for d in ds): print(f"mitjana {nom}: {sum(R[d]['comet'] for d in ds)/len(ds):.4f}")

def main():
    ap = argparse.ArgumentParser()
    for x in ("check", "prova", "resum"): ap.add_argument("--" + x, action="store_true")
    ap.add_argument("--direccions", nargs="*", default=None); ap.add_argument("--n", type=int, default=400)
    a = ap.parse_args()
    if a.resum: return resum()
    dirs = a.direccions or DIRS
    for d in dirs:
        if d not in DIRS: sys.exit("Direcció desconeguda: " + d)
    if a.check:
        m = model(); ok = bool(m) and os.path.exists(m) and os.path.exists(SERVER)
        print(("OK   " if m and os.path.exists(m) else "FALTA") + f" model: {m}")
        print(("OK   " if os.path.exists(SERVER) else "FALTA") + f" servidor: {SERVER}")
        try:
            import datasets, comet; print("OK    datasets i comet disponibles")
        except Exception as e:
            ok = False; print("FALTA datasets o comet: executa'l amb «uv run python» des de ~/ai-eval-catalan/llm ·", str(e)[:80])
        print("servidors vius: " + (viu() or "cap"))
        print("direccions ja traduïdes: " + (", ".join(d for d in DIRS if linies(os.path.join(OUT, d + ".jsonl")) == a.n) or "cap"))
        print(f"tanda: {len(dirs)} direccions x {a.n} frases = {len(dirs)*a.n} traduccions, {PARAL} peticions alhora")
        sys.exit(0 if ok and not viu() else 1)
    if not model(): sys.exit("No trobo " + FITXER + " sota /dades/models.")
    if viu(): sys.exit("Hi ha un llama-server viu: no faig res.")
    os.makedirs(OUT, exist_ok=True)
    if a.prova: return prova()
    tanda(dirs, a.n)

if __name__ == "__main__":
    main()
