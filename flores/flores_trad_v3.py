#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TANDA FLORES DELS TRADUCTORS a la Felícia — v3, 09/12/2026
Models que no poden passar pel harness de Softcatalà perquè es criden amb un format d'instrucció propi:
  Index-Translate-35B-A3B preview · SalamandraTA 7B v3 · Index-Translate-9B · Index-Nailong-9B (NativeLong v1.1) ·
  EuroLLM-22B Instruct · TranslateGemma 27B
Mateixes dades i mateixa mètrica que el CLAM i que flores_run_v1.py: FLORES devtest, 400 primeres frases,
COMET Unbabel/wmt22-comet-da a la CPU. Dotze direccions: de, fr, it, pt, en, es cap al català i des del català.
Cada model rep la instrucció que recomana la seva fitxa (vegeu MODELS). La sortida es talla al primer salt de línia,
com fa la tasca de lm-eval del harness.

CALIBRATGE (--calibra): el Qwen4, amb --reasoning off, en dues direccions (de-ca i ca-de) ja mesurades amb el harness
el 08/12 (0,8526 i 0,8487). Si aquest guió dona el mateix, dades, retall i mètrica són els del harness.
  v1 (12:27): instrucció de lm-eval sense exemples -> 0,6670 i 0,7510. NO COINCIDEIX: el harness crida lm-eval amb
  num_fewshot=2 i fewshot_as_multiturn (dos exemples com a torns previs de xat), i sense exemples el Qwen4 sovint
  respon amb una capçalera («**German translation:**») que el retall al primer salt de línia pren per traducció.
  v2: el calibratge («qwen4-calibra2») hi posa dos exemples del conjunt dev com a torns previs, com el harness.
