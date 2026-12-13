#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TANDA CLAM (ai-eval-catalan, Softcatalà) a la Felícia — v8, 04/12/2026 (afegeix Apertus v1.5 8B, GGUF propi; --models imposa l'ordre d'execució)
Per a cada model: registra'l al harness si cal, serveix-lo amb llama-server
(--reasoning off, com fa Softcatalà), executa les avaluacions CLAM contra el
servidor propi i passa al següent. Reprendible: el harness salta els models
amb JSON de resultats ja escrit.

v11 (13/12/2026): les mostres passen a una carpeta fixa, UN FITXER PER MODEL: ~/resultats/mostres_clam/<model>.jsonl.
Norma (Fèlix, 13/12): les respostes es guarden mentre la nota que avalen sigui vigent; tornar a mesurar un model en substitueix
les mostres. Aquest guió NO esborra res: si ja hi ha un fitxer d'aquell model, l'aparta a mostres_clam/antics/ amb la data i
l'hora al nom, i ho deixa escrit al registre perquè Fèlix l'esborri quan vulgui. Utilitat nova: --retalla <fitxer> passa un
fitxer de mostres ja desat pel retall de la versió 2 de mostres_felicia.py i el deixa a la carpeta fixa.

v10 (13/12/2026): (1) cada tanda desa les mostres — posa la variable MOSTRES_FITXER perquè el harness, amb el pedaç (e),
escrigui cada petició i cada resposta (des de la v11, a ~/resultats/mostres_clam/<model>.jsonl); (2) en acabar cada model, llegeix el
JSON de resultats i avisa si alguna nota s'ha calculat sobre menys mostres de les demanades; (3) --valida <model>: prova de
validació després d'actualitzar el harness (CatCoLA i FLORES en-ca d'un model ja mesurat, a un fitxer a part, i comparació).

Ús:  python3 clam_run.py            (tots, en ordre de prioritat)
     python3 clam_run_v11.py --valida qwen4-35b
     python3 clam_run_v11.py --retalla ~/resultats/harness_valida_20261213/mostres_qwen4-35b-valida-felicia.jsonl
     python3 clam_run.py --models muse-glimmer-30b qwen3.8-27b
"""
import argparse, json, os, re, socket, subprocess, sys, time, urllib.request

HARNESS = os.path.expanduser("~/ai-eval-catalan/llm")
OUTDIR = os.path.expanduser("~/resultats/clam_20260913")
PORT = 8080
BASE_URL = f"http://127.0.0.1:{PORT}"
LLAMA_SERVER = os.path.expanduser("~/llama.cpp/build/bin/llama-server")
HF_ROOT = "/dades/models/hf"
HEALTH_TIMEOUT = 1200
MOSTRES_DIR = os.path.expanduser("~/resultats/mostres_clam")

# Ordre de prioritat: àncores primer (muse = quant idèntica a la de Softcatalà),
# després els no mesurats de ràpid a lent; ALIA al final (pot trigar un dia sol).
MODELS = [
    {"name": "muse-glimmer-30b-felicia", "pattern": "*Muse-Glimmer-30B*Q4_K_XL*.gguf", "jinja": True,
     "reg": {"display_name": "muse-glimmer-30b-felicia", "output": "evals/results_muse_glimmer_30b_felicia.json",
             "args": ["--model", "unsloth/Muse-Glimmer-30B-GGUF:UD-Q4_K_XL"], "params_b": 30.0, "quantization": "q4"}},
    {"name": "qwen3.8-27b-felicia", "pattern": "*Qwen3.8-27B*Q4_K_XL*.gguf", "jinja": True,
     "reg": {"display_name": "qwen3.8-27b-felicia", "output": "evals/results_qwen3_8_27b_felicia.json",
             "args": ["--model", "unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_XL"], "params_b": 27.0, "quantization": "q4"}},
    {"name": "gemma4-26b-felicia", "pattern": "*gemma-4-26B*Q4_K_M*.gguf", "jinja": True,
     "reg": {"display_name": "gemma4-26b-felicia", "output": "evals/results_gemma4_26b_felicia.json",
             "args": ["--model", "unsloth/gemma-4-26B-A4B-it-GGUF:UD-Q4_K_M"], "params_b": 26.0, "quantization": "q4"}},
    {"name": "qwen3.6-35b-felicia", "pattern": "*Qwen3.6-35B*Q4_K_M*.gguf", "jinja": True,
     "reg": {"display_name": "qwen3.6-35b-felicia", "output": "evals/results_qwen3_6_35b_felicia.json",
             "args": ["--model", "unsloth/Qwen3.6-35B-A3B-GGUF:Q4_K_M"], "params_b": 35.0, "quantization": "q4"}},
    {"name": "gpt-oss-120b-felicia", "pattern": "gpt-oss-120b-MXFP4*.gguf", "jinja": True, "reasoning_off": False, "template_kwargs": '{"reasoning_effort": "low"}',
     "reg": {"display_name": "gpt-oss-120b-felicia", "output": "evals/results_gpt_oss_120b_felicia.json",
             "args": ["--model", "ggml-org/gpt-oss-120b-GGUF:MXFP4"], "params_b": 120.0, "quantization": "mxfp4"}},
    {"name": "small4-felicia", "pattern": "*Small*4*Q4_K_M*.gguf", "jinja": True,
     "reg": {"display_name": "small4-felicia", "output": "evals/results_small4_felicia.json",
             "args": ["--model", "unsloth/Mistral-Small-4-119B-2603-GGUF:UD-Q4_K_M"], "params_b": 119.0, "quantization": "q4"}},
    {"name": "apertus-8b-felicia", "pattern": "*Apertus-8B*Q8_0*.gguf", "jinja": False,
     "reg": {"display_name": "apertus-8b-felicia", "output": "evals/results_apertus_8b_felicia.json",
             "args": ["--model", "unsloth/Apertus-8B-Instruct-2509-GGUF:Q8_0"], "params_b": 8.0, "quantization": "q8"}},
    {"name": "alia-40b-felicia", "pattern": "*ALIA-40b-instruct-2601*Q8_0*.gguf", "jinja": False,
     "reg": {"display_name": "alia-40b-felicia", "output": "evals/results_alia_40b_felicia.json",
             "args": ["--model", "BSC-LT/ALIA-40b-instruct-2601-GGUF:Q8_0"], "params_b": 40.0, "quantization": "q8"}},
    {"name": "alia-2605-felicia", "pattern": "*ALIA-40b-instruct-2605*Q8_0*.gguf", "jinja": False,
     "reg": {"display_name": "alia-2605-felicia", "output": "evals/results_alia_2605_felicia.json",
             "args": ["--model", "mradermacher/ALIA-40b-instruct-2605-GGUF:Q8_0"], "params_b": 40.0, "quantization": "q8"}},
    {"name": "inkling2-mini-felicia", "pattern": "Inkling-2-Mini-UD-Q4_K_XL.gguf", "jinja": True,
     "reg": {"display_name": "inkling2-mini-felicia", "output": "evals/results_inkling2_mini_felicia.json",
             "args": ["--model", "unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_XL"], "params_b": 26.0, "quantization": "q4"}},
    {"name": "inkling2-mini-low-felicia", "pattern": "Inkling-2-Mini-UD-Q4_K_XL.gguf", "jinja": True, "reasoning_off": False, "template_kwargs": '{"reasoning_effort": "low"}',
     "reg": {"display_name": "inkling2-mini-low-felicia", "output": "evals/results_inkling2_mini_low_felicia.json",
             "args": ["--model", "unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_XL"], "params_b": 26.0, "quantization": "q4"}},
    {"name": "qwen3.5-4b-felicia", "pattern": "*Qwen3.5-4B*Q4_K_M*.gguf", "jinja": True,
     "reg": {"display_name": "qwen3.5-4b-felicia", "output": "evals/results_qwen3_5_4b_felicia.json",
             "args": ["--model", "unsloth/Qwen3.5-4B-GGUF:Q4_K_M"], "params_b": 4.0, "quantization": "q4"}},
    {"name": "alia-2606-felicia", "pattern": "ALIA-40b-instruct-2606-Q8_0.gguf", "jinja": False,
     "reg": {"display_name": "alia-2606-felicia", "output": "evals/results_alia_2606_felicia.json",
             "args": ["--model", "BSC-LT/ALIA-40b-instruct-2606-GGUF:Q8_0"], "params_b": 40.0, "quantization": "q8"}},
    {"name": "qwen3.8-27b-ud31-felicia", "jinja": True,
     "path": "/dades/models/hf/hub/models--unsloth--Qwen3.8-27B-GGUF/snapshots/4af51b3542f775b0a8e4b310bfb3f17e01c306c9/Qwen3.8-27B-UD-Q4_K_XL.gguf",
     "reg": {"display_name": "qwen3.8-27b-ud31-felicia", "output": "evals/results_qwen3_8_27b_ud31_felicia.json",
             "args": ["--model", "unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_XL"], "params_b": 27.0, "quantization": "q4"}},
    {"name": "apertus-1.5-8b-felicia", "jinja": True,
     "path": "/dades/models/gguf-propis/Apertus-v1.5-8B-Q8_0.gguf",
     "reg": {"display_name": "apertus-1.5-8b-felicia", "output": "evals/results_apertus_1_5_8b_felicia.json",
             "args": ["--model", "lesantipodes/Apertus-v1.5-8B-GGUF:Q8_0"], "params_b": 8.0, "quantization": "q8"}},
    {"name": "qwen4-35b-felicia", "jinja": True,
     "path": "/dades/models/hf/manual/unsloth--Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf",
     "reg": {"display_name": "qwen4-35b-felicia", "output": "evals/results_qwen4_35b_felicia.json",
             "args": ["--model", "unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL"], "params_b": 35.0, "quantization": "q4"}},
    {"name": "gemma4-31b-felicia", "jinja": True,
     "path": "/dades/models/hf/manual/unsloth--gemma-4-31B-it-GGUF/gemma-4-31B-it-UD-Q4_K_XL.gguf",
     "reg": {"display_name": "gemma4-31b-felicia", "output": "evals/results_gemma4_31b_felicia.json",
             "args": ["--model", "unsloth/gemma-4-31B-it-GGUF:UD-Q4_K_XL"], "params_b": 31.0, "quantization": "q4"}},
]

MARKER = "# --- MODELS DE LA FELÍCIA (afegits per clam_run.py"

def log(msg):
    line = time.strftime("[%d/%m %H:%M:%S] ") + msg
    print(line, flush=True)
    with open(os.path.join(OUTDIR, "clam_run.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")

def register_models():
    """Reescriu el bloc d'entrades de la Felícia al models_config.py del harness."""
    cfg = os.path.join(HARNESS, "models_config.py")
    src = open(cfg, encoding="utf-8").read()
    if MARKER in src:
        src = src[:src.index(MARKER)].rstrip() + "\n"
        log("registre: bloc anterior de la Felícia retirat")
    extres = [m["reg"] for m in MODELS]
    bloc = ("\n\n" + MARKER + ", 13/09/2026; regenerat per v8) ---\nMODELS += " +
            json.dumps(extres, ensure_ascii=False, indent=4) + "\n")
    open(cfg, "w", encoding="utf-8").write(src + bloc)
    log(f"registre: {len(extres)} entrades de la Felícia escrites")