A cada direcció es compten les sortides sospitoses (molt més curtes que l'original, o acabades en «:» o «**»).

v3 (09/12, 13:00): la fitxa oficial de l'EuroLLM-22B (llegida per Fèlix amb el seu compte) posa un missatge de sistema
a l'exemple d'ús i no dona cap format específic de traducció. S'hi afegeix «eurollm-sistema», amb aquest missatge de
sistema; «eurollm» (sense sistema) es conserva per comparar. La tanda per defecte fa «eurollm-sistema».

S'ha d'executar amb l'entorn del harness (porta datasets i comet):
  cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_trad_v3.py --check
  cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_trad_v3.py --calibra
  cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_trad_v3.py                 (tots els traductors)
  cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_trad_v3.py --models index35b salamandrata --direccions de-ca ca-de
  cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_trad_v3.py --resum
Reprendible: una direcció ja traduïda no es repeteix; una ja puntuada no es torna a puntuar.
"""
import argparse, json, os, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
OUTDIR = os.path.expanduser("~/resultats/flores_trad_20261209")
SERVER = os.path.expanduser("~/llama.cpp/build/bin/llama-server")
BASE = "http://127.0.0.1:8080"
M = "/dades/models/hf/manual/"
PARAL = 4
LL = {"ca": ("sentence_cat_Latn", "Catalan", "加泰罗尼亚语"), "de": ("sentence_deu_Latn", "German", "德语"), "fr": ("sentence_fra_Latn", "French", "法语"),
      "it": ("sentence_ita_Latn", "Italian", "意大利语"), "pt": ("sentence_por_Latn", "Portuguese", "葡萄牙语"),
      "en": ("sentence_eng_Latn", "English", "英语"), "es": ("sentence_spa_Latn", "Spanish", "西班牙语")}
DIRS = [f"{l}-ca" for l in ("de", "fr", "it", "pt", "en", "es")] + [f"ca-{l}" for l in ("de", "fr", "it", "pt", "en", "es")]

def p_index(s, t, x): return f"请将以下{LL[s][2]}文本翻译为{LL[t][2]}，直接输出翻译结果，不要进行任何解释。\n\n{x}"
def p_salam(s, t, x): return f"Translate the following text from {LL[s][1]} into {LL[t][1]}.\n{LL[s][1]}: {x} \n{LL[t][1]}:"
def p_euro(s, t, x):  return f"Translate the following {LL[s][1]} source text to {LL[t][1]}:\n{LL[s][1]}: {x}\n{LL[t][1]}: "
def p_lmeval(s, t, x): return f"{LL[s][1]} sentence: {x}\n{LL[t][1]} sentence:"
def p_tgemma(s, t, x):
    S, T = LL[s][1], LL[t][1]
    return (f"<start_of_turn>user\nYou are a professional {S} ({s}) to {T} ({t}) translator. Your goal is to accurately convey the meaning and nuances of the "
            f"original {S} text while adhering to {T} grammar, vocabulary, and cultural sensitivities.\nProduce only the {T} translation, without any additional "
            f"explanations or commentary. Please translate the following {S} text into {T}:\n\n\n{x}<end_of_turn>\n<start_of_turn>model\n")
SENSE = {"chat_template_kwargs": {"enable_thinking": False}}
# nom: (fitxer, indicadors del servidor, "xat" o "completion", funció d'instrucció, camps extra de la petició, origen del format)
MODELS = {
 "index35b":      (M + "IndexTeam--Index-Translate-35B-A3B-preview-GGUF/Index-Translate-35B-A3B-preview.Q4_K_M.gguf", ["--jinja"], "xat", p_index, SENSE, "fitxa d'Index-Translate"),
 "salamandrata":  (M + "BSC-LT--salamandraTA-7B-instruct-GGUF/salamandraTA_7B_v3_q4_k_m.gguf", ["--jinja"], "xat", p_salam, {}, "manual v1.5, §3"),
 "index9b":       (M + "IndexTeam--Index-Translate-9B-GGUF/Index-Translate-9B.Q8_0.gguf", ["--jinja"], "xat", p_index, SENSE, "fitxa d'Index-Translate"),
 "nailong9b":     (M + "IndexTeam--Index-Nailong-9B-GGUF/Index-Nailong-9B.Q8_0.gguf", ["--jinja"], "xat", p_index, SENSE, "fitxa d'Index-Translate"),
 "eurollm":       (M + "bartowski--utter-project_EuroLLM-22B-Instruct-2512-GGUF/utter-project_EuroLLM-22B-Instruct-2512-Q4_K_M.gguf", ["--jinja"], "xat", p_euro, {}, "format de traducció de les fitxes EuroLLM (de memòria; per verificar)"),
 "eurollm-sistema": (M + "bartowski--utter-project_EuroLLM-22B-Instruct-2512-GGUF/utter-project_EuroLLM-22B-Instruct-2512-Q4_K_M.gguf", ["--jinja"], "xat", p_euro,
                     {"_sistema": "You are EuroLLM --- an AI assistant specialized in European languages that provides safe, educational and helpful answers."},
                     "missatge de sistema de la fitxa oficial (09/12/2026) + instrucció de traducció de la família EuroLLM"),
 "translategemma": (M + "bullerwins--translategemma-27b-it-GGUF/translategemma-27b-it-Q4_K_M.gguf", [], "completion", p_tgemma, {}, "manual v1.5, §3"),
 "qwen4-calibra": (M + "unsloth--Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf", ["--jinja", "--reasoning", "off"], "xat", p_lmeval, {}, "instrucció de la tasca de lm-eval, sense exemples (v1)"),
 "qwen4-calibra2": (M + "unsloth--Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf", ["--jinja", "--reasoning", "off"], "xat2", p_lmeval, {}, "instrucció de lm-eval amb dos exemples com a torns previs, com el harness"),
}
ORDRE = ["index35b", "salamandrata", "index9b", "nailong9b", "eurollm-sistema", "translategemma"]
HARNESS_08 = {"de-ca": 0.8526, "ca-de": 0.8487}

def log(m):
    l = time.strftime("[%d/%m %H:%M:%S] ") + m; print(l, flush=True)
    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, "run.log"), "a", encoding="utf-8") as f: f.write(l + "\n")
def viu(): return subprocess.run(["pgrep", "-fa", "bin/llama-server -m"], capture_output=True, text=True).stdout.strip()
def a_punt():
    try: return urllib.request.urlopen(BASE + "/health", timeout=3).status == 200
    except Exception: return False
def post(path, body):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))
EXEMPLES = []      # dues files del conjunt dev, per al calibratge amb exemples
def sospitosa(src, mt):
    m = mt.rstrip(); return (len(m) < 0.45 * len(src)) or m.endswith((":", "**"))
def tradueix(spec, s, t, x):
    _, _, mode, fp, extra, _ = spec
    for intent in range(3):
        try:
            if mode == "completion":
                d = post("/completion", {"prompt": fp(s, t, x), "temperature": 0, "n_predict": 512, "stop": ["<end_of_turn>"]}); out = d.get("content", "")
            else:
                extra = dict(extra); sistema = extra.pop("_sistema", None)
                msgs = [{"role": "system", "content": sistema}] if sistema else []
                if mode == "xat2":
                    for e in EXEMPLES: msgs += [{"role": "user", "content": fp(s, t, e[LL[s][0]])}, {"role": "assistant", "content": e[LL[t][0]]}]
                body = {"messages": msgs + [{"role": "user", "content": fp(s, t, x)}], "temperature": 0, "max_tokens": 512}; body.update(extra)
                out = post("/v1/chat/completions", body)["choices"][0]["message"].get("content") or ""
            out = out.strip()
            return out.split("\n")[0].strip() if out else ""
        except Exception as e:
            err = str(e)[:120]; time.sleep(3)
    return "\u0000ERROR " + err
def resultats():
    fn = os.path.join(OUTDIR, "resultats.json")
    return json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {}
def desa_resultats(R):
    fn = os.path.join(OUTDIR, "resultats.json"); tmp = fn + ".tmp"
    json.dump(R, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, fn)
def resum():
    R = resultats()
    print(f"{'model':<16}" + "".join(f"{d:>7}" for d in DIRS) + f"{'->ca':>8}{'ca->':>8}")
    for nom in ["qwen4-calibra", "qwen4-calibra2"] + ORDRE + ["eurollm"]:
        r = R.get(nom, {})
        if not r: continue
        v = [r.get(d, {}).get("comet") for d in DIRS]
        mit = lambda x: (f"{sum(x)/len(x):8.4f}" if x and all(y is not None for y in x) else f"{'—':>8}")
        print(f"{nom:<16}" + "".join(f"{y:7.4f}" if y is not None else f"{'—':>7}" for y in v) + mit(v[:6]) + mit(v[6:]))
    for cal in ("qwen4-calibra", "qwen4-calibra2"):
        for d, h in HARNESS_08.items():
            c = R.get(cal, {}).get(d, {}).get("comet")
            if c is not None: print(f"{cal} {d}: aquest guió {c:.4f} · harness (08/12) {h:.4f} · diferència {c-h:+.4f} · sospitoses {R[cal][d].get('sospitoses', '?')}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true"); ap.add_argument("--resum", action="store_true"); ap.add_argument("--calibra", action="store_true")
    ap.add_argument("--models", nargs="*", default=None); ap.add_argument("--direccions", nargs="*", default=None); ap.add_argument("--n", type=int, default=400)
    a = ap.parse_args()
    if a.resum: return resum()
    tria = ["qwen4-calibra2"] if a.calibra else (a.models or ORDRE)
    dirs = ["de-ca", "ca-de"] if a.calibra and not a.direccions else (a.direccions or DIRS)
    for n in tria:
        if n not in MODELS: sys.exit("Model desconegut: " + n + " | disponibles: " + ", ".join(MODELS))
    for d in dirs:
        if d not in DIRS: sys.exit("Direcció desconeguda: " + d)
    if a.check:
        ok = True
        for n in tria:
            hi = os.path.exists(MODELS[n][0]); ok = ok and hi
            print(("OK   " if hi else "FALTA") + f" {n}: {os.path.basename(MODELS[n][0])} · format: {MODELS[n][5]}")
        try:
            import datasets, comet; print("OK    datasets i comet disponibles")
        except Exception as e:
            ok = False; print("FALTA datasets o comet: executa'l amb «uv run python» des de ~/ai-eval-catalan/llm ·", str(e)[:80])
        print("servidors vius: " + (viu() or "cap"))
        print(f"{len(tria)} models x {len(dirs)} direccions x {a.n} frases = {len(tria)*len(dirs)*a.n} traduccions")
        print("exemple d'instrucció (" + tria[0] + ", " + dirs[0] + "): " + repr(MODELS[tria[0]][3](*dirs[0].split("-"), "…"))[:230])
        sys.exit(0 if ok and not viu() else 1)
    if viu(): sys.exit("Hi ha un llama-server viu: no faig res.")
    from datasets import load_dataset
    ds = load_dataset("facebook/flores", "all", split="devtest", trust_remote_code=True).select(range(a.n))
    files = [dict(r) for r in ds]
    if any(MODELS[n][2] == "xat2" for n in tria):
        EXEMPLES[:] = [dict(r) for r in load_dataset("facebook/flores", "all", split="dev", trust_remote_code=True).select(range(2))]
    log(f"=== TANDA FLORES DELS TRADUCTORS v3 === models: {', '.join(tria)} · direccions: {', '.join(dirs)} · {a.n} frases")
    cm = None
    for nom in tria:
        spec = MODELS[nom]; md = os.path.join(OUTDIR, nom); os.makedirs(md, exist_ok=True)
        R = resultats()
        pend = [d for d in dirs if not (os.path.exists(os.path.join(md, d + ".jsonl")) and sum(1 for _ in open(os.path.join(md, d + ".jsonl"), encoding="utf-8")) == a.n)]
        if pend:
            cmd = [SERVER, "-m", spec[0], "--load-mode", "none", "-ngl", "99", "-c", "16384", "-np", str(PARAL), "--host", "127.0.0.1", "--port", "8080"] + spec[1]
            p = subprocess.Popen(cmd, stdout=open(os.path.join(OUTDIR, f"server_{nom}.log"), "w"), stderr=subprocess.STDOUT)
            t0 = time.time()
            while not a_punt() and p.poll() is None and time.time() - t0 < 600: time.sleep(2)
            if not a_punt():
                log(f"ERROR {nom}: el servidor no ha arrencat (vegeu server_{nom}.log)"); p.kill(); time.sleep(4); continue
            log(f"{nom}: servidor a punt en {time.time()-t0:.0f} s")
            try:
                for d in pend:
                    s, t = d.split("-"); t1 = time.time()
                    with ThreadPoolExecutor(PARAL) as ex:
                        mts = list(ex.map(lambda r: tradueix(spec, s, t, r[LL[s][0]]), files))
                    errs = sum(1 for m in mts if m.startswith("\u0000ERROR")); buits = sum(1 for m in mts if not m)
                    if errs:
                        log(f"ERROR {nom} {d}: {errs} peticions fallides; no deso la direcció"); continue
                    with open(os.path.join(md, d + ".jsonl"), "w", encoding="utf-8") as f:
                        for r, m in zip(files, mts): f.write(json.dumps({"src": r[LL[s][0]], "ref": r[LL[t][0]], "mt": m}, ensure_ascii=False) + "\n")
                    sos = sum(1 for r, m in zip(files, mts) if sospitosa(r[LL[s][0]], m))
                    log(f"{nom} {d}: {a.n} frases en {time.time()-t1:.0f} s · buides: {buits} · sospitoses: {sos} · exemple: «{mts[0][:90]}»")
            finally:
                p.terminate()
                try: p.wait(60)
                except Exception: p.kill()
                time.sleep(4)
        per_puntuar = [d for d in dirs if os.path.exists(os.path.join(md, d + ".jsonl")) and d not in R.get(nom, {})]
        if per_puntuar:
            if cm is None:
                from comet import download_model, load_from_checkpoint
                cm = load_from_checkpoint(download_model("Unbabel/wmt22-comet-da"))
            for d in per_puntuar:
                ex = [json.loads(l) for l in open(os.path.join(md, d + ".jsonl"), encoding="utf-8")]
                for e in ex:
                    if not e["mt"]: e["mt"] = " "
                t1 = time.time(); sc = float(cm.predict(ex, batch_size=8, gpus=0).system_score)
                sos = sum(1 for e in ex if sospitosa(e["src"], e["mt"]))
                R = resultats(); R.setdefault(nom, {})[d] = {"comet": sc, "n": len(ex), "sospitoses": sos}; desa_resultats(R)
                log(f"{nom} {d}: COMET={sc:.4f} ({time.time()-t1:.0f} s de puntuació)")
    log("=== FI ===")
    resum()
if __name__ == "__main__":
    main()