def find_gguf(pattern):
    r = subprocess.run(["find", HF_ROOT, "-name", pattern, "!", "-name", "mmproj*"],
                       capture_output=True, text=True)
    files = sorted(x for x in r.stdout.strip().splitlines() if x)
    return files[0] if files else None

def port_free():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PORT)) != 0

def kill_server():
    subprocess.run(["pkill", "-f", "llama-server.*8080"], capture_output=True)
    for _ in range(30):
        if port_free():
            return
        time.sleep(1)

def wait_health(deadline):
    while time.time() < deadline:
        try:
            urllib.request.urlopen(BASE_URL + "/health", timeout=5)
            return True
        except Exception:
            time.sleep(5)
    return False

def run_model(m):
    path = m.get("path") or find_gguf(m["pattern"])
    if not path or not os.path.exists(path):
        log(f"ERROR {m['name']}: cap GGUF per a {m.get('path') or m['pattern']}")
        return False
    kill_server()
    cmd = [LLAMA_SERVER, "-m", path, "--load-mode", "none", "-ngl", "99", "-c", "8192",
           "--host", "127.0.0.1", "--port", str(PORT)]
    if m.get("reasoning_off", True):
        cmd += ["--reasoning", "off"]
    if m.get("template_kwargs"):
        cmd += ["--chat-template-kwargs", m["template_kwargs"]]
    if m["jinja"]:
        cmd.append("--jinja")
    slog = open(os.path.join(OUTDIR, f"server_{m['name']}.log"), "a")
    proc = subprocess.Popen(cmd, stdout=slog, stderr=subprocess.STDOUT)
    log(f"{m['name']}: carregant {os.path.basename(path)}")
    if not wait_health(time.time() + HEALTH_TIMEOUT):
        log(f"ERROR {m['name']}: servidor no sa")
        proc.terminate(); kill_server()
        return False
    log(f"{m['name']}: servidor a punt; llanço les avaluacions CLAM")
    hlog = open(os.path.join(OUTDIR, f"harness_{m['name']}.log"), "a")
    fm = os.path.join(MOSTRES_DIR, m["name"] + ".jsonl"); os.makedirs(os.path.join(MOSTRES_DIR, "antics"), exist_ok=True)
    if os.path.exists(fm):
        apartat = os.path.join(MOSTRES_DIR, "antics", m["name"] + "_" + time.strftime("%Y%m%d_%H%M") + ".jsonl")
        if os.path.exists(apartat):
            log(f"ERROR {m['name']}: ja existeix {apartat}; no aparto ni sobreescric res"); proc.terminate(); kill_server(); return False
        os.rename(fm, apartat)
        log(f"{m['name']}: mostres de la mesura anterior APARTADES a {apartat} (substituïdes per aquesta tanda; es poden esborrar)")
    env = dict(os.environ); env["MOSTRES_FITXER"] = fm
    if not os.path.exists(os.path.join(HARNESS, "mostres_felicia.py")):
        log(f"ATENCIÓ {m['name']}: el harness no té el pedaç (e); aquesta tanda NO desarà les mostres")
    try:
        r = subprocess.run(
            ["uv", "run", "python", "run_evals.py",
             "--models", m["name"],
             "--llama-server-url", BASE_URL + "/v1",
             "--llama-server-model", m["name"]] + EXTRA_ARGS,
            cwd=HARNESS, stdout=hlog, stderr=subprocess.STDOUT, env=env)
        ok = (r.returncode == 0)
        log(f"{m['name']}: harness acabat amb codi {r.returncode}")
        comptadors(m)
        return ok
    finally:
        proc.terminate()
        kill_server()

def comptadors(m):
    """Llegeix el JSON de resultats del model i el fitxer de mostres, i avisa de tota nota calculada sobre una part de les mostres."""
    fj = os.path.join(HARNESS, m["reg"]["output"]); fm = os.path.join(MOSTRES_DIR, m["name"] + ".jsonl")
    if not os.path.exists(fj):
        log(f"ATENCIÓ {m['name']}: no hi ha JSON de resultats ({m['reg']['output']})"); return
    B = json.load(open(fj, encoding="utf-8")).get("benchmarks", {}); avisos = []
    for prova, v in B.items():
        if not isinstance(v, dict): continue
        if prova == "flores":
            for t, s in v.items():
                if isinstance(s, dict) and ("error" in s or s.get("n") != s.get("sample_len")):
                    avisos.append(f"flores {t.replace('catalan_bench_flores_', '')}: {s.get('error') or str(s.get('n')) + ' frases puntuades de ' + str(s.get('sample_len'))}")
            continue
        if "error" in v: avisos.append(f"{prova}: ERROR {str(v['error'])[:60]}")
        if v.get("n_invalid"): avisos.append(f"{prova}: {v['n_invalid']} respostes invàlides de {v.get('n')}")
        if v.get("n_errors"): avisos.append(f"{prova}: {v['n_errors']} errors de servidor")
        if v.get("api_or_empty_fail,none"): avisos.append(f"{prova}: respostes buides o fallades {v['api_or_empty_fail,none']:.3f}")
    for a in avisos: log(f"ATENCIÓ {m['name']} · {a}")
    if not avisos: log(f"{m['name']}: comptadors nets (totes les notes sobre totes les mostres)")
    if os.path.exists(fm):
        per = {}; buides = {}
        for l in open(fm, encoding="utf-8"):
            try: r = json.loads(l)
            except Exception: continue
            k = r.get("prova", "?"); per[k] = per.get(k, 0) + 1
            if r.get("via") == "directa":
                try: c = (r["resposta"]["choices"][0].get("message") or {}).get("content") or r["resposta"]["choices"][0].get("text") or ""
                except Exception: c = ""
            else:
                fr = (r.get("mostra") or {}).get("filtered_resps"); c = fr[0] if isinstance(fr, list) and fr else ""
                while isinstance(c, (list, tuple)) and c: c = c[0]
            if not str(c).strip(): buides[k] = buides.get(k, 0) + 1
        log(f"{m['name']}: mostres a {fm} ({os.path.getsize(fm)/2**20:.1f} MiB): " + " · ".join(f"{k.replace('catalan_bench_flores_', 'flores ')} {n}" + (f" ({buides[k]} buides)" if buides.get(k) else "") for k, n in per.items()))
    else:
        log(f"ATENCIÓ {m['name']}: no s'ha escrit cap fitxer de mostres")

def valida(curt):
    """Compara la prova de validació amb el resultat publicat del mateix model."""
    nou = os.path.join(HARNESS, "evals/valida_" + re.sub(r"[^a-z0-9]+", "_", curt) + "_felicia.json")
    vell = os.path.join(HARNESS, {m["name"]: m for m in MODELS}[curt + "-felicia"]["reg"]["output"])
    if not (os.path.exists(nou) and os.path.exists(vell)):
        log(f"validació: falta {nou if not os.path.exists(nou) else vell}"); return
    N = json.load(open(nou, encoding="utf-8"))["benchmarks"]; V = json.load(open(vell, encoding="utf-8"))["benchmarks"]
    files = [("CatCoLA MCC", N.get("catcola", {}).get("mcc"), V.get("catcola", {}).get("mcc"), 0.02),
             ("CatCoLA exactitud", N.get("catcola", {}).get("accuracy"), V.get("catcola", {}).get("accuracy"), 0.02),
             ("CatCoLA invàlides", N.get("catcola", {}).get("n_invalid"), V.get("catcola", {}).get("n_invalid"), 0),
             ("FLORES en-ca COMET", N.get("flores", {}).get("catalan_bench_flores_en-ca", {}).get("comet"), V.get("flores", {}).get("catalan_bench_flores_en-ca", {}).get("comet"), 0.005),
             ("FLORES en-ca frases", N.get("flores", {}).get("catalan_bench_flores_en-ca", {}).get("n"), V.get("flores", {}).get("catalan_bench_flores_en-ca", {}).get("n"), 0)]
    log(f"=== VALIDACIÓ ({curt}): harness actualitzat contra el resultat anterior ===")
    tot = True
    for nom, a, b, marge in files:
        ok = a is not None and b is not None and abs(a - b) <= marge; tot = tot and ok
        log(f"  {nom:<20} nou {a}   anterior {b}   diferència {(a - b) if a is not None and b is not None else '—'}   marge {marge}   {'OK' if ok else 'FORA DE MARGE'}")
    log("VALIDACIÓ: " + ("COINCIDEIX dins dels marges" if tot else "NO COINCIDEIX: no fer servir el harness actualitzat fins a entendre-ho"))

def retalla_fitxer(origen):
    """Passa un fitxer de mostres pel retall de la versió 2 de mostres_felicia.py i el deixa a la carpeta fixa. No toca l'origen."""
    import importlib.util
    origen = os.path.expanduser(origen); nom = os.path.basename(origen)
    nom = nom[len("mostres_"):] if nom.startswith("mostres_") else nom
    desti = os.path.join(MOSTRES_DIR, nom)
    if not os.path.exists(origen): sys.exit("No trobo " + origen)
    if os.path.exists(desti): sys.exit("Ja existeix " + desti + ": no el sobreescric.")
    sp = importlib.util.spec_from_file_location("mostres_felicia", os.path.join(HARNESS, "mostres_felicia.py")); mf = importlib.util.module_from_spec(sp); sp.loader.exec_module(mf)
    if not hasattr(mf, "retalla"): sys.exit("mostres_felicia.py no és la versió 2: primer harness_actualitza_v3.py --mostres-v2")
    os.makedirs(MOSTRES_DIR, exist_ok=True); n = 0; per = {}
    with open(desti + ".tmp", "w", encoding="utf-8") as out:
        for l in open(origen, encoding="utf-8"):
            r = json.loads(l)
            if r.get("via") == "lm-eval": r["mostra"] = mf.retalla(r.get("prova"), r.get("mostra"))
            out.write(json.dumps(r, ensure_ascii=False, default=str) + "\n"); n += 1; per[r.get("prova")] = per.get(r.get("prova"), 0) + 1
    os.replace(desti + ".tmp", desti)
    print(f"{origen}: {os.path.getsize(origen)/2**20:.1f} MiB -> {desti}: {os.path.getsize(desti)/2**20:.2f} MiB · {n} mostres · " + ", ".join(f"{k} {v}" for k, v in per.items()))
    print("L'original no s'ha tocat; es pot esborrar quan Fèlix ho digui.")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retalla", default=None, help="fitxer de mostres per retallar i deixar a ~/resultats/mostres_clam/")
    ap.add_argument("--valida", default=None, help="prova de validació amb un model ja mesurat (nom curt, p. ex. qwen4-35b)")
    ap.add_argument("--models", nargs="*", default=None)
    ap.add_argument("--n-samples", default=None)
    ap.add_argument("--benchmarks", nargs="*", default=None)
    args = ap.parse_args()
    if args.retalla: return retalla_fitxer(args.retalla)
    global EXTRA_ARGS
    EXTRA_ARGS = []
    if args.n_samples:
        EXTRA_ARGS += ["--n-samples", str(args.n_samples)]
    if args.benchmarks:
        EXTRA_ARGS += ["--benchmarks"] + args.benchmarks
    if args.valida:
        global OUTDIR
        base = {m["name"]: m for m in MODELS}.get(args.valida + "-felicia")
        if not base: sys.exit("Model desconegut per validar: " + args.valida)
        v = json.loads(json.dumps(base)); v["name"] = args.valida + "-valida-felicia"; v["reg"]["display_name"] = v["name"]
        v["reg"]["output"] = "evals/valida_" + re.sub(r"[^a-z0-9]+", "_", args.valida) + "_felicia.json"
        if os.path.exists(os.path.join(HARNESS, v["reg"]["output"])): sys.exit("Ja existeix " + v["reg"]["output"] + ": el harness el saltaria. No faig res.")
        MODELS.append(v); OUTDIR = os.path.expanduser("~/resultats/harness_valida_20261213")
        EXTRA_ARGS = ["--benchmarks", "catcola", "flores"]; os.environ["FLORES_TASKS"] = "catalan_bench_flores_en-ca"
        args.models = [v["name"]]
    os.makedirs(OUTDIR, exist_ok=True)
    log("=== TANDA CLAM a la Felícia — harness ai-eval-catalan (Softcatalà) ===")
    register_models()
    res = {}
    per_nom = {m["name"]: m for m in MODELS}
    if args.models:
        desconeguts = [n for n in args.models if n not in per_nom]
        if desconeguts:
            log(f"ERROR: models desconeguts: {', '.join(desconeguts)}")
            sys.exit(1)
        tria = [per_nom[n] for n in args.models]   # l'ordre de --models mana
    else:
        tria = MODELS
    for m in tria:
        res[m["name"]] = run_model(m)
    ok = [k for k, v in res.items() if v]
    ko = [k for k, v in res.items() if not v]
    log(f"=== FI === bé: {', '.join(ok) or 'cap'} | incidències: {', '.join(ko) or 'cap'}")
    if args.valida: valida(args.valida)

if __name__ == "__main__":
    main()
